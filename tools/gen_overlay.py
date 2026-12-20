# SPDX-License-Identifier: Apache-2.0
"""Overlay the KiCad PCB on the photos and name every visible track and part.

Reads the straightened and cropped photos in docs/photos, the copper traced from
photo 9 (tools/photo_copper.json, made by photo_trace.py) and the PCB as KiCad
builds it (tools/pcb_geometry.json, made by dump_pcb.py). Writes PNGs to
docs/overlay/.

  power-solder-side.png           photo 9, solder side: every copper area named by net
  power-solder-side-zoom-*.png    the same at twice the size, in four overlapping parts
  power-component-side.png        photo 10, component side: parts and wire links
  display-photo-27.png, -28.png   the display board end seen in photos 27 and 28

Needs numpy, Pillow and shapely.  Usage: python3 -I tools/gen_overlay.py
"""
import colorsys
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon
from shapely.ops import polylabel

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import netlist_data as D  # noqa: E402
import pcb_data as PD  # noqa: E402

OUT = os.path.join(ROOT, "docs", "overlay")
PHOTOS = os.path.join(ROOT, "docs", "photos")
CU = json.load(open(os.path.join(HERE, "photo_copper.json")))
G = json.load(open(os.path.join(HERE, "pcb_geometry.json")))
PINNET = {(p["ref"], k): v for p in D.P for k, v in p["pins"].items()}
PART = {p["ref"]: p for p in D.P}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PX0, PY0 = 100.0, 100.0           # power board origin in the PCB (component-side view)
DX0, DY0 = 100.0, 170.0           # display board origin

NET_COLOUR = {
    "GND": "#f4f4f4", "VDD": "#22e4ff", "V_RAW": "#ffd60a", "+5V": "#ff8a1f", "BAT+": "#ff7eb6",
    "MAINS_L": "#ff3b3b", "MAINS_N": "#4f8dff", "FAN_L_SW": "#c58cff", "AC1": "#b14cff", "AC2": "#ff4fd8",
    "RLY_DRV": "#7dff5a", "RELAY": "#ffb38a", "NTC_SENSE": "#ff5d73", "BUZZER": "#b8f26b", "BUZ_N": "#4fe3c1",
    "Q3_B": "#ffe08a", "Q4_B": "#9ad0ff",
}
NET_MEANING = {
    "MAINS_L": "110 VAC live in", "MAINS_N": "110 VAC neutral", "FAN_L_SW": "live switched to the fans",
    "AC1": "12 VAC from T1", "AC2": "12 VAC from T1", "V_RAW": "rectified DC, about 12-16 V",
    "+5V": "78L05 output", "VDD": "logic supply after D4", "BAT+": "backup cell +", "GND": "ground",
    "RLY_DRV": "relay coil, switched by Q3", "RELAY": "relay on/off from the MCU", "NTC_SENSE": "temperature probe signal",
    "BUZZER": "buzzer drive from the MCU", "BUZ_N": "buzzer -, switched by Q4",
}


def colour(net):
    if net in NET_COLOUR:
        return NET_COLOUR[net]
    h = (sum(map(ord, net)) * 0.137) % 1.0
    r, g, b = colorsys.hsv_to_rgb(h, 0.55, 1.0)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def rgb(c, a=255):
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def ink(c):
    r, g, b, _ = rgb(c)
    return (0, 0, 0, 255) if (0.299 * r + 0.587 * g + 0.114 * b) > 140 else (255, 255, 255, 255)


def font(size, bold=True):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def pad_net(ref, num):
    return PINNET.get((ref, num)) or "?"


def part_label(ref):
    p = PART.get(ref)
    if not p:
        return ref
    v = p["value"]
    if v in ("not read", "") or v.lower().startswith("mountinghole"):
        return f"{ref} (value not read)" if v == "not read" else ref
    return f"{ref} {v}"


