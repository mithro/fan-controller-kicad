#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Build fan-controller.kicad_pcb: the power board and the display board as photographed.

Inputs:
  tools/pcb_data.py          measured pad positions, copper areas and tracks
  docs/fan-controller.net    netlist exported from the schematic (nets per pad)
  <footprint-dir>            KiCad library footprints (.kicad_mod) used as-is

Outputs:
  fan-controller.kicad_pcb   both boards on one sheet: power board top, display board below
  fan-controller.pretty/     footprints drawn here from the measured pads
  fp-lib-table               points KiCad at fan-controller.pretty

Solder-side copper comes from tools/photo_copper.json, traced from photo 9 by
photo_trace.py. Joins the photo cannot show are short tracks in pcb_data.py.
The display board's underside was not photographed, so its connections are
left as ratsnest lines and DRC lists them as unrouted on purpose.

Usage: python3 -I tools/gen_pcb.py <footprint-dir> <repo-dir>
"""
import json
import math
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import parse, dump, find, unq  # noqa: E402
import netlist_data as D  # noqa: E402
import pcb_data as PD  # noqa: E402

FPDIR, OUT = sys.argv[1], sys.argv[2]
PROJECT = "fan-controller"
PX0, PY0 = 100.0, 100.0          # power board top-left (component-side view)
DX0, DY0 = 100.0, 170.0          # display board top-left
_n = [0]


def nuid():
    _n[0] += 1
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"fan-controller/pcb-{_n[0]}"))


def suid(tag):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "fan-controller/" + tag))


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def f(v):
    v = round(v, 4)
    return ("%.4f" % v).rstrip("0").rstrip(".") if v != 0 else "0"


def pw(xb, yb):
    """Solder-side photo coordinates -> board coordinates (component-side view)."""
    return (PX0 + PD.BOARD_W - xb, PY0 + yb)


def dw(x, y):
    """Display-board coordinates (Y away from the LCD pins) -> board coordinates, +Y drawn upwards."""
    return (DX0 + x, DY0 + PD.DISP_H - y)


# ---------------------------------------------------------------------------
# nets from the schematic's exported netlist
# ---------------------------------------------------------------------------
NL = parse(open(os.path.join(OUT, "docs", "fan-controller.net")).read())[0]
PADNET = {}
for n in find(find(NL, "nets")[0], "net"):
    name = unq(find(n, "name")[0][1])
    for nd in find(n, "node"):
        PADNET[(unq(find(nd, "ref")[0][1]), unq(find(nd, "pin")[0][1]))] = name
VALUES, FPS, SHEETS = {}, {}, {}
for c in find(find(NL, "components")[0], "comp"):
    ref = unq(find(c, "ref")[0][1])
    VALUES[ref] = unq(find(c, "value")[0][1])
    fp = find(c, "footprint")
    FPS[ref] = unq(fp[0][1]) if fp else ""
NETS = sorted(set(PADNET.values()))
NETNUM = {n: i + 1 for i, n in enumerate(NETS)}
PARTS = {p["ref"]: p for p in D.P}
SHEET_OF = {p["ref"]: ("power" if p["board"].startswith("Power") else "display") for p in D.P}


def net_of(ref, num):
    return PADNET.get((ref, num))


SHORT2NET = {}   # netlist_data net name -> the name KiCad gave it
for _p in D.P:
    for _num, _net in _p["pins"].items():
        if _net and (_p["ref"], _num) in PADNET:
            SHORT2NET.setdefault(_net, PADNET[(_p["ref"], _num)])


# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------
def rot_pt(x, y, deg):
    """KiCad footprint rotation (screen coordinates, positive = counter-clockwise)."""
    a = math.radians(deg)
    return (x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a))


def flip_layer(l):
    return l.replace("F.", "@@").replace("B.", "F.").replace("@@", "B.")


def transform_tree(node, mirror):
    """Mirror local x of every coordinate in a footprint tree (for parts on the solder side)."""
    if not isinstance(node, list):
        return node
    out = []
    for e in node:
        if isinstance(e, list) and e and e[0] in ("start", "end", "center", "mid", "xy") and len(e) >= 3 and mirror:
            out.append([e[0], f(-float(e[1])), e[2]] + e[3:])
        elif isinstance(e, list) and e and e[0] == "layer" and mirror:
            out.append([e[0], q(flip_layer(unq(e[1])))])
        elif isinstance(e, list) and e and e[0] == "layers" and mirror:
            out.append(["layers"] + [q(flip_layer(unq(x))) for x in e[1:]])
        else:
            out.append(transform_tree(e, mirror))
    return out


# ---------------------------------------------------------------------------
# footprints
# ---------------------------------------------------------------------------
BODY = []        # board-level items
FOOTPRINTS = []
CUSTOM_LIB = {}  # name -> footprint text (component side, unrotated)
PADPOS = {}      # (ref, num) -> world (x, y)
REPORT = []      # placement notes


def fp_header(ref, fpid, layer, x, y, rot, attr, value=None, ref_at=(0, 0), val_at=(0, 1.5)):
    side = "B" if layer == "B.Cu" else "F"
    sheet = SHEET_OF.get(ref)
    path = f'(path {q("/" + suid("sheet-" + sheet) + "/" + suid("sym-" + ref))}) (sheetname {q("/" + ("Power board" if sheet == "power" else "Display board") + "/")}) (sheetfile {q(sheet + ".kicad_sch")})' if sheet else ""
    mir = " (justify mirror)" if side == "B" else ""
    val = value if value is not None else VALUES.get(ref, "")
    return (f'(footprint {q(fpid)} (layer {q(layer)}) (uuid {q(suid("fp-" + ref))}) (at {f(x)} {f(y)} {f(rot)}) '
            f'(property "Reference" {q(ref)} (at {f(ref_at[0])} {f(ref_at[1])} {f(rot)}) (layer "{side}.SilkS") (uuid {q(nuid())}) (effects (font (size 0.9 0.9) (thickness 0.15)){mir})) '
            f'(property "Value" {q(val)} (at {f(val_at[0])} {f(val_at[1])} {f(rot)}) (layer "{side}.Fab") (uuid {q(nuid())}) (effects (font (size 0.8 0.8) (thickness 0.12)){mir})) '
            f'(property "Footprint" {q(fpid)} (at 0 0 0) (layer "{side}.Fab") (hide yes) (uuid {q(nuid())}) (effects (font (size 1 1)))) '
            f'{path} (attr {attr}) ')


def mirror_text(x):
    """Add justify mirror to an fp_text's effects, and mirror its position."""
    if isinstance(x, list) and x and x[0] == "at":
        return ["at", f(-float(x[1]))] + x[2:]
    if isinstance(x, list) and x and x[0] == "effects":
        js = find(x, "justify")
        if js:
            return [y if y is not js[0] else js[0] + ["mirror"] for y in x]
        return x + [["justify", "mirror"]]
    return x


