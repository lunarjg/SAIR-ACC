"""Exact, bounded stable Andrews–Curtis moves on balanced presentations.

Letters are signed, one-based generator numbers. Row and generator coordinates
in Move are zero-based and refer to the canonical state immediately before the
move. Recompute the canonical state after each move when replaying a proof.
"""

from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from functools import lru_cache, partial
from itertools import permutations
from multiprocessing import get_context
from random import Random
from typing import Iterable, Iterator


Word = tuple[int, ...]
State = tuple[Word, ...]
MAX_SUPPORTED_RANK = 6
_OFFSET = MAX_SUPPORTED_RANK + 1


def free_reduce(word: Iterable[int]) -> Word:
    """Remove adjacent inverse pairs until the word is freely reduced."""
    stack = []
    for letter in word:
        if type(letter) is not int or letter == 0:
            raise ValueError("letters must be nonzero integers")
        if stack and stack[-1] == -letter:
            stack.pop()
        else:
            stack.append(letter)
    return tuple(stack)


def inverse(word: Word) -> Word:
    return tuple(-letter for letter in reversed(word))


@dataclass(frozen=True)
class Limits:
    max_rank: int = 4
    max_word_length: int = 24
    max_total_length: int = 64
    min_rank: int = 1

    def __post_init__(self) -> None:
        for value in (self.min_rank, self.max_rank, self.max_word_length, self.max_total_length):
            if type(value) is not int:
                raise ValueError("limits must be integers")
        if not 1 <= self.min_rank <= self.max_rank <= MAX_SUPPORTED_RANK:
            raise ValueError(f"rank limits must lie between 1 and {MAX_SUPPORTED_RANK}")
        if min(self.max_word_length, self.max_total_length) < 1:
            raise ValueError("length limits must be positive")

    def contains(self, state: State) -> bool:
        return (
            self.min_rank <= len(state) <= self.max_rank
            and all(len(word) <= self.max_word_length for word in state)
            and sum(map(len, state)) <= self.max_total_length
        )


@lru_cache(maxsize=MAX_SUPPORTED_RANK)
def _renamings(rank: int) -> tuple[bytes, ...]:
    """Translation tables preserve signs and the signed-integer lexical order."""
    tables = []
    for names in permutations(range(1, rank + 1)):
        table = bytearray(range(256))
        for old, new in enumerate(names, start=1):
            table[_OFFSET + old] = _OFFSET + new
            table[_OFFSET - old] = _OFFSET - new
        tables.append(bytes(table))
    return tuple(tables)


@lru_cache(maxsize=32768)
def _canonical(sorted_reduced: State) -> State:
    # Renaming commutes with free reduction. Sorting rows for each bijection
    # gives the exact orbit minimum over both independent permutations.
    rank = len(sorted_reduced)
    encoded = [bytes(letter + _OFFSET for letter in word) for word in sorted_reduced]
    least = min(
        tuple(sorted(word.translate(table) for word in encoded))
        for table in _renamings(rank)
    )
    return tuple(tuple(byte - _OFFSET for byte in word) for word in least)


def canonical(state: Iterable[Iterable[int]]) -> State:
    """Check a balanced presentation, freely reduce it and quotient ordering."""
    words = tuple(tuple(word) for word in state)
    rank = len(words)
    if not 1 <= rank <= MAX_SUPPORTED_RANK:
        raise ValueError(f"balanced presentation must have rank 1 through {MAX_SUPPORTED_RANK}")
    for word in words:
        for letter in word:
            if type(letter) is not int or not 1 <= abs(letter) <= rank:
                raise ValueError(f"letters must be nonzero integers of absolute value at most {rank}")
    return _canonical(tuple(sorted(free_reduce(word) for word in words)))


def _is_standard(state: State, goal_rank: int | None) -> bool:
    return (goal_rank is None or len(state) == goal_rank) and all(
        word == (number,) for number, word in enumerate(state, start=1)
    )


def is_goal(state: Iterable[Iterable[int]], goal_rank: int | None = None) -> bool:
    """Recognize a standard presentation, optionally at a specified rank."""
    if goal_rank is not None and (type(goal_rank) is not int or not 1 <= goal_rank <= MAX_SUPPORTED_RANK):
        raise ValueError(f"goal rank must lie between 1 and {MAX_SUPPORTED_RANK}")
    return _is_standard(canonical(state), goal_rank)


@dataclass(frozen=True)
class Move:
    kind: str
    i: int = -1
    j: int = -1
    sign: int = 1

    def __post_init__(self) -> None:
        if any(type(value) is not int for value in (self.i, self.j, self.sign)):
            raise ValueError("move indices and sign must be integers")
        if self.sign not in (-1, 1):
            raise ValueError("move sign must be 1 or -1")


def _moves(state: State, min_rank: int, max_rank: int) -> Iterator[Move]:
    rank = len(state)
    for i, word in enumerate(state):
        yield Move("invert", i)
        for j in range(rank):
            for sign in (1, -1):
                if j != i:
                    yield Move("multiply", i, j, sign)
                yield Move("conjugate", i, j, sign)
        if rank > min_rank and len(word) == 1 and word[0] > 0:
            generator = word[0]
            if all(
                generator not in other and -generator not in other
                for k, other in enumerate(state) if k != i
            ):
                yield Move("destabilize", i, generator - 1)
    if rank < max_rank:
        yield Move("stabilize")


