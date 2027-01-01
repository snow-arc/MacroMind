import copy

import torch
from torch import nn


def last_layers(trunk, depth):
    return nn.Sequential(*trunk.blocks[-depth:], trunk.norm, trunk.attn_pool)


def first_layers(trunk, depth, x):
    return trunk.blocks[:-depth](trunk._pos_embed(trunk.patch_embed(x)))


def split_last(forward):
    def run(x):
        out = forward(x)
        return out[:-1], out
    return run


class TunedTower(nn.Module):
    def __init__(self, vision, saved):
        super().__init__()
        self.depth = saved["depth"]
        self.trunk = vision.trunk
        plain = last_layers(self.trunk, self.depth)
        self.tails = nn.ModuleList()
        for state in saved["tails"]:
            self.tails.append(copy.deepcopy(plain))
            self.tails[-1].load_state_dict(state)

    def look(self, tokens):
        return torch.cat([nn.functional.normalize(tail(tokens), dim=1)
                          for tail in self.tails], dim=1)

    def forward(self, x):
        return self.look(first_layers(self.trunk, self.depth, x))

    def pair(self, x):
        tokens = first_layers(self.trunk, self.depth, x)
        plain = last_layers(self.trunk, self.depth)
        return self.look(tokens[:-1]), plain(tokens)
