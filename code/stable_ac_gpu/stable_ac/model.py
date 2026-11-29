"""A shared actor and critic for balanced finite presentations.

The integer labels on letters are used only for equality and incidence.
Word positions and signs carry information. Relator and generator slots use
shared weights, and their contributions to the state embedding are summed.
"""

import math
from collections.abc import Sequence
from functools import lru_cache

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from .env import Move, State


_MOVE_ID = {name: i for i, name in enumerate(
    ("invert", "multiply", "conjugate", "stabilize", "destabilize")
)}


@lru_cache(maxsize=8192)
def _state_stats(state: State) -> tuple[float, ...]:
    lengths = tuple(map(len, state))
    positive_singletons = {w[0] for w in state if len(w) == 1 and w[0] > 0}
    return (
        math.log1p(len(state)),
        math.log1p(sum(lengths)),
        math.log1p(max(lengths, default=0)),
        len(positive_singletons) / max(1, len(state)),
    )


class ActorCritic(nn.Module):
    """Return legal move logits [batch, actions] and state values [batch].

    Each action list contains (Move, successor) pairs. The move indices
    refer to the supplied input state. The ordinary environment interface
    returns indices into its canonical state. Padding logits are -inf.
    An empty action list still yields a value for bootstrapping.
    """

    def __init__(self, hidden_dim: int = 64):
        super().__init__()
        if hidden_dim < 1:
            raise ValueError("hidden_dim must be positive")
        self.hidden_dim = h = hidden_dim
        self.token_seed = nn.Linear(9, h)
        self.generator_seed = nn.Linear(h + 1, h)
        self.token_context = nn.Linear(4 * h, h)
        self.word_context = nn.Linear(3 * h + 1, h)
        self.generator_context = nn.Linear(2 * h, h)
        self.state_context = nn.Sequential(nn.Linear(2 * h + 4, h), nn.Tanh())
        self.move_embedding = nn.Embedding(len(_MOVE_ID), h)
        self.actor = nn.Sequential(nn.Linear(5 * h + 5, h), nn.Tanh(), nn.Linear(h, 1))
        self.critic = nn.Sequential(nn.Linear(h, h), nn.Tanh(), nn.Linear(h, 1))

    def _encode(self, states: Sequence[State]) -> tuple[Tensor, Tensor, Tensor]:
        device = self.token_seed.weight.device
        dtype = self.token_seed.weight.dtype
        batch_size = len(states)
        rank = max(1, max(map(len, states)))
        width = max(1, max((len(w) for state in states for w in state), default=0))
        blank = (0,) * width
        rows = [
            [tuple(w) + (0,) * (width - len(w)) for w in state]
            + [blank] * (rank - len(state))
            for state in states
        ]
        letters = torch.tensor(rows, device=device)
        ranks = torch.tensor([len(s) for s in states], device=device)
        mask = letters.ne(0)
        lengths = mask.sum(-1, keepdim=True)
        position = torch.arange(width, device=device)
        absolute = letters.abs()
        nearby = F.pad(absolute, (2, 2))
        features = torch.stack([
            letters.sign(),
            (position / (lengths - 1).clamp_min(1)).expand_as(letters),
            lengths.to(dtype).log1p().expand_as(letters),
            (position == 0).expand_as(letters),
            (position == lengths - 1),
            absolute == nearby[..., :width],
            absolute == nearby[..., 1:width + 1],
            absolute == nearby[..., 3:width + 3],
            absolute == nearby[..., 4:width + 4],
        ], dim=-1).to(dtype)
        tokens = F.silu(self.token_seed(features)) * mask.unsqueeze(-1)

        # Bounded ranks make a dense token-to-generator incidence matrix small.
        # Multiplication in both directions passes messages without assigning
        # any learned parameter to a particular generator name.
        slots = torch.arange(1, rank + 1, device=device)
        incidence = (absolute.reshape(batch_size, -1, 1) == slots).to(dtype)
        incoming = incidence.transpose(1, 2)
        counts = incoming.sum(-1, keepdim=True)
        token_means = incoming.bmm(tokens.flatten(1, 2)) / counts.clamp_min(1)
        generators = F.silu(self.generator_seed(torch.cat([token_means, counts.log1p()], -1)))
        lifted = incidence.bmm(generators).reshape_as(tokens)

        # The neighbors are ordered. Neither word reversal nor rotation is free.
        around = F.pad(tokens, (0, 0, 1, 1))
        neighborhood = torch.cat([
            around[:, :, :width], tokens, around[:, :, 2:], lifted
        ], dim=-1)
        tokens = F.silu(self.token_context(neighborhood)) * mask.unsqueeze(-1)
        first = tokens[:, :, 0]
        last_slot = (lengths - 1).clamp_min(0).unsqueeze(-1)
        last = tokens.gather(2, last_slot.expand(-1, -1, -1, self.hidden_dim)).squeeze(2)
        word_features = torch.cat([
            tokens.sum(2) / lengths.clamp_min(1), first, last, lengths.to(dtype).log1p()
        ], dim=-1)
        words = F.silu(self.word_context(word_features))
        # Aggregate contextualized relators back onto each generator for moves
        # that select a generator as their second operand.
        word_incidence = incidence.reshape(batch_size, rank, width, rank).sum(2)
        incident_words = word_incidence.transpose(1, 2).bmm(words) / counts.clamp_min(1)
        generators = F.silu(self.generator_context(torch.cat([generators, incident_words], -1)))

        present = (slots <= ranks.unsqueeze(1)).unsqueeze(-1)
        summaries = (torch.cat([words, generators], -1) * present).sum(1)
        summaries = summaries / ranks.clamp_min(1).unsqueeze(1)
        stats = torch.tensor([_state_stats(s) for s in states], device=device, dtype=dtype)
        context = self.state_context(torch.cat([summaries, stats], -1))
        return context, words, generators

    def forward(
        self, states: Sequence[State], action_lists: Sequence[Sequence[tuple[Move, State]]],
    ) -> tuple[Tensor, Tensor]:
        if not states or len(states) != len(action_lists):
            raise ValueError("supply a nonempty batch and one action list per state")
        context, words, generators = self._encode(states)
        device, dtype = context.device, context.dtype
        batch_size = len(states)
        action_count = max(1, max(map(len, action_lists)))
        indices, features = [], []
        for state, options in zip(states, action_lists):
            base = _state_stats(state)
            operands, scalars = [], []
            for move, successor in options:
                # Index zero denotes an unused operand, with a zero embedding.
                operands.append((
                    _MOVE_ID[move.kind], move.i + 1,
                    move.j + 1 if move.kind == "multiply" else 0,
                    move.j + 1 if move.kind in ("conjugate", "destabilize") else 0,
                ))
                differences = tuple(v - u for u, v in zip(base, _state_stats(successor)))
                sign = move.sign if move.kind in ("multiply", "conjugate") else 0
                scalars.append((sign, *differences))
            padding = action_count - len(options)
            indices.append(operands + [(0, 0, 0, 0)] * padding)
            features.append(scalars + [(0,) * 5] * padding)

        kinds, target, source, generator = torch.tensor(indices, device=device).unbind(-1)
        batch = torch.arange(batch_size, device=device).unsqueeze(1)
        words = F.pad(words, (0, 0, 1, 0))
        generators = F.pad(generators, (0, 0, 1, 0))
        inputs = torch.cat([
            context.unsqueeze(1).expand(-1, action_count, -1),
            self.move_embedding(kinds), words[batch, target], words[batch, source],
            generators[batch, generator], torch.tensor(features, dtype=dtype, device=device),
        ], dim=-1)
        logits = self.actor(inputs).squeeze(-1)
        counts = torch.tensor([len(options) for options in action_lists], device=device)
        valid = torch.arange(action_count, device=device) < counts.unsqueeze(1)
        return logits.masked_fill(~valid, -torch.inf), self.critic(context).squeeze(-1)
