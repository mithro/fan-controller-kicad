# SPDX-License-Identifier: Apache-2.0
"""Trace the copper of the power board from the straightened solder-side photo (photo 9).

Copper under the green solder mask shows lighter than bare board, so a colour
threshold separates it. Each connected patch of copper (an "island") is named
by the net given for a seed point inside it in SEEDS below. Every seed was
checked by eye on zoomed crops of the photo; the note says what was seen.

Writes tools/photo_copper.json (solder-side view, mm from the board's top-left
corner as seen in photo 9):
  islands: the copper exactly as segmented, per net, for the overlays
  zones:   the same copper, joined to its own pads, one outline (with holes)
           per separate piece, which gen_pcb.py turns into B.Cu zones

Needs numpy, scipy, Pillow, scikit-image and shapely.
"""
import json
import os
import sys

import numpy as np
import scipy.ndimage as nd
from PIL import Image
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union
from skimage import measure

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import netlist_data as D  # noqa: E402
import pcb_data as PD  # noqa: E402

PHOTO = os.path.join(HERE, "..", "docs", "photos", "photo-09-solder-side-straightened.png")
S = 12.0          # pixels per mm in the straightened photo
MIN_AREA = 150    # px; smaller patches are noise, silkscreen or solder glare

# (x, y) in mm inside an island, the net it carries, and how sure we are.
# "traced": the copper runs pad to pad in the photo.  "probable": the copper
# stops at a solder blob or silkscreen edge, so the join is likely but hidden.
SEEDS = [
    (9.6, 20.2, "MAINS_L", "traced", "P5 pin 1, T1 primary, K1 NO: one wide area with a tinned strip"),
    (23.8, 5.6, "MAINS_N", "traced", "P5 pin 2, P4 pin 1, T1 other primary"),
    (42.0, 3.5, "FAN_L_SW", "traced", "P4 pin 2 down to K1 COM inside the isolation slot"),
    (3.9, 34.4, "AC1", "traced", "T1 secondary pin and BD1 AC lead"),
    (29.6, 34.6, "AC2", "traced", "T1 secondary pin and BD1 AC lead"),
    (22.8, 32.2, "AC2", "traced", "BD1 AC lead (same pad as above)"),
    (21.8, 48.1, "V_RAW", "traced", "copper area round the P1 tab: BD1 + lead, R7, E3 +"),
    (3.0, 44.1, "V_RAW", "traced", "same area, left of the P1 tab"),
    (10.6, 41.5, "V_RAW", "traced", "same area, strip above the P1 tab"),
    (5.8, 50.6, "V_RAW", "traced", "same area, below the P1 tab"),
    (34.2, 40.3, "V_RAW", "traced", "E3 + to C1 to U2 input and wire link JP2"),
    (37.8, 29.8, "V_RAW", "traced", "K1 coil pin 2 to wire link JP2"),
    (43.2, 30.4, "V_RAW", "traced", "K1 coil feed on to wire link JP3"),
    (55.4, 30.5, "V_RAW", "traced", "wire link JP3 to D5 cathode"),
    (56.9, 34.3, "V_RAW", "probable", "buzzer + pad; joins the JP3 copper at a narrow neck"),
    (41.1, 33.2, "+5V", "traced", "U2 output to D4 anode"),
    (67.4, 5.4, "GND", "traced", "wide frame: P3 pin 2, C4, battery -, E5 -, loops round P3 pin 1"),
    (57.0, 14.3, "GND", "traced", "track from the frame, under R6 between its pads, round the buzzer"),
    (56.8, 10.6, "GND", "traced", "same track just below R6"),
    (52.9, 36.0, "GND", "traced", "same track on to Q3 emitter and under R4"),
    (46.2, 35.5, "GND", "traced", "same track under R4 and D4"),
    (40.7, 35.4, "GND", "traced", "same track on to U2 middle lead"),
    (36.8, 35.5, "GND", "traced", "U2 middle lead to C1"),
    (31.0, 38.0, "GND", "traced", "C1 to E3 -"),
    (27.2, 40.8, "GND", "probable", "E3 - towards R7; ends at R7's silkscreen outline"),
    (23.8, 40.8, "GND", "probable", "BD1 - lead to R7"),
    (80.3, 37.2, "GND", "traced", "E5 - on the frame's right edge"),
    (71.9, 40.2, "VDD", "traced", "JP1 pad 2, down the right side, along the bottom edge to J10 +, D4 cathode"),
    (82.8, 42.7, "VDD", "traced", "copper area with E5 +, R1, P2 tab"),
    (78.1, 44.2, "VDD", "traced", "same area, inside the P2 tab outline"),
    (76.8, 24.7, "BAT+", "traced", "battery + to R1"),
    (51.4, 24.2, "RLY_DRV", "traced", "K1 coil pin 5 to D5 anode"),
    (49.8, 29.1, "RLY_DRV", "traced", "K1 coil pin 5 to Q3 collector"),
    (47.2, 39.7, "RELAY", "traced", "J10 pad R to R4"),
    (58.5, 7.0, "NTC_SENSE", "traced", "P3 pin 1 (probe) to R6 and C4"),
    (59.9, 11.6, "NTC_SENSE", "traced", "from between R6 and C4, down past the buzzer"),
    (62.5, 32.5, "NTC_SENSE", "traced", "round the buzzer"),
    (42.6, 42.0, "NTC_SENSE", "traced", "on to J10 pad N"),
    (53.9, 14.0, "VDD", "traced", "R6 to wire link JP1 (silkscreen J1), whose other end is on VDD"),
    (44.9, 43.1, "BUZZER", "traced", "J10 pad B to R5"),
    (64.9, 42.7, "BUZ_N", "traced", "buzzer - pad to Q4 collector"),
]
# Joins between islands that the photo cannot show: copper running under a part's
# body, or a neck too narrow for the colour threshold. (seed A, seed B, net, note)
BRIDGES = [
    ((67.4, 5.4), (56.8, 10.6), "GND", "under R6's body, between its pads"),
    ((56.8, 10.6), (57.0, 14.3), "GND", "below R6"),
    ((57.0, 14.3), (52.9, 36.0), "GND", "beside the buzzer"),
    ((52.9, 36.0), (46.2, 35.5), "GND", "under R4's body, between its pads"),
    ((46.2, 35.5), (40.7, 35.4), "GND", "under D4's body, between its pads"),
    ((58.5, 7.0), (59.9, 11.6), "NTC_SENSE", "under R6's and C4's pads and silkscreen outlines"),
    ((59.9, 11.6), (62.5, 32.5), "NTC_SENSE", "narrow neck above the buzzer"),
    ((62.5, 32.5), (42.6, 42.0), "NTC_SENSE", "narrow neck below the buzzer"),
    ((55.4, 30.5), (56.9, 34.3), "V_RAW", "narrow neck between JP3 and the buzzer + pad (probable)"),
    ((29.6, 34.6), (22.8, 32.2), "AC2", "under the solder blob joining BD1's AC lead to T1's pin"),
]
# Copper hidden in the photo (glue, glare) that the netlist needs; drawn hatched
# in the overlays as not visible.
HIDDEN = [
    ("GND", [(72.0, 0.8), (80.5, 0.8), (80.5, 8.2), (72.0, 8.2)], "battery - pad under blue glue and residue"),
]