def place_lib(ref, libname, side, x, y, rot, board):
    tree = parse(open(os.path.join(FPDIR, libname + ".kicad_mod")).read())[0]
    mirror = side == "B"
    tree = transform_tree(tree, mirror)
    items = []
    attr = "smd"
    at_of = {}
    for e in find(tree, "property"):
        a = find(e, "at")
        if a:
            at_of[unq(e[1])] = (float(a[0][1]) * (-1 if mirror else 1), float(a[0][2]))
    for e in tree[2:]:
        if not isinstance(e, list):
            continue
        k = e[0]
        if k in ("version", "generator", "generator_version", "layer", "property", "model", "embedded_fonts", "descr", "tags"):
            continue
        if k == "attr":
            attr = " ".join(e[1:])
            continue
        if k == "pad":
            num = unq(e[1])
            e = [x for x in e if not (isinstance(x, list) and x and x[0] in ("net", "uuid"))]
            at = find(e, "at")[0]
            px, py = float(at[1]), float(at[2])
            pa = float(at[3]) if len(at) > 3 else 0.0
            if mirror:
                px, pa = -px, -pa
            e = [["at", f(px), f(py), f(pa + rot)] if (isinstance(x, list) and x and x[0] == "at") else x for x in e]
            net = net_of(ref, num)
            if net:
                e.append(["net", str(NETNUM[net]), q(net)])
            e.append(["uuid", q(nuid())])
            wx, wy = rot_pt(px, py, rot)
            PADPOS[(ref, num)] = (x + wx, y + wy)
        else:
            if k == "fp_text" and mirror:
                e = [mirror_text(x) for x in e]
            e = e + [["uuid", q(nuid())]] if k.startswith("fp_") and not find(e, "uuid") else e
        items.append(dump(e))
    layer = "B.Cu" if mirror else "F.Cu"
    fpid = PD.footprint_id(ref)
    FOOTPRINTS.append(fp_header(ref, fpid, layer, x, y, rot, attr, ref_at=at_of.get("Reference", (0, 0)),
                                val_at=at_of.get("Value", (0, 1.5))) + " ".join(items) + " (embedded_fonts no))")