# ---------------------------------------------------------------------------
# drawing helpers
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, img, scale):
        self.img = img.convert("RGBA")
        self.layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.layer)
        self.taken = []          # label rectangles already placed
        self.scale = scale

    def free(self, r, pad=2):
        x0, y0, x1, y1 = r
        W, H = self.img.size
        if x0 < 2 or y0 < 2 or x1 > W - 2 or y1 > H - 2:
            return False
        return all(x1 + pad < a or x0 - pad > c or y1 + pad < b or y0 - pad > e for a, b, c, e in self.taken)

    def dashed(self, pts, fill, width, dash=8, gap=6):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            L = math.hypot(x2 - x1, y2 - y1)
            n = max(1, int(L // (dash + gap)))
            for i in range(n + 1):
                a, b = i * (dash + gap) / max(L, 1e-6), min(1.0, (i * (dash + gap) + dash) / max(L, 1e-6))
                if a >= 1:
                    break
                self.d.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a), (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)], fill=fill, width=width)

    def label(self, text, ax, ay, bg, size, tries=None, leader=True, bold=True, fg=None):
        """Put a boxed label at (ax, ay), or as near as it fits, with a leader line back to it."""
        f = font(size, bold)
        lines = text.split("\n")
        w = max(self.d.textlength(t, font=f) for t in lines) + 8
        h = (size + 3) * len(lines) + 4
        cand = [(0, 0)]
        step = size * 1.6
        for k in (1, 2, 3, 4, 6, 8):
            for ang in range(0, 360, 30):
                cand.append((math.cos(math.radians(ang)) * step * k, math.sin(math.radians(ang)) * step * k))
        for dx, dy in (tries or cand):
            x0, y0 = ax + dx - w / 2, ay + dy - h / 2
            r = (x0, y0, x0 + w, y0 + h)
            if self.free(r):
                break
        else:
            x0, y0 = ax - w / 2, ay - h / 2
            r = (x0, y0, x0 + w, y0 + h)
        if (dx, dy) != (0, 0) and leader:
            cx = min(max(ax, r[0]), r[2])
            cy = min(max(ay, r[1]), r[3])
            self.d.line([(ax, ay), (cx, cy)], fill=(0, 0, 0, 255), width=3)
            self.d.line([(ax, ay), (cx, cy)], fill=rgb(bg), width=1)
            self.d.ellipse((ax - 3, ay - 3, ax + 3, ay + 3), fill=rgb(bg), outline=(0, 0, 0, 255))
        self.d.rounded_rectangle(r, radius=4, fill=rgb(bg, 235), outline=(0, 0, 0, 255), width=1)
        for i, t in enumerate(lines):
            self.d.text((r[0] + 4, r[1] + 2 + i * (size + 3)), t, font=f, fill=fg or ink(bg))
        self.taken.append(r)
        return r

    def done(self, dim=0.82):
        base = Image.eval(self.img.convert("RGB"), lambda v: int(v * dim)).convert("RGBA")
        return Image.alpha_composite(base, self.layer)


