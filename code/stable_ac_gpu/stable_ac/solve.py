"""Search for, replay, and export stable AC move sequences using a trained policy."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from heapq import nlargest, nsmallest
import json
from pathlib import Path
import random

import torch

from . import env, sair
from .model import ActorCritic
from .train import choose_device, load_checkpoint


def certificate(start, moves, final, expanded, limits, goal_rank):
    if env.replay(start, moves, limits) != final or not env.is_goal(final, goal_rank):
        raise RuntimeError("replay of candidate solution failed")
    return {"success": True, "start": start, "limits": asdict(limits), "goal_rank": goal_rank,
            "moves": [asdict(move) for move in moves], "final": final,
            "steps": len(moves), "expanded": expanded}


@torch.no_grad()
def search(model, raw_start, limits, beam_width, max_steps, goal_rank=None, strategy="beam",
           *, menus=None, score_batch=128, goal_ball=None, length_slots=0):
    """Score each layer by cumulative log probability and optionally retain short pairs."""
    start = env.canonical(raw_start)
    if not limits.contains(start):
        raise ValueError("input exceeds this checkpoint's rank or word-length limits")
    if env.is_goal(start, goal_rank):
        return certificate(start, (), start, 0, limits, goal_rank)
    if goal_ball is not None:
        suffix = goal_ball.suffix(start, max_steps)
        if suffix is not None:
            return certificate(start, suffix, goal_ball.goal, 0, limits, goal_rank)
    if menus is None:
        menus = lambda states: [env.successors(state, limits) for state in states]
    beam = [(0.0, start, ())]
    seen = {start}
    expanded = 0
    for depth in range(1, max_steps + 1):
        parents, choices = [], []
        batches = menus([state for _, state, _ in beam])
        for (score, state, path), pairs in zip(beam, batches):
            expanded += 1
            if not pairs:
                continue
            if strategy == "beam":
                for move, after in pairs:
                    if goal_ball is not None:
                        suffix = goal_ball.suffix(after, max_steps - depth)
                        if suffix is not None:
                            return certificate(start, path + (move,) + suffix, goal_ball.goal,
                                               expanded, limits, goal_rank)
                    elif env.is_goal(after, goal_rank):
                        return certificate(start, path + (move,), after, expanded, limits, goal_rank)
            parents.append((score, state, path))
            choices.append(pairs)
        if not parents:
            break
        if strategy == "greedy":
            # One policy action. A repeated state repeats the deterministic trajectory.
            logits, _ = model([parents[0][1]], choices)
            index = logits[0].argmax().item()
            move, after = choices[0][index]
            path = parents[0][2] + (move,)
            if env.is_goal(after, goal_rank):
                return certificate(start, path, after, expanded, limits, goal_rank)
            if after in seen:
                break
            seen.add(after)
            beam = [(0.0, after, path)]
            continue
        candidates = {}
        for offset in range(0, len(parents), score_batch):
            group = parents[offset:offset + score_batch]
            options = choices[offset:offset + score_batch]
            logits, _ = model([row[1] for row in group], options)
            for (score, _, path), pairs, probs in zip(group, options, logits.log_softmax(-1).tolist()):
                for (move, after), log_prob in zip(pairs, probs):
                    if after in seen:
                        continue
                    candidate_score = score + log_prob
                    if after not in candidates or candidate_score > candidates[after][0]:
                        candidates[after] = (candidate_score, path, move)
        best = nlargest(beam_width - length_slots, candidates, key=lambda state: candidates[state][0])
        if length_slots:
            retained = set(best)
            others = (s for s in candidates if s not in retained)
            best.extend(nsmallest(length_slots, others, key=lambda s: (sum(map(len, s)), -candidates[s][0])))
        beam = []
        for state in best:
            score, path, move = candidates[state]
            beam.append((score, state, path + (move,)))
        if not beam:
            break
        seen.update(state for _, state, _ in beam)
    return {"success": False, "start": start, "limits": asdict(limits), "goal_rank": goal_rank, "expanded": expanded,
            "reason": "No solution found within the selected search budget and presentation limits."}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint", type=Path, default=Path("runs/stable-ac.pt"))
    p.add_argument("--device", default="auto", help="auto, cpu, cuda, or cuda:N")
    problem = p.add_mutually_exclusive_group(required=True)
    problem.add_argument("--presentation", help="JSON array of relators with signed 1-based letters")
    problem.add_argument("--challenge", help="ordinary SAIR challenge ID in the frozen tables or manifest")
    problem.add_argument("--words", nargs=2, metavar=("R0", "R1"), help="ordered rank-two words over x, X, y, Y")
    problem.add_argument("--eval-count", type=int, help="number of random test scrambles")
    p.add_argument("--strategy", choices=("beam", "greedy"), default="beam")
    p.add_argument("--beam-width", type=int, default=16)
    p.add_argument("--length-slots", type=int, default=0,
                   help="beam places reserved for lowest total free length, breaking ties by policy score")
    p.add_argument("--max-steps", type=int, default=16)
    p.add_argument("--manifest", type=Path, help="official manifest for --challenge")
    p.add_argument("--score-batch", type=int, default=128, help="maximum simultaneous policy evaluations")
    p.add_argument("--workers", type=int, default=0, help="CPU word workers; 0 enumerates in-process")
    p.add_argument("--goal-radius", type=int, default=0, help="reverse BFS depth at the fixed rank-two beam goal")
    p.add_argument("--rank", type=int, default=2, help="starting identity rank for test scrambles")
    p.add_argument("--depth", type=int, default=4, help="requested test scramble length")
    p.add_argument("--seed", type=int, default=2027, help="test scramble seed")
    p.add_argument("--output", type=Path, help="also write the printed JSON to this path")
    args = p.parse_args(argv)
    if args.beam_width < 1 or args.max_steps < 0:
        p.error("--beam-width must be positive and --max-steps must be nonnegative")
    if args.score_batch < 1 or args.workers < 0 or args.goal_radius < 0:
        p.error("--score-batch must be positive; --workers and --goal-radius must be nonnegative")
    if args.goal_radius and args.strategy != "beam":
        p.error("--goal-radius requires beam search")
    if not 0 <= args.length_slots <= args.beam_width or (args.length_slots and args.strategy != "beam"):
        p.error("--length-slots must lie between zero and the beam width for beam search")
    if args.manifest and not args.challenge:
        p.error("--manifest requires --challenge")
    if args.eval_count is not None and (args.eval_count < 1 or args.depth < 0 or args.rank < 1):
        p.error("--eval-count and --rank must be positive and --depth must be nonnegative")
    try:
        saved = load_checkpoint(args.checkpoint)
        device = choose_device(args.device)
        model = ActorCritic(hidden_dim=saved["config"]["hidden_dim"]).to(device)
        model.load_state_dict(saved["model"])
        model.eval()
        limits = env.Limits(**saved["limits"])
        goal_rank = saved["config"].get("goal_rank")
        if args.challenge or args.words or args.goal_radius:
            sair.require_ordinary(limits, goal_rank)
        ball = env.GoalBall(limits, args.goal_radius) if args.goal_radius else None
        with env.successor_batches(limits, args.workers) as menus:
            def run(initial):
                return search(model, initial, limits, args.beam_width, args.max_steps, goal_rank,
                              args.strategy, menus=menus, score_batch=args.score_batch, goal_ball=ball,
                              length_slots=args.length_slots)

            if args.challenge:
                result = run(sair.challenge_start(args.challenge, args.manifest))
                result["challenge_id"] = args.challenge
            elif args.words:
                result = run(sair.words(*args.words))
                result["input_words"] = args.words
            elif args.presentation is not None:
                words = json.loads(args.presentation)
                if not isinstance(words, list) or any(not isinstance(word, list) for word in words):
                    raise ValueError("--presentation must be a JSON array of arrays")
                result = run(words)
            else:
                rng = random.Random(args.seed)
                lengths, expanded = [], 0
                for _ in range(args.eval_count):
                    initial = env.make_scramble(rng, args.rank, args.depth, limits, goal_rank=goal_rank)
                    solution = run(initial)
                    expanded += solution["expanded"]
                    if solution["success"]:
                        lengths.append(solution["steps"])
                result = {"solved": len(lengths), "total": args.eval_count,
                          "success_rate": len(lengths) / args.eval_count,
                          "mean_steps_on_success": sum(lengths) / len(lengths) if lengths else None,
                          "mean_expanded": expanded / args.eval_count,
                          "goal_rank": goal_rank, "rank": args.rank, "scramble_depth": args.depth,
                          "seed": args.seed}
        result.update(strategy=args.strategy, beam_width=args.beam_width if args.strategy == "beam" else 1,
                      max_steps=args.max_steps, checkpoint_update=saved["completed"],
                      length_slots=args.length_slots, goal_radius=args.goal_radius,
                      reverse_states=len(ball.parents) if ball else 0)
        output = json.dumps(result, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(output + "\n", encoding="utf-8")
        print(output)
    except (OSError, ValueError, RuntimeError, TypeError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