def fit_lib(ref, libname, side, targets):
    """Fit a library footprint to measured pad positions (world coordinates)."""
    tree = parse(open(os.path.join(FPDIR, libname + ".kicad_mod")).read())[0]
    local = {}
    for e in find(tree, "pad"):
        at = find(e, "at")[0]
        px, py = float(at[1]), float(at[2])
        local[unq(e[1])] = (-px if side == "B" else px, py)
    best = None
    for tenth in range(0, 3600, 5):
        r = tenth / 10
        pts = [(targets[n][0] - rot_pt(*local[n], r)[0], targets[n][1] - rot_pt(*local[n], r)[1]) for n in targets]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        err = max(math.hypot(p[0] - cx, p[1] - cy) for p in pts)
        if best is None or err < best[0] - 1e-9:
            best = (err, r, cx, cy)
    err, r, cx, cy = best
    for snap in (0, 90, 180, 270, 360):            # prefer a square angle when it fits almost as well
        if abs(r - snap) <= 6:
            pts = [(targets[n][0] - rot_pt(*local[n], snap)[0], targets[n][1] - rot_pt(*local[n], snap)[1]) for n in targets]
            sx = sum(p[0] for p in pts) / len(pts)
            sy = sum(p[1] for p in pts) / len(pts)
            serr = max(math.hypot(p[0] - sx, p[1] - sy) for p in pts)
            if serr <= err + 0.35:
                err, r, cx, cy = serr, snap % 360, sx, sy
    REPORT.append((ref, libname, round(err, 2), r))
    place_lib(ref, libname, side, cx, cy, r, "power")


def pad_sexp(num, typ, shape, x, y, size, drill, layers, ref, angle=0):
    net = net_of(ref, num)
    n = f' (net {NETNUM[net]} {q(net)})' if net else ""
    dr = f" (drill {f(drill)})" if drill else ""
    return (f'(pad {q(num)} {typ} {shape} (at {f(x)} {f(y)} {f(angle)}) (size {f(size[0])} {f(size[1])}){dr} '
            f'(layers {" ".join(q(l) for l in layers)}){n} (uuid {q(nuid())}))')


THT = ["*.Cu", "*.Mask"]
KIND = {  # kind: (shape, size, drill)
    "terminal": ("circle", (2.4, 2.4), 1.3), "transformer": ("circle", (3.0, 3.0), 1.2),
    "radial": ("circle", (1.8, 1.8), 0.9), "to92": ("circle", (1.5, 1.5), 0.8),
    "link": ("circle", (1.8, 1.8), 0.9), "buzzer": ("circle", (2.0, 2.0), 1.0),
    "joint": ("oval", (1.6, 2.4), 0.9), "tab": ("circle", (1.8, 1.8), 1.0),
    "axial": ("circle", (1.8, 1.8), 0.9), "cell": ("circle", (2.2, 2.2), 1.1),
    "smd4": ("rect", (1.1, 1.6), None),
}