def segment():
    a = np.asarray(Image.open(PHOTO).convert("RGB")).astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    m = ((G - B) > 20) & (R > 95)
    m = nd.binary_opening(m, iterations=1)
    lab, n = nd.label(m)
    sizes = nd.sum(m, lab, range(n + 1))
    return lab, sizes


def label_at(lab, sizes, xy):
    x, y = xy
    L = lab[int(y * S), int(x * S)]
    if L == 0:
        _, idx = nd.distance_transform_edt(lab == 0, return_indices=True)
        L = lab[idx[0][int(y * S), int(x * S)], idx[1][int(y * S), int(x * S)]]
    if sizes[L] < MIN_AREA:
        raise SystemExit(f"seed {x},{y} is not on an island")
    return L


def island_polys(mask):
    """Outer rings and holes of one island, in mm (solder-side view)."""
    pad = np.pad(mask, 1).astype(float)
    rings = []
    for c in measure.find_contours(pad, 0.5):
        pts = [((x - 1 + 0.5) / S, (y - 1 + 0.5) / S) for y, x in c]
        if len(pts) >= 4:
            rings.append(Polygon(pts).buffer(0))
    rings.sort(key=lambda p: -p.area)
    out = []
    for r in rings:
        for i, o in enumerate(out):
            if o.contains(r.representative_point()):
                out[i] = o.difference(r)
                break
        else:
            out.append(r)
    return unary_union(out)


def ring_pts(p, tol=0.06):
    p = p.simplify(tol)
    return [[round(x, 3), round(y, 3)] for x, y in list(p.exterior.coords)[:-1]]


