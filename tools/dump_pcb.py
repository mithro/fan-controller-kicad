# SPDX-License-Identifier: Apache-2.0
"""Dump the PCB's copper and parts to tools/pcb_geometry.json for gen_overlay.py.

Runs inside KiCad's Python (pcbnew), for example with the official image:
  docker run --rm -v "$PWD":/w -w /w kicad/kicad:9.0 python3 tools/dump_pcb.py
It fills the zones first, so the dump shows the copper as KiCad makes it.
"""
import json
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(HERE, "..", "fan-controller.kicad_pcb"))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
MM = 1e6


def polys(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        out.append([[round(o.CPoint(j).x / MM, 3), round(o.CPoint(j).y / MM, 3)] for j in range(o.PointCount())])
    return out


res = {"tracks": [], "zones": [], "pads": [], "fps": []}
for t in b.GetTracks():
    res["tracks"].append({"a": [t.GetStart().x / MM, t.GetStart().y / MM], "b": [t.GetEnd().x / MM, t.GetEnd().y / MM],
                          "w": t.GetWidth() / MM, "layer": b.GetLayerName(t.GetLayer()), "net": t.GetNetname()})
for z in b.Zones():
    for lay in z.GetLayerSet().Seq():
        res["zones"].append({"layer": b.GetLayerName(lay), "net": z.GetNetname(), "polys": polys(z.GetFilledPolysList(lay))})
for fp in b.GetFootprints():
    res["fps"].append({"ref": fp.GetReference(), "value": fp.GetValue(), "side": "B" if fp.IsFlipped() else "F",
                       "x": fp.GetPosition().x / MM, "y": fp.GetPosition().y / MM, "rot": fp.GetOrientationDegrees()})
    for p in fp.Pads():
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not p.IsOnLayer(lay):
                continue
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, lay, 0, 5000, pcbnew.ERROR_INSIDE)
            res["pads"].append({"ref": fp.GetReference(), "num": p.GetNumber(), "net": p.GetNetname(),
                                "layer": b.GetLayerName(lay), "polys": polys(ps),
                                "x": p.GetPosition().x / MM, "y": p.GetPosition().y / MM})
json.dump(res, open(os.path.join(HERE, "pcb_geometry.json"), "w"))
print(len(res["pads"]), "pads", len(res["zones"]), "zone layers", len(res["fps"]), "footprints")