def custom(ref, d):
    kind = d["kind"]
    shape, size, drill = KIND[kind]
    w = {n: pw(*p) for n, p in d["pads"].items()}
    cx = round(sum(p[0] for p in w.values()) / len(w), 3)
    cy = round(sum(p[1] for p in w.values()) / len(w), 3)
    side = d["side"]
    layer = "B.Cu" if side == "B" else "F.Cu"
    fab = "B.Fab" if side == "B" else "F.Fab"
    pads, gfx = [], []
    for n, (x, y) in sorted(w.items(), key=lambda t: t[0]):
        lx, ly = x - cx, y - cy
        PADPOS[(ref, n)] = (x, y)
        if drill:
            sh = "rect" if (n == "1" and kind in ("terminal", "joint", "cell", "radial")) else shape
            pads.append(pad_sexp(n, "thru_hole", sh, lx, ly, size, drill, THT, ref))
        else:
            pads.append(pad_sexp(n, "smd", shape, lx, ly, size, None, ["B.Cu", "B.Mask", "B.Paste"] if side == "B" else ["F.Cu", "F.Mask", "F.Paste"], ref))
    xs = [x - cx for x, _ in w.values()]
    ys = [y - cy for _, y in w.values()]

    def rect(x1, y1, x2, y2, layer_=fab, wdt=0.1):
        gfx.append(f'(fp_rect (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width {wdt}) (type solid)) (fill no) (layer {q(layer_)}) (uuid {q(nuid())}))')

    def circ(x, y, r, layer_=fab, wdt=0.1):
        gfx.append(f'(fp_circle (center {f(x)} {f(y)}) (end {f(x + r)} {f(y)}) (stroke (width {wdt}) (type solid)) (fill no) (layer {q(layer_)}) (uuid {q(nuid())}))')

    if kind == "terminal":
        rect(min(xs) - 2.6, -3.7, max(xs) + 2.6, 4.0)
    elif kind == "transformer":
        x1, y1, x2, y2 = d["body"]
        a, b = pw(x1, y1), pw(x2, y2)
        rect(min(a[0], b[0]) - cx, a[1] - cy, max(a[0], b[0]) - cx, b[1] - cy)
    elif kind in ("radial", "buzzer"):
        circ(sum(xs) / 2, sum(ys) / 2, d["dia"] / 2)
    elif kind == "tab":
        x1, y1, x2, y2 = d["land"]
        a, b = pw(x1, y1), pw(x2, y2)
        lx1, lx2 = min(a[0], b[0]) - cx, max(a[0], b[0]) - cx
        ly1, ly2 = a[1] - cy, b[1] - cy
        pads.append(pad_sexp("2", "smd", "rect", (lx1 + lx2) / 2, (ly1 + ly2) / 2, (lx2 - lx1, ly2 - ly1), None, ["B.Cu", "B.Mask"], ref))
        rect(lx1, ly1, lx2, ly2)
    elif kind in ("link", "axial", "cell", "to92", "joint", "smd4"):
        rect(min(xs) - 1.2, min(ys) - 1.2, max(xs) + 1.2, max(ys) + 1.2)
    attr = "smd" if not drill else "through_hole"
    fpid = PD.footprint_id(ref)
    name = fpid.split(":")[1]
    body = " ".join(gfx + pads)
    FOOTPRINTS.append(fp_header(ref, fpid, layer, cx, cy, 0, attr, ref_at=(0, round(min(ys) - 2.2, 2)),
                                val_at=(0, round(max(ys) + 2.2, 2))) + body + " (embedded_fonts no))")
    # library copy, drawn from the component side
    lib_body = body if side == "F" else dump(transform_tree(parse("(x " + body + ")")[0], True))[3:-1]
    lib_body = " ".join(x for x in [lib_body])
    CUSTOM_LIB[name] = (f'(footprint {q(name)} (version 20241229) (generator "fan-controller-gen") (generator_version "9.0") (layer "F.Cu") '
                        f'(descr {q("Drawn from the photographed LF5390B board: pad positions measured on photo 9")}) '
                        f'(property "Reference" "REF**" (at 0 0 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15)))) '
                        f'(property "Value" {q(name)} (at 0 1.5 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15)))) '
                        f'(attr {attr}) {lib_body} (embedded_fonts no))')


