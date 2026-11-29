"""Batch the uploaded PPO model on numbered moves in the original coordinates."""

from functools import lru_cache

import torch

from . import env, sair
from .model import ActorCritic
from .train import choose_device, load_checkpoint


MOVES = (
    env.Move("invert", 0), env.Move("invert", 1),
    env.Move("multiply", 0, 1), env.Move("multiply", 0, 1, -1),
    env.Move("multiply", 1, 0), env.Move("multiply", 1, 0, -1),
    *(env.Move("conjugate", row, gen, sign)
      for row in (0, 1) for gen in (0, 1) for sign in (1, -1)),
)
LETTERS = {ord(c): g for c, g in sair.LETTERS.items()}


@lru_cache(maxsize=16384)
def decode(word):
    return tuple(LETTERS[c] for c in word)


def unpack(state):
    return decode(state[0]), decode(state[1])


class Policy:
    def __init__(self, checkpoint, device, batch):
        saved = load_checkpoint(checkpoint)
        self.limits = env.Limits(**saved["limits"])
        sair.require_ordinary(self.limits, saved["config"].get("goal_rank"))
        self.model = ActorCritic(saved["config"]["hidden_dim"]).to(choose_device(device))
        self.model.load_state_dict(saved["model"])
        self.model.eval()
        self.batch = batch

    @torch.inference_mode()
    def __call__(self, states, options):
        values = []
        for i in range(0, len(states), self.batch):
            actions = [[(MOVES[n], unpack(child)) for n, child in row]
                       for row in options[i:i + self.batch]]
            logits, _ = self.model([unpack(s) for s in states[i:i + self.batch]], actions)
            values.extend(logits.log_softmax(-1).tolist())
        return values
