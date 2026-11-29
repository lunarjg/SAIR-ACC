"""Replay a solver's certificate. This entry point requires only Python."""

import argparse
from dataclasses import fields
import json
from pathlib import Path

from . import sair
from .env import Limits, Move, canonical, is_goal, replay


def _presentation(words):
    if not isinstance(words, list) or any(
        not isinstance(word, list) or any(type(g) is not int for g in word)
        for word in words
    ):
        raise ValueError("a presentation must be a JSON array of integer arrays")
    return canonical(tuple(tuple(word) for word in words))


def _checked_moves(record, original=None):
    """Decode moves and replay the certificate in canonical coordinates."""
    if not isinstance(record, dict) or record.get("success") is not True:
        raise ValueError("expected a successful solver result")
    required = {"start", "final", "limits", "moves", "steps", "goal_rank"}
    if not required <= record.keys():
        raise ValueError("certificate is missing required fields")

    start = _presentation(record["start"])
    if original is not None and start != _presentation(original):
        raise ValueError("the certificate starts at a different presentation")
    final = _presentation(record["final"])
    bounds = record["limits"]
    if not isinstance(bounds, dict) or set(bounds) != {f.name for f in fields(Limits)}:
        raise ValueError("invalid limit fields")
    if any(type(n) is not int for n in bounds.values()):
        raise ValueError("limits must be integers")
    limits = Limits(**bounds)
    goal_rank = record["goal_rank"]
    if goal_rank is not None and (
        type(goal_rank) is not int or not limits.min_rank <= goal_rank <= limits.max_rank
    ):
        raise ValueError("goal rank must fall within the declared rank limits")

    encoded = record["moves"]
    if not isinstance(encoded, list) or type(record["steps"]) is not int or len(encoded) != record["steps"]:
        raise ValueError("step count and move list disagree")
    moves = []
    for item in encoded:
        if not isinstance(item, dict) or set(item) != {f.name for f in fields(Move)}:
            raise ValueError("invalid move fields")
        if not isinstance(item["kind"], str) or any(type(item[k]) is not int for k in ("i", "j", "sign")):
            raise ValueError("invalid move parameters")
        moves.append(Move(**item))

    if replay(start, moves, limits) != final or not is_goal(final, goal_rank):
        raise ValueError("replayed endpoint and recorded goal disagree")
    return moves


def verify_certificate(record, original=None):
    """Raise ValueError on an invalid certificate, or return its move count."""
    return len(_checked_moves(record, original))


def challenge_moves(record, challenge_id, manifest=None):
    """Bind a certificate to the original challenge and replay to exactly (x,y)."""
    if "challenge_id" in record and record["challenge_id"] != challenge_id:
        raise ValueError("recorded challenge ID differs from the requested ID")
    raw = sair.challenge_start(challenge_id, manifest)
    moves = _checked_moves(record, [list(w) for w in raw])
    sair.require_ordinary(Limits(**record["limits"]), record["goal_rank"])
    return sair.lift_path(raw, moves)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path, help="JSON file written by stable_ac.solve")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--presentation", type=json.loads, help="also check the original relator list")
    source.add_argument("--words", nargs=2, metavar=("R0", "R1"), help="check the original x, X, y, Y words")
    source.add_argument("--challenge", help="check the ordered ordinary SAIR challenge")
    parser.add_argument("--manifest", type=Path, help="official manifest for challenge lookup")
    parser.add_argument("--submission", type=Path, help="write the verified ordered move IDs as SAIR TXT")
    args = parser.parse_args(argv)
    try:
        record = json.loads(args.certificate.read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            raise ValueError("certificate must be a JSON object")
        challenge_id = args.challenge
        if args.words is None and args.presentation is None and challenge_id is None:
            challenge_id = record.get("challenge_id")
        if challenge_id is not None:
            ids = challenge_moves(record, challenge_id, args.manifest)
            if args.submission:
                args.submission.parent.mkdir(parents=True, exist_ok=True)
                args.submission.write_text(f"{challenge_id}: {json.dumps(ids)}\n", encoding="utf-8")
            print(f"Verified {len(ids)} ordered ac-r2-v1 moves for {challenge_id}.")
            return
        if args.submission or args.manifest:
            raise ValueError("an ordered export or manifest lookup needs a challenge ID")
        words = args.words if args.words is not None else record.get("input_words")
        if words is not None and args.presentation is None:
            if not isinstance(words, list) or len(words) != 2 or not all(isinstance(w, str) for w in words):
                raise ValueError("input_words must contain two strings")
            raw = sair.words(*words)
            moves = _checked_moves(record, [list(w) for w in raw])
            sair.require_ordinary(Limits(**record["limits"]), record["goal_rank"])
            ids = sair.lift_path(raw, moves)
            print(f"Verified {len(ids)} ordered ac-r2-v1 moves: {json.dumps(ids)}")
            return
        steps = verify_certificate(record, args.presentation)
    except (OSError, ValueError, TypeError, IndexError, KeyError) as exc:
        parser.exit(1, f"Invalid certificate: {exc}\n")
    word = "move" if steps == 1 else "moves"
    print(f"Verified {steps} stable AC {word}.")


if __name__ == "__main__":
    main()
