#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Two-way (crossed RH + LH) thread generator: screw and knurled nuts as STL.

Geometry (reverse-engineered from the classic printable "two-way screw"):
the screw surface is the INTERSECTION of a right-hand and a left-hand
multi-start V thread of the same pitch. At any point the radius is

    r(theta, z) = min(f(z - s), f(z + s)),   s = lead * theta / (2 pi)

where f is the axial tooth profile (60 deg V, small crest flat, root clipped)
and lead = pitch * starts. The two helices cross on a checkerboard of creases
(theta = k * 180/starts deg, z = k * pitch/2), so a nut of either hand runs
on the same screw. A nut is a single-hand thread of the same profile, offset
radially by the print clearance.

The mesh is sampled straight from that formula (exact up to the grid step),
so no CAD boolean is involved. Only numpy is needed:

    uv run two-way-thread.py --out exports/thread            # defaults: M12
    python3 two-way-thread.py --diameter 12 --length 9 --part screw

Units are mm. Scale model: the reference screw is D 30, pitch 25/6, 6 starts,
depth 3.5; the defaults are the same proportions at D 12 (factor 0.4).
"""
import argparse
import math
import os
import struct

import numpy as np


# ---------------------------------------------------------------- profile
def tooth(depth, pitch, flank_half_angle, crest):
    """Radius offset below the crest (<= 0) as a function of axial position u."""
    t = math.tan(math.radians(flank_half_angle))

    def f(u):
        u = np.mod(u, pitch)
        d = np.maximum(np.minimum(u, pitch - u) - crest / 2, 0.0)
        return -np.minimum(d / t, depth)

    return f


# ---------------------------------------------------------------- meshing
def grid_surface(V, outward=True):
    """Quads between consecutive rows of a (rows, cols, 3) periodic grid."""
    a = V[:-1]
    b = np.roll(V[:-1], -1, axis=1)
    c = np.roll(V[1:], -1, axis=1)
    d = V[1:]
    t1 = np.stack([a, b, c], 2) if outward else np.stack([a, c, b], 2)
    t2 = np.stack([a, c, d], 2) if outward else np.stack([a, d, c], 2)
    return np.concatenate([t1.reshape(-1, 3, 3), t2.reshape(-1, 3, 3)])


def fan_cap(ring, z, up):
    cen = np.broadcast_to(np.array([0.0, 0.0, z]), ring.shape)
    nxt = np.roll(ring, -1, axis=0)
    return np.stack([cen, ring, nxt], 1) if up else np.stack([cen, nxt, ring], 1)


def annulus_cap(inner, outer, up):
    i2, o2 = np.roll(inner, -1, axis=0), np.roll(outer, -1, axis=0)
    if up:
        return np.concatenate([np.stack([inner, outer, o2], 1), np.stack([inner, o2, i2], 1)])
    return np.concatenate([np.stack([inner, o2, outer], 1), np.stack([inner, i2, o2], 1)])


def to_xyz(R, TH, Z):
    R, TH, Z = np.broadcast_arrays(R, TH, Z)
    return np.stack([R * np.cos(TH), R * np.sin(TH), Z], -1)


# ---------------------------------------------------------------- parts
def screw(a):
    rmaj = a.diameter / 2
    lead = a.pitch * a.starts
    f = tooth(a.depth, a.pitch, a.flank, a.crest)
    th = np.linspace(0, 2 * np.pi, a.theta_steps, endpoint=False)
    nz = max(2, int(math.ceil(a.length / a.pitch * 2 * a.z_steps)))
    z = np.linspace(0, a.length, nz + 1)
    TH, Z = np.meshgrid(th, z)
    s = lead * TH / (2 * np.pi)
    R = rmaj + np.minimum(f(Z - s), f(Z + s))
    if a.tip > 0:  # lead-in cone at the free end, down to just below the root
        rtip = rmaj - a.depth - 0.2
        R = np.minimum(R, rtip + (a.length - Z) * (rmaj - rtip) / a.tip)
    z0 = 0.0
    tris = []
    if a.base_height > 0:  # flat flange for a standalone test print
        z0 = a.base_height
        Z = Z + z0
        Rb = np.full((2, len(th)), a.base_diameter / 2)
        Zb = np.array([[0.0], [z0]]) * np.ones((1, len(th)))
        Vb = to_xyz(Rb, TH[:2], Zb)
        tris += [grid_surface(Vb), fan_cap(Vb[0], 0.0, up=False),
                 annulus_cap(to_xyz(R[0], th, z0), Vb[1], up=True)]
    else:
        tris.append(fan_cap(to_xyz(R[0], th, z0), z0, up=False))
    V = to_xyz(R, TH, Z)
    tris += [grid_surface(V), fan_cap(V[-1], z0 + a.length, up=True)]
    return np.concatenate(tris)


def nut(a, hand):
    """hand = +1 right, -1 left. Knurled outside, single-hand thread inside."""
    rmaj = a.diameter / 2
    lead = a.pitch * a.starts
    f = tooth(a.depth, a.pitch, a.flank, a.crest)
    H = a.nut_height
    th = np.linspace(0, 2 * np.pi, a.theta_steps, endpoint=False)
    nz = max(4, int(math.ceil(H / a.pitch * 2 * a.z_steps)))
    z = np.linspace(0, H, nz + 1)
    TH, Z = np.meshgrid(th, z)
    s = lead * TH / (2 * np.pi)
    Ri = rmaj + a.clearance + f(Z - hand * s)
    cs = a.nut_countersink  # 45 deg entry chamfer on both faces
    edge = np.minimum(Z, H - Z)
    Ri = np.maximum(Ri, rmaj + a.clearance + cs - edge)
    Rk = a.nut_diameter / 2
    Ro = Rk - a.knurl_depth * 0.5 * (1 - np.cos(a.knurl_count * TH))
    Ro = np.minimum(Ro, Rk - a.nut_chamfer + edge)
    Vo, Vi = to_xyz(Ro, TH, Z), to_xyz(Ri, TH, Z)
    return np.concatenate([grid_surface(Vo, True), grid_surface(Vi, False),
                           annulus_cap(Vi[0], Vo[0], up=False),
                           annulus_cap(Vi[-1], Vo[-1], up=True)])


# ---------------------------------------------------------------- output
def write_stl(T, path, name):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    rec = np.zeros(len(T), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, T
    with open(path, "wb") as fh:
        fh.write(name.encode()[:80].ljust(80, b" "))
        fh.write(struct.pack("<I", len(T)))
        fh.write(rec.tobytes())


def volume(T):
    return float(np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() / 6)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = p.add_argument_group("thread")
    g.add_argument("--diameter", type=float, default=12.0, help="major diameter")
    g.add_argument("--pitch", type=float, default=25 / 6 * 0.4, help="axial crest spacing of one hand")
    g.add_argument("--starts", type=int, default=6, help="starts per hand (lead = pitch * starts)")
    g.add_argument("--depth", type=float, default=1.4, help="thread depth (radial)")
    g.add_argument("--flank", type=float, default=30.0, help="flank half-angle, deg (30 = 60 deg V)")
    g.add_argument("--crest", type=float, default=0.04, help="crest flat width")
    g = p.add_argument_group("screw")
    g.add_argument("--length", type=float, default=9.0, help="threaded length")
    g.add_argument("--tip", type=float, default=1.2, help="lead-in cone length at the free end")
    g.add_argument("--base-height", type=float, default=0.0, help="flange under the thread (test print)")
    g.add_argument("--base-diameter", type=float, default=20.0)
    g = p.add_argument_group("nut")
    g.add_argument("--clearance", type=float, default=0.3, help="radial print clearance")
    g.add_argument("--nut-height", type=float, default=7.0)
    g.add_argument("--nut-diameter", type=float, default=22.0, help="knurl outer diameter")
    g.add_argument("--knurl-count", type=int, default=24)
    g.add_argument("--knurl-depth", type=float, default=0.8)
    g.add_argument("--nut-chamfer", type=float, default=0.6, help="outer edge chamfer")
    g.add_argument("--nut-countersink", type=float, default=0.6, help="thread entry chamfer")
    g = p.add_argument_group("output")
    g.add_argument("--part", choices=["all", "screw", "nut-rh", "nut-lh"], default="all")
    g.add_argument("--prefix", default="two-way-m12")
    g.add_argument("--out", default=".")
    g.add_argument("--theta-steps", type=int, default=360, help="samples per turn")
    g.add_argument("--z-steps", type=int, default=8, help="samples per half pitch")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    parts = {"screw": lambda: screw(a), "nut-rh": lambda: nut(a, 1), "nut-lh": lambda: nut(a, -1)}
    for name, make in parts.items():
        if a.part not in ("all", name):
            continue
        T = make()
        path = os.path.join(a.out, f"{a.prefix}-{name}.stl")
        write_stl(T, path, f"{a.prefix}-{name}")
        print(f"{path}: {len(T)} triangles, volume {volume(T):.1f} mm3")


if __name__ == "__main__":
    main()