def mounting_hole(i, x, y, note):
    FOOTPRINTS.append(
        f'(footprint "fan-controller:MountingHole_3.2mm" (layer "F.Cu") (uuid {q(nuid())}) (at {f(x)} {f(y)}) '
        f'(property "Reference" "H{i}" (at 0 -2.6 0) (layer "F.Fab") (uuid {q(nuid())}) (effects (font (size 0.8 0.8) (thickness 0.12)))) '
        f'(property "Value" {q("MountingHole " + note)} (at 0 2.6 0) (layer "F.Fab") (hide yes) (uuid {q(nuid())}) (effects (font (size 0.8 0.8) (thickness 0.12)))) '
        f'(attr board_only exclude_from_pos_files exclude_from_bom) '
        f'(fp_circle (center 0 0) (end 1.6 0) (stroke (width 0.1) (type solid)) (fill no) (layer "Cmts.User") (uuid {q(nuid())})) '
        f'(pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask") (uuid {q(nuid())})) (embedded_fonts no))')
    CUSTOM_LIB["MountingHole_3.2mm"] = ('(footprint "MountingHole_3.2mm" (version 20241229) (generator "fan-controller-gen") (generator_version "9.0") (layer "F.Cu") '
                                        '(property "Reference" "REF**" (at 0 -2.6 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12)))) '
                                        '(property "Value" "MountingHole_3.2mm" (at 0 2.6 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12)))) '
                                        '(attr board_only exclude_from_pos_files exclude_from_bom) '
                                        '(fp_circle (center 0 0) (end 1.6 0) (stroke (width 0.1) (type solid)) (fill no) (layer "Cmts.User")) '
                                        '(pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask")) (embedded_fonts no))')


# --- power board ------------------------------------------------------------
for ref, d in PD.POWER.items():
    if d["kind"] == "lib":
        targets = {n: pw(*p) for n, p in d["pads"].items()}
        fit_lib(ref, d["lib"], d["side"], targets)
    else:
        custom(ref, d)
for i, (x, y, note) in enumerate(PD.POWER_HOLES):
    mounting_hole(i + 1, *pw(x, y), note)

# --- display board ------------------------------------------------------------
for ref, d in PD.DISPLAY.items():
    x, y = dw(d["x"], d["y"])
    place_lib(ref, d["lib"], d.get("side", "F"), x, y, d["rot"], "display")
for i, (x, y, note) in enumerate(PD.DISPLAY_HOLES):
    mounting_hole(11 + i, *dw(x, y), note)

placed = {r for r, _ in PADPOS}
missing = set(PARTS) - placed
if missing:
    raise SystemExit(f"parts with no footprint on the PCB: {sorted(missing)}")

# ---------------------------------------------------------------------------
# board outline, slot, copper, text
# ---------------------------------------------------------------------------


def gr(kind, layer, *pts, width=0.1, extra=""):
    if kind == "rect":
        (x1, y1), (x2, y2) = pts
        BODY.append(f'(gr_rect (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width {width}) (type {"dash" if "dash" in extra else "solid"})) (fill no) (layer {q(layer)}) (uuid {q(nuid())}))')
    elif kind == "poly":
        BODY.append(f'(gr_poly (pts {" ".join(f"(xy {f(x)} {f(y)})" for x, y in pts)}) (stroke (width {width}) (type solid)) (fill no) (layer {q(layer)}) (uuid {q(nuid())}))')


def text(s, x, y, layer, size=1.2, mirror=False, just=""):
    j = " (justify" + (" mirror" if mirror else "") + (f" {just}" if just else "") + ")" if (mirror or just) else ""
    BODY.append(f'(gr_text {q(s)} (at {f(x)} {f(y)} 0) (layer {q(layer)}) (uuid {q(nuid())}) (effects (font (size {size} {size}) (thickness {f(size * 0.15)})){j}))')