def legend_strip(width, title, rows, note, size=17):
    """rows: list of (kind, colour, text). kind: 'fill', 'line', 'dash', 'dot', 'pad', 'hatch', 'part'."""
    cols = max(1, min(3, width // 620))
    per = math.ceil(len(rows) / cols)
    h = 70 + per * (size + 10) + 20 + (size + 6) * len(note.split("\n"))
    im = Image.new("RGBA", (width, h), (24, 26, 30, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 12), title, font=font(size + 5), fill=(255, 255, 255, 255))
    cw = (width - 32) // cols
    for i, (kind, c, text) in enumerate(rows):
        x = 16 + (i // per) * cw
        y = 56 + (i % per) * (size + 10)
        sw = (x, y + 2, x + 34, y + size)
        if kind == "fill":
            d.rectangle(sw, fill=rgb(c, 150), outline=rgb(c), width=2)
        elif kind == "line":
            d.line([(x, y + size // 2), (x + 34, y + size // 2)], fill=rgb(c), width=4)
        elif kind == "dash":
            for k in range(0, 34, 10):
                d.line([(x + k, y + size // 2), (x + k + 6, y + size // 2)], fill=rgb(c), width=4)
        elif kind == "dot":
            for k in range(0, 34, 6):
                d.ellipse((x + k, y + size // 2 - 2, x + k + 3, y + size // 2 + 1), fill=rgb(c))
        elif kind == "pad":
            d.rectangle((x + 8, y + 2, x + 26, y + size), outline=(255, 255, 255, 255), width=2)
        elif kind == "hatch":
            d.rectangle(sw, outline=rgb(c), width=2)
            for k in range(-size, 34, 6):
                d.line([(x + max(k, 0), y + 2 + max(0, -k)), (x + min(k + size, 34), y + 2 + min(size, 34 - k))], fill=rgb(c), width=1)
        elif kind == "part":
            d.rounded_rectangle(sw, radius=3, fill=rgb(c, 235), outline=(0, 0, 0, 255))
        d.text((x + 44, y), text, font=font(size, False), fill=(235, 235, 235, 255))
    y = 56 + per * (size + 10) + 10
    for t in note.split("\n"):
        d.text((16, y), t, font=font(size - 1, False), fill=(200, 200, 200, 255))
        y += size + 6
    return im


def stack(top, bottom):
    out = Image.new("RGBA", (max(top.width, bottom.width), top.height + bottom.height), (24, 26, 30, 255))
    out.paste(top, (0, 0))
    out.paste(bottom, (0, top.height))
    return out.convert("RGB")


def title_strip(width, text, size=20):
    im = Image.new("RGBA", (width, size + 22), (24, 26, 30, 255))
    ImageDraw.Draw(im).text((14, 10), text, font=font(size), fill=(255, 255, 255, 255))
    return im


# ---------------------------------------------------------------------------
# power board, solder side (photo 9)
# ---------------------------------------------------------------------------
def bview(x, y):
    """PCB coordinates (component-side view) to the solder-side view of photo 9, in mm."""
    return PX0 + PD.BOARD_W - x, y - PY0


def power_pads(layer):
    return [p for p in G["pads"] if p["layer"] == layer and p["y"] < DY0 - 10]


def solder_side(window, Z, zoom_title=None):
    x0, y0, x1, y1 = window
    photo = Image.open(os.path.join(PHOTOS, "photo-09-solder-side-straightened.png")).convert("RGB")
    s = CU["px_per_mm"]
    photo = photo.crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s))).resize((int((x1 - x0) * Z), int((y1 - y0) * Z)), Image.LANCZOS)
    cv = Canvas(photo, Z)
    d = cv.d

    def P(x, y):
        return ((x - x0) * Z, (y - y0) * Z)

    big = Z < 40
    lw = 2 if big else 3
    # copper seen in the photo, by net
    for isl in CU["islands"]:
        c = colour(isl["net"])
        for ring in isl["rings"]:
            pts = [P(*p) for p in ring]
            d.polygon(pts, fill=rgb(c, 95))
            if isl["how"] == "probable":
                cv.dashed(pts + [pts[0]], rgb(c), lw)
            else:
                d.line(pts + [pts[0]], fill=rgb(c), width=lw)
    # copper hidden under glue: hatched
    for h in CU["hidden"]:
        c = colour(h["net"])
        pts = [P(*p) for p in h["pts"]]
        cv.dashed(pts + [pts[0]], rgb(c), lw)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        for k in np.arange(min(xs) - (max(ys) - min(ys)), max(xs), 10 if big else 16):
            d.line([(max(k, min(xs)), min(ys) + max(0, min(xs) - k)), (min(k + max(ys) - min(ys), max(xs)), min(ys) + min(max(ys) - min(ys), max(xs) - k))],
                   fill=rgb(c, 160), width=1)
    # joins hidden under a part or a blob: dashed
    for b in CU["bridges"]:
        cv.dashed([P(*p) for p in b["line"]], rgb(colour(b["net"])), lw + 2, 6, 5)
    for (a, b, via, wdt, basis) in PD.POWER_TRACKS:
        pts = [P(*PD.POWER[a[0]]["pads"][a[1]])] + [P(*v) for v in via] + [P(*PD.POWER[b[0]]["pads"][b[1]])]
        cv.dashed(pts, rgb(colour(pad_net(*a))), lw + 2, 6, 5)
    # KiCad pads (solder side)
    for p in power_pads("B.Cu"):
        for poly in p["polys"]:
            pts = [P(*bview(*q)) for q in poly]
            d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=lw)
    # wire links on the component side: dotted
    for ref, dd in PD.POWER.items():
        if dd["kind"] == "link":
            (ax, ay), (bx, by) = (P(*dd["pads"][n]) for n in ("1", "2"))
            L = math.hypot(bx - ax, by - ay)
            for k in np.arange(0, 1, 6 / max(L, 1)):
                d.ellipse((ax + (bx - ax) * k - 2, ay + (by - ay) * k - 2, ax + (bx - ax) * k + 2, ay + (by - ay) * k + 2), fill=(255, 255, 255, 230))

    # pad numbers (zooms only), placed first so no label covers them
    if not big:
        for p in power_pads("B.Cu"):
            bx, by = bview(p["x"], p["y"])
            if x0 < bx < x1 and y0 < by < y1 and p["num"]:
                ax, ay = P(bx, by)
                cv.d.text((ax - 4, ay - 8), p["num"], font=font(14), fill=(0, 0, 0, 255), stroke_width=2, stroke_fill=(255, 255, 255, 255))
                cv.taken.append((ax - 7, ay - 10, ax + 9, ay + 10))
    # part labels: SMD parts on this side, through-hole parts by their pins
    fs = 15 if big else 21
    for ref, dd in PD.POWER.items():
        pts = list(dd["pads"].values())
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        if not (x0 - 1 < cx < x1 + 1 and y0 - 1 < cy < y1 + 1):
            continue
        txt = part_label(ref)
        if dd["side"] == "F":
            txt += " (pins)" if dd["kind"] not in ("link",) else " wire (other side)"
        ax, ay = P(cx, cy)
        cv.label(txt, ax, ay, "#ffffff" if dd["side"] == "B" else "#d9d9d9", fs, bold=dd["side"] == "B")
    # net labels, one per copper area (two for long ones)
    fs = 15 if big else 20
    order = sorted(CU["islands"], key=lambda i: -i["area_mm2"])
    for isl in order:
        if big and isl["area_mm2"] < 1.2:
            continue
        for ring in isl["rings"]:
            poly = Polygon(ring)
            if poly.area < (0.8 if big else 0.3):
                continue
            pts = [polylabel(poly, 0.05)]
            minx, miny, maxx, maxy = poly.bounds
            if math.hypot(maxx - minx, maxy - miny) > 30:
                inner = poly.buffer(-0.2)
                if inner.geom_type == "MultiPolygon":
                    inner = max(inner.geoms, key=lambda g: g.area)
                if not inner.is_empty:
                    far = max((inner.exterior.interpolate(t, normalized=True) for t in np.linspace(0, 1, 80)),
                              key=lambda q: q.distance(pts[0]))
                    pts.append(far)
            for q in pts:
                if not (x0 <= q.x <= x1 and y0 <= q.y <= y1):
                    continue
                name = isl["net"] + ("?" if isl["how"] == "probable" else "")
                cv.label(name, *P(q.x, q.y), colour(isl["net"]), fs)
    img = cv.done()
    nets = sorted({i["net"] for i in CU["islands"]}, key=lambda n: list(NET_MEANING).index(n) if n in NET_MEANING else 99)
    rows = [("fill", colour(n), f"{n}: {NET_MEANING.get(n, '')}") for n in nets]
    rows += [("pad", "#ffffff", "KiCad pad (fan-controller.kicad_pcb)"),
             ("part", "#ffffff", "part on this side: reference and value"),
             ("part", "#d9d9d9", "through-hole part: its pins show on this side"),
             ("dash", "#ffd60a", "join hidden under a part, blob or outline"),
             ("dot", "#ffffff", "wire link on the component side"),
             ("hatch", "#f4f4f4", "copper hidden under glue (inferred)")]
    if zoom_title:
        top = title_strip(img.width, zoom_title)
        return stack(top, img).convert("RGB")
    leg = legend_strip(img.width, "Power board, solder side: photo 9 straightened, with the KiCad PCB on top", rows,
                       "Coloured areas are the copper seen through the solder mask, each named by the net it carries. A name\n"
                       "ending in ? is a probable join. The PCB's copper is made from these same areas (tools/photo_trace.py).\n"
                       "Photo 9 is mirrored compared with the PCB editor's top view: this is the board as you hold it solder side up.", size=16)
    return stack(img, leg)


# ---------------------------------------------------------------------------
# homographies for the photos that are not straightened
# ---------------------------------------------------------------------------
def homography(src, dst):
    """Least-squares homography from src to dst points (normalised DLT)."""
    def norm(pts):
        pts = np.asarray(pts, float)
        c = pts.mean(0)
        sc = math.sqrt(2) / np.mean(np.linalg.norm(pts - c, axis=1))
        return np.array([[sc, 0, -sc * c[0]], [0, sc, -sc * c[1]], [0, 0, 1]])
    Ts, Td = norm(src), norm(dst)
    A = []
    for (x, y), (u, v) in zip(src, dst):
        x, y, _ = Ts @ [x, y, 1]
        u, v, _ = Td @ [u, v, 1]
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, V = np.linalg.svd(np.array(A, float))
    h = np.linalg.inv(Td) @ V[-1].reshape(3, 3) @ Ts
    return h / h[2, 2]


def apply(h, p):
    v = h @ np.array([p[0], p[1], 1.0])
    return (v[0] / v[2], v[1] / v[2])


def fit(src, dst, what):
    h = homography(src, dst)
    err = [math.dist(apply(h, s), t) for s, t in zip(src, dst)]
    print(f"{what}: {len(src)} points, mean error {np.mean(err):.1f} px, worst {max(err):.1f} px")
    return h, float(np.mean(err)), float(max(err))


# ---------------------------------------------------------------------------
# power board, component side (photo 10)
# ---------------------------------------------------------------------------
# board-level features on photo 10 (straightened, 12 px/mm), as mm on that image, matched to
# pads in the component-side view (x = X - 100, y = Y - 100). Tall parts lean in the photo, so
# only things at board level are used: wire-link ends, the P1/P2 pads and the corner screws.
TOP_MATCH = [
    (("JP1", "2"), (24.4, 18.3)), (("JP1", "1"), (34.1, 18.3)),
    (("JP3", "2"), (31.6, 36.1)), (("JP3", "1"), (40.0, 36.1)),
    (("JP2", "1"), (45.3, 33.75)), (("JP2", "2"), (45.9, 41.25)),
    (("P2", "3"), (8.6, 47.6)), (("P2", "2"), (10.9, 47.6)), (("P2", "1"), (13.1, 47.6)),
    (("P1", "3"), (73.1, 48.4)), (("P1", "2"), (75.6, 48.4)), (("P1", "1"), (78.1, 48.4)),
    (("H2", ""), (4.4, 3.75)), (("H1", ""), (84.7, 3.1)),
]


def component_side():
    photo = Image.open(os.path.join(PHOTOS, "photo-10-component-side-straightened.png")).convert("RGB")
    Z = 20
    photo = photo.resize((int(PD.BOARD_W * Z), int(PD.BOARD_H * Z)), Image.LANCZOS)
    pads = {(p["ref"], p["num"]): (p["x"] - PX0, p["y"] - PY0) for p in G["pads"] if p["y"] < DY0 - 10}
    pads.update({(f["ref"], ""): (f["x"] - PX0, f["y"] - PY0) for f in G["fps"] if f["ref"].startswith("H")})
    src = [pads[k] for k, _ in TOP_MATCH]
    dst = [(u * Z, v * Z) for _, (u, v) in TOP_MATCH]
    h, mean, worst = fit(src, dst, "photo 10")
    cv = Canvas(photo, Z)

    def P(x, y):
        return apply(h, (x - PX0, y - PY0))

    for p in power_pads("F.Cu"):
        pts = [P(*q) for q in p["polys"][0]]
        cv.d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=2)
    # the wire links are the only conductors on this side: name them
    for ref, dd in PD.POWER.items():
        if dd["kind"] == "link":
            a = P(*[(PX0 + PD.BOARD_W - x, PY0 + y) for x, y in [dd["pads"]["1"]]][0])
            b = P(*[(PX0 + PD.BOARD_W - x, PY0 + y) for x, y in [dd["pads"]["2"]]][0])
            net = pad_net(ref, "1")
            cv.d.line([a, b], fill=rgb(colour(net)), width=5)
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            cv.label(f"{ref} wire link: {net}", mx, my, colour(net), 17, tries=[(0, -26), (0, 26), (-90, 0), (90, 0), (0, -50), (0, 50)])
    for f in G["fps"]:
        if f["y"] > DY0 - 10 or f["ref"].startswith("H"):
            continue
        ref = f["ref"]
        if PD.POWER.get(ref, {}).get("side") == "B" or PD.POWER.get(ref, {}).get("kind") == "link":
            continue
        ps = [p for p in G["pads"] if p["ref"] == ref and p["layer"] == "F.Cu"]
        cx = sum(p["x"] for p in ps) / len(ps)
        cy = sum(p["y"] for p in ps) / len(ps)
        txt = part_label(ref)
        if ref in ("P3", "P4", "P5"):
            txt += "\n" + ", ".join(f"pin {p['num']} {pad_net(ref, p['num'])}" for p in sorted(ps, key=lambda p: p["num"]))
        cv.label(txt, *P(cx, cy), "#ffffff", 17)
    img = cv.done(0.9)
    rows = [("pad", "#ffffff", "KiCad pad, mapped onto the photo"),
            ("part", "#ffffff", "part: reference and value"),
            ("line", colour("VDD"), "wire link JP1: VDD"),
            ("line", colour("V_RAW"), "wire links JP2, JP3: V_RAW")]
    leg = legend_strip(img.width, "Power board, component side: photo 10 straightened, with the KiCad PCB on top", rows,
                       "This side carries the parts; all the copper tracks are on the solder side (see power-solder-side.png).\n"
                       "The three wire links are the only conductors here. The PCB is mapped onto the photo with board-level\n"
                       f"points (wire-link ends, P1/P2 pads, corner screws): {mean:.1f} px mean, {worst:.1f} px worst at 20 px per mm.\n"
                       "Tall parts lean in the photo, so their pads sit under the parts, not under their tops.", size=16)
    return stack(img, leg)


# ---------------------------------------------------------------------------
# display board (photos 27 and 28)
# ---------------------------------------------------------------------------
# pad centres picked on the cropped photos (pixels), matched to pads in display-board
# coordinates (x = X - 100, y = Y - 170)
DISP_MATCH = {
    "27": [(("J101", str(i + 1)), p) for i, p in enumerate([(220.2, 400.4), (247.3, 401.5), (275.1, 402.0), (302.2, 403.1), (329.0, 403.2), (355.9, 405.5)])]
          + [(("DS101", str(15 - i)), p) for i, p in enumerate([(380.4, 228.4), (381.1, 204.3), (380.5, 178.5), (380.6, 152.0), (379.5, 123.7), (381.9, 98.6), (381.1, 74.6), (381.9, 48.9), (381.9, 23.8)])]
          + [(("H11", ""), (123.5, 674.9)), (("H12", ""), (346.8, 676.6))],
    "28": [(("J101", str(i + 1)), p) for i, p in enumerate([(270.2, 755.5), (301.7, 756.6), (328.8, 757.5), (356.0, 759.1), (385.1, 760.3), (411.9, 761.0)])]
          + [(("DS101", str(i + 1)), p) for i, p in enumerate([(425.4, 160.0), (427.6, 188.9), (428.4, 216.4), (427.7, 244.0), (428.2, 271.9), (428.4, 300.5), (430.5, 328.2), (431.3, 356.1), (430.4, 384.5), (432.2, 411.7), (431.4, 438.3), (433.1, 469.0), (431.3, 496.0), (432.0, 524.1), (435.5, 556.3)])],
}
# U101 leads at the ends of the rows that show, picked by hand on the photos (pad centre taken
# half a lead-foot outside the bright lead shoulder), and Q101's, R103's and R104's pads on photo 27. They pin
# the mapping down around the chip, where J101 and the LCD pins alone leave it loose.
DISP_EXTRA = {
    "27": [(("U101", "22"), (254, 140)), (("U101", "15"), (211, 95)), (("U101", "42"), (289, 15)),
           (("U101", "34"), (337, 61)), (("U101", "33"), (339, 77)), (("U101", "23"), (278, 140)),
           (("Q101", "3"), (320, 562)), (("Q101", "2"), (349.5, 549.5)), (("Q101", "1"), (350, 572.5)),
           (("R103", "1"), (188, 262)), (("R103", "2"), (218, 262)), (("R104", "1"), (245, 263)), (("R104", "2"), (276, 263))],
    "28": [(("U101", "22"), (295, 468)), (("U101", "12"), (230, 407)), (("U101", "44"), (316, 315)),
           (("U101", "34"), (381, 373)), (("U101", "33"), (381, 401)), (("U101", "23"), (317, 467))],
}
for _w, _pts in DISP_EXTRA.items():
    DISP_MATCH[_w] += _pts


MATCH_NOTE = {"27": "J101, LCD pins, screws, U101 leads, Q101, R103, R104", "28": "J101, LCD pins, U101 leads"}
J101_PIN = {"1": "V", "2": "S", "3": "O", "4": "I", "5": "K", "6": "G"}


def display(which):
    photo = Image.open(os.path.join(PHOTOS, f"photo-{which}-display-board.png")).convert("RGB")
    k = 2
    photo = photo.resize((photo.width * k, photo.height * k), Image.LANCZOS)
    pads = {(p["ref"], p["num"]): (p["x"] - DX0, p["y"] - DY0) for p in G["pads"] if p["y"] > DY0 - 10}
    pads.update({(f["ref"], ""): (f["x"] - DX0, f["y"] - DY0) for f in G["fps"] if f["ref"].startswith("H")})
    src = [pads[key] for key, _ in DISP_MATCH[which]]
    dst = [(u * k, v * k) for _, (u, v) in DISP_MATCH[which]]
    h, mean, worst = fit(src, dst, f"photo {which}")
    # The photos are close-ups with lens distortion and a slight bend in the board, so a plain
    # homography leaves pads off by up to a pin spacing near the chip. A thin-plate-spline
    # correction through the matched points takes up what the homography leaves.
    from scipy.interpolate import RBFInterpolator
    resid = np.array(dst) - np.array([apply(h, p) for p in src])
    warp = RBFInterpolator(np.array(src), resid, kernel="thin_plate_spline", smoothing=1.0)

    def M(p):
        u, v = apply(h, p)
        du, dv = warp(np.array([p]))[0]
        return (u + du, v + dv)

    cv = Canvas(photo, k)

    def P(x, y):
        return M((x - DX0, y - DY0))

    W, H = photo.size

    def inside(q, m=10):
        return -m < q[0] < W + m and -m < q[1] < H + m

    # board edge and the edge of the measured part
    corners = [(0, 0), (PD.DISP_W, 0), (PD.DISP_W, PD.DISP_H), (0, PD.DISP_H), (0, 0)]
    edge = [M((x0 + (x1 - x0) * t / 40, y0 + (y1 - y0) * t / 40))
            for (x0, y0), (x1, y1) in zip(corners, corners[1:]) for t in range(41)]
    cv.dashed(edge, (255, 255, 255, 200), 2)
    # top-side tracks seen in the photos, drawn under the pads
    KN2SHORT = {p_["net"]: pad_net(p_["ref"], p_["num"]) for p_ in G["pads"] if p_.get("net")}
    segs = {}
    for t in G["tracks"]:
        if t["a"][1] < DY0 - 10 or t["layer"] != "F.Cu":
            continue
        net = KN2SHORT.get(t["net"], t["net"].split("/")[-1])
        q1, q2 = P(*t["a"]), P(*t["b"])
        if not (inside(q1) or inside(q2)):
            continue
        cv.d.line([q1, q2], fill=rgb(colour(net)), width=int(round(t["w"] * 9)) + 2)
        segs.setdefault(net, []).append((q1, q2))
    for net, lst in segs.items():
        q1, q2 = max(lst, key=lambda s_: (s_[0][0] - s_[1][0]) ** 2 + (s_[0][1] - s_[1][1]) ** 2)
        cv.label(net, (q1[0] + q2[0]) / 2, (q1[1] + q2[1]) / 2, colour(net), 13)
    # vias seen on the top side
    for _name, vx, vy, vnet, _basis in PD.DISPLAY_VIAS:
        q = M((vx, PD.DISP_H - vy))
        if not inside(q):
            continue
        r = 0.4 * 2 * k * 5.5
        cv.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], outline=rgb(colour(vnet or "?")), width=3)
    shown = {}
    for p in G["pads"]:
        if p["y"] < DY0 - 10 or p["layer"] != "F.Cu":
            continue
        basis = PD.DISPLAY.get(p["ref"], {}).get("basis", "")
        if "placeholder" in basis or basis.startswith("photo 31"):
            continue   # not in the photographed part of the board, or hidden here (C1, C3 and Y101 show only in photo 31)
        pts = [P(*q) for q in p["polys"][0]]
        if not all(inside(q) for q in pts):
            continue
        net = pad_net(p["ref"], p["num"])
        cv.d.line(pts + [pts[0]], fill=rgb(colour(net)), width=3)
        shown.setdefault(p["ref"], []).append((p, P(p["x"], p["y"])))
    # name the track that leaves each pad on this side by the pad's net
    for ref, lst in shown.items():
        for p, (ax, ay) in lst:
            net = pad_net(ref, p["num"])
            if ref == "J101":
                txt = f"{J101_PIN[p['num']]}: {net}"
            elif ref == "DS101":
                txt = f"LCD pin {p['num']}"
            elif ref == "U101" or ref.startswith("H"):
                continue   # U101's pins are too close to label; mounting holes have no net
            else:
                txt = net
            tries = None
            if ref == "J101":   # alternate above and below so each label sits on its own hole
                up = int(p["num"]) % 2
                tries = [(0, -34 if up else 34), (0, -60 if up else 60)]
            cv.label(txt, ax, ay, colour(net), 15, tries=tries)
    for ref, lst in shown.items():
        xs = [q[1][0] for q in lst]
        ys = [q[1][1] for q in lst]
        txt = part_label(ref)
        cv.label(txt, sum(xs) / len(xs), sum(ys) / len(ys), "#ffffff", 17)
    img = cv.done(0.9)
    rows = [("pad", "#ffffff", "KiCad pad, coloured by net, mapped onto the photo"),
            ("line", "#ffffff", "top-side track or via seen in the photos, named by net"),
            ("part", "#ffffff", "part: reference and value"),
            ("dash", "#ffffff", "edge of the display board in the PCB")]
    leg = legend_strip(img.width, f"Display board: photo {which} with the KiCad PCB on top", rows,
                       "Labels on pads name the net of the track that leaves the pad. Tracks and vias follow\n"
                       "the copper seen on photos 27, 28, 31 and 32. The underside can't be photographed (the\n"
                       "boards are soldered together), so where the vias go is inferred.\n"
                       f"Mapped with {len(src)} points ({MATCH_NOTE[which]}):\n"
                       f"a plain homography misses them by {mean:.1f} px on average ({worst:.1f} px worst); a spline\n"
                       f"correction then passes through them, so pads between points can still be a little off.\n"
                       "LCD pin 1 is the end furthest from R4; the glass's own pin numbering is not known.", size=15)
    return stack(img, leg)


def main():
    os.makedirs(OUT, exist_ok=True)
    W, H = PD.BOARD_W, PD.BOARD_H
    solder_side((0, 0, W, H), 24).save(os.path.join(OUT, "power-solder-side.png"), optimize=True)
    parts = [("top left", (0, 0, 46, 28)), ("top right", (42, 0, W, 28)), ("bottom left", (0, 24, 46, H)), ("bottom right", (42, 24, W, H))]
    for i, (name, win) in enumerate(parts):
        t = f"Power board, solder side, zoom {i + 1} of 4: {name} (x {win[0]:g}-{win[2]:g} mm, y {win[1]:g}-{win[3]:g} mm). Key: power-solder-side.png"
        solder_side(win, 44, t).save(os.path.join(OUT, f"power-solder-side-zoom-{i + 1}.png"), optimize=True)
    component_side().save(os.path.join(OUT, "power-component-side.png"), optimize=True)
    for w in ("27", "28"):
        display(w).save(os.path.join(OUT, f"display-photo-{w}.png"), optimize=True)
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
