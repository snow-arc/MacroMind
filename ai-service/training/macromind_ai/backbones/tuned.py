import copy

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
        self.tail = copy.deepcopy(last_layers(self.trunk, self.depth))
        self.tail.load_state_dict(saved["state_dict"])

    def forward(self, x):
        return self.tail(first_layers(self.trunk, self.depth, x))

    def pair(self, x):
        tokens = first_layers(self.trunk, self.depth, x)
        plain = last_layers(self.trunk, self.depth)
        return self.tail(tokens[:-1]), plain(tokens)
