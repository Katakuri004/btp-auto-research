"""U-Net (ImageNet ResNet-18 encoder) + along-edge 1-D convolutions + depth and visibility heads.

Input  B x 5 x 256 x W : RGB, signed distance from the edge and a first guess of the hidden boundary.
       The first pass runs with an empty guess. The second gets the interpolation of the first pass.
       Rows are depth, columns follow the edge.
Output depth logits B x 256 x W (one distribution over rows per column) and visibility logits B x W.
"""
import torch, torch.nn as nn, torch.nn.functional as F
import torchvision


def block(i, o):
    return nn.Sequential(nn.Conv2d(i, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(True),
                         nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ReLU(True))


class Along(nn.Module):
    def __init__(self, c, d):
        super().__init__()
        self.net = nn.Sequential(nn.Conv1d(c, c, 5, padding=2 * d, dilation=d), nn.GroupNorm(8, c), nn.GELU(), nn.Dropout(.1),
                                 nn.Conv1d(c, c, 1))

    def forward(self, x):
        return x + self.net(x)


class Net(nn.Module):
    def __init__(self, along=True, pretrained=True, rows=256):
        super().__init__()
        r = torchvision.models.resnet18(weights="IMAGENET1K_V1" if pretrained else None)
        c = nn.Conv2d(5, 64, 7, 2, 3, bias=False)
        with torch.no_grad():
            c.weight[:, :3] = r.conv1.weight
            c.weight[:, 3:] = 0
        self.e = nn.ModuleList([nn.Sequential(c, r.bn1, r.relu), nn.Sequential(r.maxpool, r.layer1), r.layer2, r.layer3, r.layer4])
        self.d = nn.ModuleList([block(512 + 256, 256), block(256 + 128, 128), block(128 + 64, 64), block(64 + 64, 32), block(32, 16)])
        self.out = nn.Conv2d(16, 1, 1)
        self.vis2d = nn.Conv2d(16, 1, 1)
        self.along = along
        if along:
            self.mix = nn.Sequential(nn.Conv1d(2 * rows, 256, 1), *[Along(256, d) for d in (1, 2, 4, 8, 16, 32)])
            self.depth = nn.Conv1d(256, rows, 1)
            nn.init.zeros_(self.depth.weight), nn.init.zeros_(self.depth.bias)
            self.vis = nn.Conv1d(256, 1, 1)

    def forward(self, x):
        f = []
        for e in self.e:
            x = e(x)
            f.append(x)
        for i, d in enumerate(self.d):
            x = F.interpolate(x, scale_factor=2, mode="nearest")
            if i < 4:
                x = torch.cat([x, f[3 - i]], 1)
            x = d(x)
        a, v = self.out(x)[:, 0], self.vis2d(x)[:, 0]
        if not self.along:
            return a, v.logsumexp(1) - 5.5
        h = self.mix(torch.cat([a, v], 1))
        return a + self.depth(h), self.vis(h)[:, 0]
