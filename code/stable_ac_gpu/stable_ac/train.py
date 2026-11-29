"""Train a masked actor-critic on bounded stable AC searches with PPO."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import random
import tempfile
from dataclasses import asdict, dataclass

import torch
from torch.distributions import Categorical

from . import env, sair
from .model import ActorCritic


def choose_device(request: str) -> torch.device:
    if request == "auto":
        request = "cuda" if torch.cuda.is_available() else "cpu"
    device = torch.device(request)
    if device.type not in ("cuda", "cpu"):
        raise ValueError("select auto, cpu, cuda, or cuda:N")
    if device.type == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA was requested but PyTorch cannot access a CUDA device")
    return device


def load_checkpoint(path: Path) -> dict:
    data = torch.load(path, map_location="cpu", weights_only=True)
    if data.get("format_version") != 1:
        raise ValueError("unrecognized stable AC checkpoint format")
    return data


def save_checkpoint(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        torch.save(data, temp_path)
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)


@dataclass
class Step:
    state: env.State
    choices: tuple
    action: int
    old_log_prob: float
    value: float
    reward: float
    advantage: float = 0.0
    target: float = 0.0


@torch.no_grad()
def sample_episodes(model, rng, limits, rank, depth, episodes, horizon, goal_rank,
                    menus, demonstrations, demo_fraction):
    model.eval()
    eligible = [state for distance, state in demonstrations if distance <= min(depth, horizon)]
    states = []
    demo_resets = 0
    for _ in range(episodes):
        if eligible and rng.random() < demo_fraction:
            states.append(rng.choice(eligible))
            demo_resets += 1
        else:
            states.append(env.make_scramble(rng, rank, rng.randint(1, depth), limits, goal_rank))
    paths = [[] for _ in states]
    active = [idx for idx, state in enumerate(states) if not env.is_goal(state, goal_rank)]
    successes = len(states) - len(active)

    for _ in range(horizon):
        if not active:
            break
        candidates = []
        indices = []
        for idx, moves in zip(active, menus([states[i] for i in active])):
            if moves:
                candidates.append(moves)
                indices.append(idx)
        if not indices:
            break
        logits, values = model([states[idx] for idx in indices], candidates)
        distribution = Categorical(logits=logits)
        actions = distribution.sample()
        old_log_probs = distribution.log_prob(actions).tolist()
        active = []
        for row, (idx, action, value) in enumerate(zip(indices, actions.tolist(), values.tolist())):
            before = states[idx]
            after = candidates[row][action][1]
            paths[idx].append(Step(before, candidates[row], action, old_log_probs[row],
                                   value, env.reward(before, after, goal_rank)))
            states[idx] = after
            if env.is_goal(after, goal_rank):
                successes += 1
            else:
                active.append(idx)
    return paths, successes, demo_resets


def add_targets(paths, gamma, gae_lambda):
    """Each path ends at a goal, a dead end, or the task's finite move budget."""
    steps = []
    for path in paths:
        next_value = 0.0
        next_advantage = 0.0
        for step in reversed(path):
            delta = step.reward + gamma * next_value - step.value
            step.advantage = delta + gamma * gae_lambda * next_advantage
            step.target = step.value + step.advantage
            next_value = step.value
            next_advantage = step.advantage
        steps.extend(path)
    if steps:
        mean = sum(step.advantage for step in steps) / len(steps)
        variance = sum((step.advantage - mean) ** 2 for step in steps) / len(steps)
        if variance > 1e-12:
            for step in steps:
                step.advantage = (step.advantage - mean) / math.sqrt(variance + 1e-8)
    return steps


def update_policy(model, optimizer, steps, rng, device, minibatch, epochs):
    model.train()
    for _ in range(epochs):
        rng.shuffle(steps)
        for offset in range(0, len(steps), minibatch):
            batch = steps[offset:offset + minibatch]
            logits, values = model([s.state for s in batch], [s.choices for s in batch])
            distribution = Categorical(logits=logits)
            actions = torch.tensor([s.action for s in batch], device=device)
            old_log_probs = torch.tensor([s.old_log_prob for s in batch], device=device)
            advantages = torch.tensor([s.advantage for s in batch], device=device)
            targets = torch.tensor([s.target for s in batch], device=device)
            ratio = (distribution.log_prob(actions) - old_log_probs).exp()
            policy_loss = -torch.minimum(ratio * advantages,
                                         ratio.clamp(0.8, 1.2) * advantages).mean()
            value_loss = (values - targets).square().mean()
            loss = policy_loss + 0.5 * value_loss - 0.01 * distribution.entropy().mean()
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=0.5, error_if_nonfinite=True)
            optimizer.step()