def main():
    lab, sizes = segment()
    pinnet = {(p["ref"], k): v for p in D.P for k, v in p["pins"].items()}
    per_net, seen = {}, {}
    for x, y, net, how, note in SEEDS:
        L = label_at(lab, sizes, (x, y))
        if L in seen and seen[L][0] != net:
            raise SystemExit(f"island at {x},{y} named {net} and {seen[L][0]}")
        seen[L] = (net, how, note, (x, y))
    islands = []
    for L, (net, how, note, seed) in seen.items():
        poly = island_polys(lab == L)
        per_net.setdefault(net, []).append(poly)
        geoms = poly.geoms if poly.geom_type == "MultiPolygon" else [poly]
        islands.append(dict(net=net, how=how, note=note, seed=seed, area_mm2=round(poly.area, 2),
                            rings=[ring_pts(g, 0.04) for g in geoms],
                            holes=[[[round(x, 3), round(y, 3)] for x, y in list(h.coords)[:-1]]
                                   for g in geoms for h in g.interiors]))
    unnamed = [int(L) for L in range(1, len(sizes)) if sizes[L] >= MIN_AREA and L not in seen]
    # zones: copper plus its own pads, so KiCad's fill joins them. One zone per separate
    # piece of copper, with its holes.
    zones = []
    board = box(0, 0, PD.BOARD_W, PD.BOARD_H).buffer(-0.3)
    isl = {L: island_polys(lab == L) for L in seen}
    bridges = []
    for sa, sb, net, note in BRIDGES:
        A, B = isl[label_at(lab, sizes, sa)], isl[label_at(lab, sizes, sb)]
        pa, pb = nearest_points(A, B)
        bridges.append(dict(net=net, note=note, line=[[round(pa.x, 3), round(pa.y, 3)], [round(pb.x, 3), round(pb.y, 3)]]))
    for net, polys in per_net.items():
        cu = unary_union([p.buffer(0.08) for p in polys])
        add = [LineString(b["line"]).buffer(0.25) for b in bridges if b["net"] == net]
        # a piece of one island that the threshold cut off: join it back to the rest
        for p in polys:
            parts = list(p.geoms) if p.geom_type == "MultiPolygon" else [p]
            parts.sort(key=lambda g: -g.area)
            for g in parts[1:]:
                pa, pb = nearest_points(g, parts[0])
                add.append(LineString([pa, pb]).buffer(0.2))
        # join each of the net's pads to every piece of its copper that reaches it: the solder
        # blob on a pad hides the last bit of copper, so the threshold stops short of the pad
        pieces = list(cu.geoms) if cu.geom_type == "MultiPolygon" else [cu]
        for ref, d in PD.POWER.items():
            for num, (px, py) in d["pads"].items():
                if pinnet.get((ref, num)) != net:
                    continue
                c = Point(px, py)
                if d["kind"] == "tab":
                    land = box(*d["land"])
                    hits = [g for g in pieces if g.distance(land) < 0.6]
                    if hits:
                        add.append(land)
                    continue
                # how far the copper may stop short of the pad centre: big pads carry big blobs
                reach = {"joint": 2.3, "terminal": 2.5, "transformer": 2.5}.get(d["kind"], 2.0 if d["side"] == "F" else 1.8)
                hits = [g for g in pieces if g.distance(c) < reach]
                for g in hits:
                    add.append(LineString([c, nearest_points(g, c)[0]]).buffer(0.3))
                if hits:
                    add.append(c.buffer(1.1 if d["side"] == "F" else 1.0))
        add += [Polygon(pts) for n, pts, _ in HIDDEN if n == net]
        cu = unary_union([cu] + add).intersection(board)
        for p in (cu.geoms if cu.geom_type == "MultiPolygon" else [cu]):
            if p.area < 0.05:
                continue
            p = p.simplify(0.05)
            zones.append(dict(net=net, pts=ring_pts(p, 0.0),
                              holes=[[[round(x, 3), round(y, 3)] for x, y in list(h.coords)[:-1]]
                                     for h in p.interiors if Polygon(h).area > 0.05]))
    out = dict(source=os.path.relpath(PHOTO, os.path.join(HERE, "..")), px_per_mm=S, view="solder side, as photographed",
               islands=islands, bridges=bridges, zones=zones, hidden=[dict(net=n, pts=p, note=t) for n, p, t in HIDDEN],
               unnamed_islands=len(unnamed))
    json.dump(out, open(os.path.join(HERE, "photo_copper.json"), "w"), indent=0)
    print(f"{len(islands)} named islands on {len(per_net)} nets, {len(zones)} zones, {len(unnamed)} small unnamed patches left out")


if __name__ == "__main__":
    main()
