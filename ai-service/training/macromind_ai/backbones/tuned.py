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


def patches_of(tokens, late):
    return torch.cat([nn.functional.layer_norm(t.float(), t.shape[-1:])
                      for t in (tokens, late)], dim=-1)


def read_patches(tower, x):
    tokens, late = tower.layers(x)
    return (tower.look(tokens[:-1]), tower.trunk.attn_pool(late),
            patches_of(tokens[:-1], late[:-1]))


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

    def layers(self, x):
        tokens = first_layers(self.trunk, self.depth, x)
        return tokens, self.trunk.norm(
            self.trunk.blocks[-self.depth:](tokens))

    def pair(self, x):
        tokens, late = self.layers(x)
        return self.look(tokens[:-1]), self.trunk.attn_pool(late)