def arguments(argv=None):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    p.add_argument("--preset", choices=["rtx4090"], help="ordinary rank-two PPO on one GPU")
    p.add_argument("--device", help="auto, cpu, cuda, or cuda:N (rtx4090 defaults to cuda)")
    p.add_argument("--workers", type=int, help="CPU word workers; 0 enumerates in-process")
    p.add_argument("--checkpoint", type=Path, default=Path("runs/stable-ac.pt"))
    p.add_argument("--resume", action="store_true", help="continue from --checkpoint")
    p.add_argument("--updates", type=int, default=100, help="additional PPO updates")
    p.add_argument("--save-every", type=int, default=10, help="checkpoint interval in updates")
    p.add_argument("--seed", type=int, default=7)
    defaults = {}
    for name, kind, initial, description in (
        ("rank", int, 2, "starting identity rank for scrambles"),
        ("goal-rank", int, None, "target identity rank; omit on a new run to accept any rank"),
        ("depth", int, 4, "maximum scramble depth"),
        ("curriculum-interval", int, 10, "updates before unlocking another scramble step"),
        ("min-rank", int, 1, "minimum rank of a presentation during search"),
        ("max-rank", int, 3, "maximum rank of a presentation during search"),
        ("max-word-length", int, 24, "maximum letters per relator"),
        ("max-total-length", int, 64, "maximum letters across the presentation"),
        ("horizon", int, 16, "move budget per training episode"),
        ("episodes", int, 8, "parallel episodes per PPO update"),
        ("minibatch", int, 32, "examples per optimization minibatch"),
        ("epochs", int, 3, "optimization passes per rollout"),
        ("hidden-dim", int, 64, "policy hidden dimension"),
        ("lr", float, 3e-4, "Adam learning rate"),
        ("demo-fraction", float, 0.0, "fraction of resets from verified SAIR solution suffixes"),
    ):
        defaults[name.replace("-", "_")] = initial
        p.add_argument("--" + name, type=kind, default=argparse.SUPPRESS,
                       help=f"{description} (new run: {initial})")
    args = p.parse_args(argv)
    if args.updates < 1 or args.save_every < 1:
        p.error("--updates and --save-every must be positive")
    if args.preset == "rtx4090":
        defaults.update(min_rank=2, max_rank=2, goal_rank=2, max_word_length=48, max_total_length=64,
                        episodes=64, minibatch=128, hidden_dim=96, horizon=24, depth=16,
                        curriculum_interval=6, demo_fraction=0.25)
    return p, args, defaults


def main(argv=None):
    parser, args, defaults = arguments(argv)
    try:
        device = choose_device(args.device or ("cuda" if args.preset else "auto"))
        workers = args.workers if args.workers is not None else (4 if args.preset else 0)
        if workers < 0:
            raise ValueError("--workers must be nonnegative")
        saved = load_checkpoint(args.checkpoint) if args.resume else None
        config = defaults.copy()
        if saved:
            # Original ZIP checkpoints predate the minimum-rank and demo flags.
            config.update(min_rank=saved["limits"]["min_rank"], demo_fraction=0.0)
            config.update(saved["config"])
        config.update({key: vars(args)[key] for key in defaults if key in vars(args)})
        if not 0 <= config["demo_fraction"] <= 1:
            raise ValueError("--demo-fraction must be between zero and one")
        if any(value <= 0 or not math.isfinite(value) for key, value in config.items()
               if key != "demo_fraction" and value is not None):
            raise ValueError("all training settings must be positive and finite")
        if saved and config["hidden_dim"] != saved["config"]["hidden_dim"]:
            raise ValueError("a resumed model must retain its checkpoint hidden dimension")
        limits = env.Limits(min_rank=config["min_rank"], max_rank=config["max_rank"],
                            max_word_length=config["max_word_length"], max_total_length=config["max_total_length"])
        if not limits.min_rank <= config["rank"] <= limits.max_rank:
            raise ValueError("training rank falls outside the search limits")
        goal_rank = config["goal_rank"]
        if goal_rank is not None and not limits.min_rank <= goal_rank <= min(limits.max_rank, limits.max_total_length):
            raise ValueError("goal rank falls outside the attainable identity ranks")
        if config["rank"] > config["max_total_length"]:
            raise ValueError("the identity presentation exceeds --max-total-length")
        demonstrations = []
        if config["demo_fraction"]:
            sair.require_ordinary(limits, goal_rank)
            demonstrations = sair.demonstration_starts(limits)
            if not demonstrations:
                raise ValueError("the limits exclude every training demonstration")
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))

    rng = random.Random(args.seed)
    torch.manual_seed(args.seed)
    model = ActorCritic(hidden_dim=config["hidden_dim"]).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=config["lr"])
    completed = 0
    if saved:
        model.load_state_dict(saved["model"])
        optimizer.load_state_dict(saved["optimizer"])
        for group in optimizer.param_groups:
            group["lr"] = config["lr"]
        completed = saved["completed"]
        rng.setstate(saved["python_rng"])
        torch.set_rng_state(saved["torch_rng"])
        if device.type == "cuda" and saved["cuda_rng"] is not None:
            torch.cuda.set_rng_state(saved["cuda_rng"], device)
    print(json.dumps({"device": str(device), "workers": workers, "config": config, "completed": completed}), flush=True)
    with env.successor_batches(limits, workers) as menus:
        for update in range(completed + 1, completed + args.updates + 1):
            depth = min(config["depth"], 1 + (update - 1) // config["curriculum_interval"])
            paths, successes, demo_resets = sample_episodes(
                model, rng, limits, config["rank"], depth, config["episodes"], config["horizon"],
                goal_rank, menus, demonstrations, config["demo_fraction"])
            steps = add_targets(paths, gamma=0.99, gae_lambda=0.95)
            if not steps:
                parser.error("no training transitions; increase the search limits")
            update_policy(model, optimizer, steps, rng, device, config["minibatch"], config["epochs"])
            print(json.dumps({"update": update, "max_scramble_depth": depth, "steps": len(steps),
                              "solved": successes, "episodes": len(paths), "demo_resets": demo_resets}), flush=True)
            if update % args.save_every == 0 or update == completed + args.updates:
                save_checkpoint(args.checkpoint, {
                    "format_version": 1, "config": config, "limits": asdict(limits),
                    "model": model.state_dict(), "optimizer": optimizer.state_dict(), "completed": update,
                    "python_rng": rng.getstate(), "torch_rng": torch.get_rng_state(),
                    "cuda_rng": torch.cuda.get_rng_state(device) if device.type == "cuda" else None,
                })


if __name__ == "__main__":
    main()
