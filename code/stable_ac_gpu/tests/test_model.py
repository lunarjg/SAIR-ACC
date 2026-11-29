"""Exercise batched policy scoring, symmetry, padding, and backpropagation."""

import importlib.util
import unittest

from stable_ac import env

if importlib.util.find_spec("torch") is not None:
    import torch
    from stable_ac.model import ActorCritic
else:
    torch = None


@unittest.skipIf(torch is None, "PyTorch is required for policy tests")
class ModelTests(unittest.TestCase):
    def score_and_backpropagate(self, device):
        torch.manual_seed(17)
        model = ActorCritic(hidden_dim=32).to(device)
        limits = env.Limits(max_rank=3, max_word_length=12, max_total_length=24)
        states = [env.canonical(((1, -2, 1), (2, 1))), env.canonical(((), (2, 2)))]
        menus = [env.successors(state, limits) for state in states]
        menus[1] = menus[1][:1]
        logits, values = model(states, menus)
        self.assertEqual(tuple(logits.shape), (2, len(menus[0])))
        self.assertEqual(tuple(values.shape), (2,))
        self.assertEqual(logits.device.type, device)
        self.assertTrue(torch.isfinite(logits[0]).all())
        self.assertTrue(torch.isfinite(logits[1, 0]))
        self.assertTrue(torch.isneginf(logits[1, 1:]).all())
        self.assertTrue(torch.isfinite(values).all())
        dist = torch.distributions.Categorical(logits=logits)
        actions = dist.sample()
        self.assertEqual(actions[1].item(), 0)
        loss = -dist.log_prob(actions).mean() + values.square().mean()
        loss.backward()
        grads = [p.grad for p in model.parameters() if p.grad is not None]
        self.assertTrue(grads)
        self.assertTrue(all(torch.isfinite(g).all() for g in grads))

    def test_batched_policy_cpu(self):
        self.score_and_backpropagate("cpu")

    @unittest.skipUnless(torch is not None and torch.cuda.is_available(), "CUDA required")
    def test_batched_policy_cuda(self):
        self.score_and_backpropagate("cuda")

    def test_policy_and_value_accept_reordered_action_lists(self):
        model = ActorCritic(hidden_dim=32).eval()
        raw = ((1, -2, 1), (2, 1))
        limits = env.Limits(max_rank=3, max_word_length=12, max_total_length=24)
        state = env.canonical(raw)
        renamed = env.canonical(((1, 2), (2, -1, 2)))
        self.assertEqual(state, renamed)
        menu = env.successors(state, limits)
        other = list(reversed(env.successors(renamed, limits)))
        with torch.no_grad():
            logits, values = model([state, renamed], [menu, other])
        torch.testing.assert_close(logits[0], logits[1].flip(0))
        torch.testing.assert_close(values[0], values[1])

    def test_model_symmetry_when_scoring_moves_in_a_local_ordering(self):
        model = ActorCritic(hidden_dim=32).eval()
        limits = env.Limits(max_rank=3, max_word_length=12, max_total_length=24)
        state = env.canonical(((1, 1, -2), (2, 1)))
        menu = env.successors(state, limits)
        permuted = tuple(tuple((3 - abs(x)) * (1 if x > 0 else -1) for x in word)
                         for word in reversed(state))
        remapped = [
            (env.Move(move.kind, 1 - move.i if move.i >= 0 else -1,
                      1 - move.j if move.j >= 0 else -1, move.sign), successor)
            for move, successor in menu
        ]
        with torch.no_grad():
            logits, values = model([state, permuted], [menu, remapped])
        torch.testing.assert_close(logits[0], logits[1])
        torch.testing.assert_close(values[0], values[1])


if __name__ == "__main__":
    unittest.main()
