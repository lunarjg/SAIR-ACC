"""Ordinary rank-two inputs, training examples and ordered ac-r2-v1 replay."""

import json
from pathlib import Path

from . import env


PROJECT = Path(__file__).resolve().parents[3]
TABLES = (
    PROJECT / "code/cpp/targets_unsolved.txt",
    PROJECT / "results/data/sweep_2026-11-27/calibration_targets.txt",
)
DEMONSTRATIONS = Path(__file__).resolve().parents[1] / "examples/sair_paths.txt"
LETTERS = {"x": 1, "X": -1, "y": 2, "Y": -2}
TARGET = ((1,), (2,))


def words(first, second):
    try:
        return tuple(tuple(LETTERS[c] for c in w) for w in (first, second))
    except KeyError as exc:
        raise ValueError(f"unrecognized letter {exc.args[0]!r}; use x, X, y, Y") from exc


def challenge_start(challenge_id, manifest=None):
    """Use exact ordered relators, before any sorting or generator renaming."""
    if not isinstance(challenge_id, str) or not challenge_id.startswith("ac-"):
        raise ValueError("expected an ordinary AC challenge ID starting with ac-")
    if manifest is not None:
        with Path(manifest).open(encoding="utf-8") as stream:
            records = json.load(stream)["challenges"]
        for record in records:
            if record["challenge_id"] == challenge_id:
                if record["move_spec_version"] != "ac-r2-v1" or record["target_relators"] != [[1], [2]]:
                    raise ValueError("unsupported move specification or ordered target")
                return tuple(tuple(w) for w in record["initial_relators"])
        raise ValueError(f"{challenge_id} is absent from the supplied manifest")
    for table in TABLES:
        with table.open(encoding="utf-8") as stream:
            for line in stream:
                fields = line.split("#", 1)[0].split()
                if fields and fields[1] == challenge_id:
                    return words(fields[2], fields[3])
    raise ValueError(f"{challenge_id} is absent from the two frozen tables; supply --manifest")


def require_ordinary(limits, goal_rank):
    if (limits.min_rank, limits.max_rank, goal_rank) != (2, 2, 2):
        raise ValueError("ordinary SAIR runs require --min-rank 2 --max-rank 2 --goal-rank 2")


def ordered_move(state, number):
    """Official right products and g r g^-1 conjugations, in the input coordinates."""
    if type(number) is not int or not 0 <= number < 14:
        raise ValueError(f"invalid ac-r2-v1 move ID {number!r}")
    if number < 2:
        row = number
        new = env.inverse(state[row])
    elif number < 6:
        row = (number - 2) // 2
        other = state[1 - row]
        new = env.free_reduce(state[row] + (env.inverse(other) if number % 2 else other))
    else:
        row, gen = divmod(number - 6, 4)
        letter = (1, -1, 2, -2)[gen]
        new = env.free_reduce((letter,) + state[row] + (-letter,))
    return (state[0], new) if row else (new, state[1])


def lift_path(raw_start, moves):
    """Lift each quotient edge to a numbered move on the original ordered pair."""
    state = tuple(env.free_reduce(w) for w in raw_start)
    quotient = env.canonical(state)
    if len(state) != 2:
        raise ValueError("ordinary paths must start at rank two")
    ids = []
    for move in moves:
        if move.kind not in ("conjugate", "multiply", "invert"):
            raise ValueError("a rank-changing move cannot occur in an ordinary path")
        quotient = env.apply_move(quotient, move)
        # Row and generator permutations transport the set of all 14 operations
        # onto itself. At least one numbered successor has this orbit minimum.
        for number in range(14):
            after = ordered_move(state, number)
            if env.canonical(after) == quotient:
                state = after
                ids.append(number)
                break
        else:
            raise ValueError("cannot lift the canonical edge onto the ordered pair")
    if state == ((2,), (1,)):
        for number in (0, 2, 5, 2, 8):
            state = ordered_move(state, number)
            ids.append(number)
    if state != TARGET:
        raise ValueError("the ordered replay does not reach (x,y)")
    return ids


def demonstration_starts(limits):
    """Return PPO reset states with a witnessed suffix length in these bounds."""
    distances = {}
    for line in DEMONSTRATIONS.read_text(encoding="utf-8").splitlines():
        line = line.partition("#")[0].strip()
        if not line:
            continue
        name, encoded = line.split(":", 1)
        state = challenge_start(name.strip())
        path = [env.canonical(state)]
        for number in json.loads(encoded):
            state = ordered_move(state, number)
            reduced = env.canonical(state)
            if reduced != path[-1]:
                path.append(reduced)
        if state != TARGET:
            raise ValueError(f"training demonstration {name} misses the exact ordered target")
        # The PPO goal is the first visit to the positive singleton orbit.
        first_goal = path.index(TARGET)
        for distance, state in enumerate(reversed(path[:first_goal]), 1):
            if not limits.contains(state):
                break
            distances[state] = min(distance, distances.get(state, distance))
    return sorted((distance, state) for state, distance in distances.items())