def _transformed(state: State, move: Move) -> State:
    """Apply a member of _moves to already reduced words, before reordering."""
    if move.kind == "stabilize":
        return state + ((len(state) + 1,),)
    if move.kind == "destabilize":
        generator = move.j + 1
        return tuple(
            tuple(
                letter - 1 if letter > generator else letter + 1 if letter < -generator else letter
                for letter in word
            )
            for k, word in enumerate(state) if k != move.i
        )
    word = state[move.i]
    if move.kind == "invert":
        new_word = inverse(word)
    elif move.kind == "multiply":
        source = state[move.j]
        new_word = free_reduce(word + (source if move.sign == 1 else inverse(source)))
    elif move.kind == "conjugate":
        letter = move.sign * (move.j + 1)
        new_word = free_reduce((letter,) + word + (-letter,))
    else:
        raise ValueError(f"unknown move kind {move.kind!r}")
    return state[:move.i] + (new_word,) + state[move.i + 1:]


def apply_move(state: State, move: Move) -> State:
    """Apply a valid elementary move in canonical coordinates, independent of episode limits."""
    state = canonical(state)
    if not isinstance(move, Move) or move not in _moves(state, 1, MAX_SUPPORTED_RANK):
        raise ValueError(f"inapplicable move {move!r}")
    return _canonical(tuple(sorted(_transformed(state, move))))


@lru_cache(maxsize=512)
def _successors(state: State, limits: Limits) -> tuple[tuple[Move, State], ...]:
    seen = {state}
    result = []
    for move in _moves(state, limits.min_rank, limits.max_rank):
        raw = _transformed(state, move)
        if limits.contains(raw):
            target = _canonical(tuple(sorted(raw)))
            if target not in seen:
                seen.add(target)
                result.append((move, target))
    return tuple(result)


def successors(state: State, limits: Limits) -> tuple[tuple[Move, State], ...]:
    """One representative per distinct admissible successor, excluding self-loops."""
    state = canonical(state)
    if not limits.contains(state):
        raise ValueError("source presentation exceeds configured limits")
    return _successors(state, limits)


@contextmanager
def successor_batches(limits: Limits, workers: int):
    """Keep PyTorch in the parent process and distribute batches of word operations."""
    one = partial(successors, limits=limits)
    if workers < 0:
        raise ValueError("the number of word workers must be nonnegative")
    if workers == 0:
        yield lambda states: list(map(one, states))
        return
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        def batch(states):
            if len(states) < max(16, workers):
                return list(map(one, states))
            chunksize = max(1, len(states) // (2 * workers))
            return list(pool.map(one, states, chunksize=chunksize))
        yield batch


class GoalBall:
    """Bounded reverse BFS from the rank-two goal in the canonical graph."""

    def __init__(self, limits: Limits, radius: int):
        if limits.min_rank != 2 or limits.max_rank != 2 or radius < 0:
            raise ValueError("the goal ball requires fixed rank two and nonnegative radius")
        self.limits = limits
        self.goal = ((1,), (2,))
        if not limits.contains(self.goal):
            raise ValueError("the length bounds exclude the rank-two goal")
        self.parents = {self.goal: (0, None)}
        frontier = [self.goal]
        for depth in range(1, radius + 1):
            next_frontier = []
            for state in frontier:
                for _, other in successors(state, limits):
                    if other not in self.parents:
                        self.parents[other] = (depth, state)
                        next_frontier.append(other)
            frontier = next_frontier
            if not frontier:
                break

    def suffix(self, state, remaining):
        if state not in self.parents or self.parents[state][0] > remaining:
            return None
        path = []
        while state != self.goal:
            _, parent = self.parents[state]
            # Canonicalization may permute both move indices. Select the
            # actual inverse edge in the coordinates of the current state.
            move = next(m for m, s in successors(state, self.limits) if s == parent)
            path.append(move)
            state = parent
        return tuple(path)


def reward(before: State, after: State, goal_rank: int | None = None) -> float:
    if canonical(before) == canonical(after):
        return 0.0
    return 1.0 if is_goal(after, goal_rank) else -0.01


def make_scramble(
    rng: Random, rank: int, depth: int, limits: Limits, goal_rank: int | None = None
) -> State:
    """Walk up to depth reversible steps from identity, avoiding goals and revisits."""
    if type(rank) is not int or not limits.min_rank <= rank <= limits.max_rank:
        raise ValueError("scramble rank must lie within the configured rank limits")
    if type(depth) is not int or depth < 0:
        raise ValueError("scramble depth must be a nonnegative integer")
    if goal_rank is not None and (
        type(goal_rank) is not int or not limits.min_rank <= goal_rank <= limits.max_rank
        or goal_rank > limits.max_total_length
    ):
        raise ValueError("the specified goal rank must admit an identity within the configured bounds")
    state = tuple((number,) for number in range(1, rank + 1))
    if not limits.contains(state):
        raise ValueError("identity presentation exceeds configured length limits")
    seen = {state}
    for _ in range(depth):
        choices = [
            target for _, target in successors(state, limits)
            if target not in seen and not _is_standard(target, goal_rank)
        ]
        if not choices:
            break
        state = rng.choice(choices)
        seen.add(state)
    return state


def replay(start: State, moves: Iterable[Move], limits: Limits) -> State:
    """Return the endpoint of a sequence of nontrivial, admissible moves."""
    state = canonical(start)
    if not limits.contains(state):
        raise ValueError("start exceeds the configured bounds")
    for step, move in enumerate(moves, 1):
        after = apply_move(state, move)
        if after == state or not limits.contains(after):
            raise ValueError(f"step {step} leaves the bounds or returns to the same state")
        state = after
    return state


def verify_path(
    start: State, moves: Iterable[Move], limits: Limits,
    require_goal: bool = True, goal_rank: int | None = None,
) -> bool:
    """Check that the sequence replays within bounds and reaches the requested goal."""
    try:
        final = replay(start, moves, limits)
        return not require_goal or is_goal(final, goal_rank)
    except (TypeError, ValueError):
        return False
