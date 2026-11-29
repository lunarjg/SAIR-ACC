"""Round trip a small run through the trainer, solver, and verifier."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


@unittest.skipUnless(importlib.util.find_spec("torch"), "PyTorch is required for training")
class PipelineTests(unittest.TestCase):
    def test_reverse_join_respects_the_total_move_budget(self):
        from stable_ac import env, solve
        from stable_ac.model import ActorCritic
        from stable_ac.verify import verify_certificate

        limits = env.Limits(min_rank=2, max_rank=2, max_word_length=12, max_total_length=24)
        nearby = env.GoalBall(limits, 1)
        start = next(state for state, (distance, _) in env.GoalBall(limits, 3).parents.items()
                     if distance == 3)
        model = ActorCritic(hidden_dim=8).eval()
        options = dict(goal_rank=2, length_slots=4, goal_ball=nearby, score_batch=2)
        self.assertFalse(solve.search(model, start, limits, 16, 2, **options)["success"])
        record = solve.search(model, start, limits, 16, 3, **options)
        serialized = json.loads(json.dumps(record))
        self.assertEqual(verify_certificate(serialized, [list(w) for w in start]), 3)

    def test_checkpoint_resume_solve_and_replay(self):
        from stable_ac import solve, train
        from stable_ac.verify import verify_certificate

        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()):
            checkpoint = Path(directory) / "policy.pt"
            common_args = ["--device", "cpu", "--checkpoint", str(checkpoint), "--updates", "1"]
            train.main(common_args + ["--episodes", "2", "--horizon", "2", "--depth", "1",
                                      "--epochs", "1", "--max-rank", "2", "--hidden-dim", "8"])
            self.assertEqual(train.load_checkpoint(checkpoint)["completed"], 1)
            train.main(common_args + ["--resume"])
            self.assertEqual(train.load_checkpoint(checkpoint)["completed"], 2)

            result = Path(directory) / "solution.json"
            problem = [[-2], [1]]
            solve.main(["--device", "cpu", "--checkpoint", str(checkpoint),
                        "--presentation", json.dumps(problem), "--max-steps", "1",
                        "--output", str(result)])
            record = json.loads(result.read_text(encoding="utf-8"))
            self.assertEqual(verify_certificate(record, problem), 1)
            record["steps"] += 1
            with self.assertRaises(ValueError):
                verify_certificate(record, problem)


if __name__ == "__main__":
    unittest.main()
