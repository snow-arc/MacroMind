import torch
from torch import nn

from macromind_ai.inside.parts import SEEN


class PartsHead(nn.Module):
    def __init__(self, dim, wide=384):
        super().__init__()
        self.norm = nn.LayerNorm(2 * dim)
        self.net = nn.Sequential(
            nn.Dropout(0.1), nn.Linear(2 * dim, wide), nn.GELU(),
            nn.Dropout(0.1), nn.Linear(wide, len(SEEN) + 1))

    def forward(self, patches):
        return self.net(self.norm(patches))


def read_parts(head, patches):
    with torch.no_grad():
        chance = head(patches.float()).softmax(-1)
    food = chance[..., 1:].sum(1)
    return (food / food.sum(1, keepdim=True)).cpu().numpy(), \
        chance.argmax(-1).cpu().numpy()
