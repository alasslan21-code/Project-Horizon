import math
import random
from ursina import *
from panda3d.core import LineSegs

MT_L = 120
MT_TILES = 4
MT_ROWS = 12
NX = 26
SX = 10
SZ = 10
VALLEY = 26


def create_sun():
    R = 23
    top, bot = (255, 214, 64), (255, 40, 125)
    k = 0.72
    root = Entity(parent=camera, position=(0, 12, 250))

    def band(t0, t1):
        y0 = R - 2 * R * t0
        y1 = R - 2 * R * t1
        w0 = math.sqrt(max(R * R - y0 * y0, 0))
        w1 = math.sqrt(max(R * R - y1 * y1, 0))
        tc = (t0 + t1) / 2
        c = [int((top[i] + (bot[i] - top[i]) * tc) * k) for i in range(3)]
        m = Mesh(vertices=[(-w0, y0, 0), (w0, y0, 0), (w1, y1, 0), (-w1, y1, 0)],
                 triangles=[(0, 1, 2), (0, 2, 3)], mode='triangle')
        e = Entity(parent=root, model=m,
                   color=color.hex('%02x%02x%02x' % tuple(c)), unlit=True)
        e.setTwoSided(True)

    for i in range(10):
        band(i * 0.05, (i + 1) * 0.05)
    for t0, t1 in [(0.50, 0.57), (0.60, 0.66), (0.69, 0.74), (0.77, 0.81),
                   (0.84, 0.87), (0.90, 0.925), (0.95, 0.965)]:
        band(t0, t1)
    root.setFogOff()
    return root


def create_mountains():
    rnd = random.Random(7)
    total = MT_ROWS * MT_TILES
    x0 = -(NX - 1) * SX / 2
    heights = []
    for r in range(total):
        row = []
        for i in range(NX):
            x = x0 + i * SX
            edge = min(1.0, max(0.0, (abs(x) - VALLEY) / 30))
            row.append(edge * rnd.uniform(6, 20))
        heights.append(row)

    def H(k, j, i):
        return heights[(k * MT_ROWS + j) % total][i]

    def fill_mesh(k):
        verts, tris = [], []
        for j in range(MT_ROWS + 1):
            for i in range(NX):
                verts.append(Vec3(x0 + i * SX, H(k, j, i), j * SZ))
        for j in range(MT_ROWS):
            for i in range(NX - 1):
                if (H(k, j, i) == 0 and H(k, j, i + 1) == 0 and
                        H(k, j + 1, i) == 0 and H(k, j + 1, i + 1) == 0):
                    continue
                a = j * NX + i
                b = a + 1
                c = a + NX
                d = c + 1
                tris += [(a, c, b), (b, c, d)]
        return Mesh(vertices=verts, triangles=tris, mode='triangle')

    def line_node(k):
        ls = LineSegs()
        ls.setThickness(2)
        ls.setColor(0.12, 0.5, 1.0, 1)
        for j in range(MT_ROWS + 1):
            for i in range(NX - 1):
                a, b = H(k, j, i), H(k, j, i + 1)
                if a == 0 and b == 0:
                    continue
                ls.moveTo(x0 + i * SX, a, j * SZ)
                ls.drawTo(x0 + (i + 1) * SX, b, j * SZ)
        for j in range(MT_ROWS):
            for i in range(NX):
                a, b = H(k, j, i), H(k, j + 1, i)
                if a == 0 and b == 0:
                    continue
                ls.moveTo(x0 + i * SX, a, j * SZ)
                ls.drawTo(x0 + i * SX, b, (j + 1) * SZ)
            for i in range(NX - 1):
                a, b = H(k, j, i), H(k, j + 1, i + 1)
                if a == 0 and b == 0:
                    continue
                ls.moveTo(x0 + i * SX, a, j * SZ)
                ls.drawTo(x0 + (i + 1) * SX, b, (j + 1) * SZ)
        return ls.create()

    tiles = []
    for k in range(MT_TILES):
        tile = Entity(position=(0, -9, 20 + k * MT_L))
        fill = Entity(parent=tile, model=fill_mesh(k), color=color.hex('05000f'))
        fill.setTwoSided(True)
        fill.setLightOff()
        wire = tile.attachNewNode(line_node(k))
        wire.setLightOff()
        wire.setDepthOffset(1)
        tiles.append(tile)

    scene.fog_color = color.hex('03000a')
    scene.fog_density = (70, 300)
    return tiles


def update_mountains(tiles, speed):
    for t in tiles:
        t.z -= speed * time.dt
        if t.z < -MT_L - 40:
            t.z += MT_TILES * MT_L