gr("rect", "Edge.Cuts", (PX0, PY0), (PX0 + PD.BOARD_W, PY0 + PD.BOARD_H), width=0.15)
gr("poly", "Edge.Cuts", *[pw(x, y) for x, y in PD.RELAY_SLOT], width=0.15)
gr("rect", "Edge.Cuts", (DX0, DY0), (DX0 + PD.DISP_W, DY0 + PD.DISP_H), width=0.15)
sx1, sy1, sx2, sy2 = PD.DISPLAY_SEEN
gr("rect", "Cmts.User", dw(sx2, sy1 + 0.5), dw(PD.DISP_W - 0.5, sy2 - 0.5), width=0.2, extra="dash")
text("Not photographed: outline length and these\npositions are placeholders", *dw(sx2 + 2, sy2 - 5), "Cmts.User", 1.0, just="left")
text("DISPLAY BOARD (component side). Only the end shown in photos 27-32 is measured.\nTop copper drawn where photos 27, 28, 31 and 32 show it. The underside can't be photographed\n(soldered to the power board); ratsnest lines are the inferred connections.",
     DX0, DY0 + PD.DISP_H + 3, "Cmts.User", 1.2, just="left")
text("POWER BOARD LF5390B (component-side view). Solder-side copper traced from photo 9 (tools/photo_trace.py);\nratsnest lines are joins the photo does not show. Size about +-5 %.",
     PX0, PY0 + PD.BOARD_H + 3, "Cmts.User", 1.2, just="left")
for s, x, y in PD.POWER_TEXT:
    text(s, *pw(x, y), "F.SilkS", 1.0)

TRACKS = []
for (a, b, via, wdt, _basis) in PD.POWER_TRACKS:
    na, nb = net_of(*a), net_of(*b)
    if na != nb or na is None:
        raise SystemExit(f"track {a}-{b} joins {na} and {nb}")
    pts = [PADPOS[a]] + [pw(*p) for p in via] + [PADPOS[b]]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        TRACKS.append(f'(segment (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (width {f(wdt)}) (layer "B.Cu") (net {NETNUM[na]}) (uuid {q(nuid())}))')
VIAS = []
for _name, _x, _y, _net, _basis in PD.DISPLAY_VIAS:
    _vn = SHORT2NET.get(_net, _net) if _net else None
    if _vn is not None and _vn not in NETNUM:
        raise SystemExit(f"via {_name} net {_net} not in the netlist")
    PADPOS[("VIA", _name)] = dw(_x, _y)
    PADNET[("VIA", _name)] = _vn
    _vx, _vy = dw(_x, _y)
    VIAS.append(f'(via (at {f(_vx)} {f(_vy)}) (size 0.8) (drill 0.4) (layers "F.Cu" "B.Cu") (net {NETNUM[_vn] if _vn else 0}) (uuid {q(nuid())}))')
for (a, b, via, wdt, _basis) in PD.DISPLAY_TRACKS + PD.DISPLAY_TRACKS_OTHER:
    na, nb = net_of(*a), net_of(*b)
    if na != nb or na is None:
        raise SystemExit(f"track {a}-{b} joins {na} and {nb}")
    pts = [PADPOS[a]] + [dw(*p) for p in via] + [PADPOS[b]]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        TRACKS.append(f'(segment (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (width {f(wdt)}) (layer "F.Cu") (net {NETNUM[na]}) (uuid {q(nuid())}))')
# wire links: the wire on the component side is drawn as an F.Cu track between the two pads
for ref, d in PD.POWER.items():
    if d["kind"] == "link":
        na, nb = net_of(ref, "1"), net_of(ref, "2")
        if na != nb:
            raise SystemExit(f"wire link {ref} joins {na} and {nb}")
        (x1, y1), (x2, y2) = PADPOS[(ref, "1")], PADPOS[(ref, "2")]
        TRACKS.append(f'(segment (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (width 0.6) (layer "F.Cu") (net {NETNUM[na]}) (uuid {q(nuid())}))')
