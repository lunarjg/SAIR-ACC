"""Regression tests for fixed-rank search and lifting canonical moves to SAIR."""

from dataclasses import asdict
import unittest

from stable_ac import env, sair
from stable_ac.verify import challenge_moves


class SairTests(unittest.TestCase):
    def setUp(self):
        self.limits = env.Limits(min_rank=2, max_rank=2, max_word_length=48, max_total_length=64)

    def test_challenge_uses_original_words_and_certificates_are_bound_to_them(self):
        raw = sair.challenge_start("ac-02190")
        self.assertEqual(raw, sair.words("YYXXyx", "YYYYYXyyyyx"))
        self.assertNotEqual(env.canonical(raw), env.canonical(sair.words("XyxxYY", "XXyyyxYYY")))
        with self.assertRaises(ValueError):
            sair.challenge_start("sac-02190")
        with self.assertRaises(ValueError):
            sair.words("xy", "z")
        record = dict(success=True, start=[[1], [2]], final=[[1], [2]], moves=[], steps=0,
                      limits=asdict(self.limits), goal_rank=2, challenge_id="ac-02190")
        with self.assertRaisesRegex(ValueError, "different presentation"):
            challenge_moves(record, "ac-02190")
        with self.assertRaisesRegex(ValueError, "challenge ID"):
            challenge_moves(record, "ac-09310")

    def test_move_ids_use_the_original_slots_signs_and_right_products(self):
        a, b = sair.words("xY", "yxx")
        expected = [
            ("yX", "yxx"), ("xY", "XXY"), ("xxx", "yxx"), ("xYXXY", "yxx"),
            ("xY", "yxxxY"), ("xY", "yxxyX"), ("xxYX", "yxx"), ("Yx", "yxx"),
            ("yxYY", "yxx"), ("Yx", "yxx"), ("xY", "xyx"), ("xY", "Xyxxx"),
            ("xY", "yyxxY"), ("xY", "xxy"),
        ]
        for number, words in enumerate(expected):
            with self.subTest(number=number):
                self.assertEqual(sair.ordered_move((a, b), number), sair.words(*words))
        for number in (True, -1, 14):
            with self.assertRaises(ValueError):
                sair.ordered_move((a, b), number)

    def test_goal_ball_and_lifts_from_both_orderings_and_generator_names(self):
        ball = env.GoalBall(self.limits, 3)
        for state, (distance, _) in ball.parents.items():
            self.assertIsNone(ball.suffix(state, distance - 1))
            suffix = ball.suffix(state, distance)
            self.assertEqual(len(suffix), distance)
            self.assertEqual(env.replay(state, suffix, self.limits), sair.TARGET)
            renamed = tuple(tuple((3 - abs(g)) * (1 if g > 0 else -1) for g in w) for w in state)
            for raw in (state, state[::-1], renamed, renamed[::-1]):
                after = raw
                ids = sair.lift_path(raw, suffix)
                for number in ids:
                    after = sair.ordered_move(after, number)
                self.assertEqual(after, sair.TARGET)
                self.assertIn(len(ids) - distance, (0, 5))
        self.assertEqual(sair.lift_path(sair.TARGET, []), [])
        self.assertEqual(len(sair.lift_path(sair.TARGET[::-1], [])), 5)

    def test_demonstrations_and_stable_move_exclusion(self):
        starts = sair.demonstration_starts(self.limits)
        self.assertTrue(starts)
        self.assertTrue(all(d >= 1 and self.limits.contains(s) and s != sair.TARGET for d, s in starts))
        self.assertNotIn(env.canonical(sair.challenge_start("ac-01586")), {s for _, s in starts})
        with self.assertRaises(ValueError):
            sair.lift_path(sair.TARGET, [env.Move("stabilize")])
        with self.assertRaises(ValueError):
            sair.require_ordinary(env.Limits(min_rank=1, max_rank=2), 2)


if __name__ == "__main__":
    unittest.main()
