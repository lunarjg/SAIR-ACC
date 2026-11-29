"""Regression checks for the mathematical moves and the ordering quotient."""

import itertools
import random
import unittest

from stable_ac import env


def relabel(state, labels):
    return tuple(
        tuple(labels[abs(x) - 1] * (1 if x > 0 else -1) for x in word)
        for word in state
    )


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.limits = env.Limits(max_rank=4, max_word_length=16, max_total_length=32)

    def test_independent_orderings_are_free_and_preserve_all_transitions(self):
        raw = ((2, -3, 1), (-2, 3), (1, 1))
        state = env.canonical(raw)
        actions = env.successors(state, self.limits)
        for labels in itertools.permutations((1, 2, 3)):
            for arranged in itertools.permutations(relabel(raw, labels)):
                self.assertEqual(env.canonical(arranged), state)
                self.assertEqual(env.reward(raw, arranged), 0)
        self.assertEqual(env.successors(((3, 3), (1, -2, 3), (-1, 2)), self.limits), actions)
        self.assertEqual(len({s for _, s in actions}), len(actions))
        self.assertNotIn(state, {s for _, s in actions})

    def test_ordinary_free_reduction_preserves_word_structure(self):
        self.assertEqual(env.canonical(((1, 2, -2, -1, 2), (1,))), env.canonical(((2,), (1,))))
        source = ((1, 2, 1, -2), (2,))
        reordered_letters = ((1, 1, 2, -2), (2,))
        self.assertNotEqual(env.canonical(source), env.canonical(reordered_letters))
        self.assertFalse(env.is_goal(((1,), (1,))))

    def test_inversion_product_and_conjugation_on_canonical_coordinates(self):
        state = env.canonical(((1, 2), (-1, 2, -1)))
        first, second = state
        inverse = tuple(-x for x in reversed(first))
        cases = [
            (env.Move("invert", i=0), (inverse, second)),
            (env.Move("multiply", i=0, j=1), (first + second, second)),
            (env.Move("conjugate", i=0, j=1, sign=-1), ((-2,) + first + (2,), second)),
        ]
        for move, expected in cases:
            with self.subTest(move=move):
                self.assertEqual(env.apply_move(state, move), env.canonical(expected))

    def test_stabilize_then_destabilize_recovers_presentation(self):
        state = env.canonical(((1, 2), (1, 2, 2)))
        grown = env.apply_move(state, env.Move("stabilize"))
        self.assertEqual(grown, env.canonical(state + ((3,),)))
        outgoing = env.successors(grown, self.limits)
        removals = [(m, s) for m, s in outgoing if m.kind == "destabilize"]
        self.assertEqual(len(removals), 1)
        move, restored = removals[0]
        self.assertEqual(restored, state)
        self.assertEqual(env.apply_move(grown, move), state)
        coupled = env.canonical(((1,), (1, 2)))
        self.assertFalse(any(m.kind == "destabilize" for m, _ in env.successors(coupled, self.limits)))

    def test_bounded_action_space_and_goal_replay(self):
        limits = env.Limits(min_rank=2, max_rank=2, max_word_length=2, max_total_length=3)
        state = env.canonical(((-1,), (2,)))
        options = env.successors(state, limits)
        self.assertTrue(options)
        for move, target in options:
            self.assertEqual(len(target), 2)
            self.assertLessEqual(max(map(len, target)), 2)
            self.assertLessEqual(sum(map(len, target)), 3)
            self.assertEqual(env.apply_move(state, move), target)
        witness = next(move for move, target in options if env.is_goal(target))
        self.assertTrue(env.verify_path(state, [witness], limits))
        self.assertFalse(env.verify_path(state, [], limits))
        self.assertFalse(env.verify_path(state, [env.Move("stabilize")], limits))
        self.assertTrue(env.verify_path(((2,), (1,)), [], limits))

    def test_depth_one_curriculum_has_a_one_move_solution(self):
        for seed in range(6):
            state = env.make_scramble(random.Random(seed), 2, 1, self.limits)
            self.assertFalse(env.is_goal(state))
            self.assertTrue(any(env.is_goal(s) for _, s in env.successors(state, self.limits)))

    def test_fixed_rank_goal_requires_the_correct_rank_change(self):
        for start, target_rank, kind in [(((1,), (2,)), 1, "destabilize"),
                                         (((1,),), 2, "stabilize")]:
            with self.subTest(goal_rank=target_rank):
                self.assertTrue(env.verify_path(start, [], self.limits))
                self.assertFalse(env.is_goal(start, goal_rank=target_rank))
                self.assertFalse(env.verify_path(start, [], self.limits, goal_rank=target_rank))
                winning = [(move, state) for move, state in env.successors(start, self.limits)
                           if env.is_goal(state, goal_rank=target_rank)]
                self.assertEqual(len(winning), 1)
                move, goal = winning[0]
                self.assertEqual(move.kind, kind)
                self.assertEqual(env.reward(start, goal, goal_rank=target_rank), 1.0)
                self.assertTrue(env.verify_path(start, [move], self.limits, goal_rank=target_rank))


if __name__ == "__main__":
    unittest.main()