ZONES = []
PHOTO_CU = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photo_copper.json")))
for k, z in enumerate(PHOTO_CU["zones"]):
    net = SHORT2NET.get(z["net"], z["net"])
    if net not in NETNUM:
        raise SystemExit(f"zone net {net} not in the schematic netlist")
    pts = " ".join(f"(xy {f(x)} {f(y)})" for x, y in (pw(*p) for p in z["pts"]))
    holes = "".join(" (polygon (pts " + " ".join(f"(xy {f(x)} {f(y)})" for x, y in (pw(*p) for p in h)) + "))"
                    for h in z.get("holes", []))
    pri = 0
    ZONES.append(f'(zone (net {NETNUM[net]}) (net_name {q(net)}) (layer "B.Cu") (uuid {q(nuid())}) (hatch edge 0.5) (priority {pri}) '
                 f'(connect_pads yes (clearance 0.15)) (min_thickness 0.2) (filled_areas_thickness no) '
                 f'(fill yes (thermal_gap 0.3) (thermal_bridge_width 0.5) (island_removal_mode 1)) (polygon (pts {pts})){holes})')

# ---------------------------------------------------------------------------
# write
# ---------------------------------------------------------------------------
LAYERS = '''(layers (0 "F.Cu" signal) (2 "B.Cu" signal) (9 "F.Adhes" user "F.Adhesive") (11 "B.Adhes" user "B.Adhesive")
 (13 "F.Paste" user) (15 "B.Paste" user) (5 "F.SilkS" user "F.Silkscreen") (7 "B.SilkS" user "B.Silkscreen")
 (1 "F.Mask" user) (3 "B.Mask" user) (17 "Dwgs.User" user "User.Drawings") (19 "Cmts.User" user "User.Comments")
 (21 "Eco1.User" user "User.Eco1") (23 "Eco2.User" user "User.Eco2") (25 "Edge.Cuts" user) (27 "Margin" user)
 (31 "F.CrtYd" user "F.Courtyard") (29 "B.CrtYd" user "B.Courtyard") (35 "F.Fab" user) (33 "B.Fab" user))'''
hdr = ['(kicad_pcb (version 20241229) (generator "pcbnew") (generator_version "9.0")',
       '(general (thickness 1.6) (legacy_teardrops no))', '(paper "A3")',
       '(title_block (title "LF5390B fan controller boards, as photographed") (date "2026-12-21") (rev "F") '
       '(company "Tim \'mithro\' Ansell") (comment 1 "Pads measured on photos 9, 27, 28, 31 and 32. Solder-side copper traced from photo 9; display top copper from photos 27-32.") '
       '(comment 2 "Reverse-engineered from photos; not measured with calipers or checked with a meter."))',
       LAYERS, '(setup (pad_to_mask_clearance 0) (allow_soldermask_bridges_in_footprints no) (tenting front back))',
       '(net 0 "")'] + [f'(net {NETNUM[n]} {q(n)})' for n in NETS]
doc = hdr + FOOTPRINTS + BODY + TRACKS + VIAS + ZONES + ['(embedded_fonts no)', ')']
open(os.path.join(OUT, PROJECT + ".kicad_pcb"), "w").write("\n".join(doc) + "\n")

pretty = os.path.join(OUT, PROJECT + ".pretty")
os.makedirs(pretty, exist_ok=True)
for name, txt in CUSTOM_LIB.items():
    open(os.path.join(pretty, name + ".kicad_mod"), "w").write(dump(parse(txt)[0], 0) + "\n")
open(os.path.join(OUT, "fp-lib-table"), "w").write(
    '(fp_lib_table\n  (version 7)\n  (lib (name "fan-controller")(type "KiCad")(uri "${KIPRJMOD}/fan-controller.pretty")(options "")'
    '(descr "Footprints drawn from the photographed LF5390B boards"))\n)\n')
for ref, lib, err, r in REPORT:
    print(f"fit {ref:5s} {lib:38s} rot {r:6.1f}  worst pad error {err:.2f} mm")
print("ok", len(FOOTPRINTS), "footprints", len(TRACKS), "track segments", len(ZONES), "zones")
