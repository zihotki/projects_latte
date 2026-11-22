"""Check the FDM demo with CAD Lab's Python and a temporary project."""

import json
import shutil
import tempfile
from math import isclose, sqrt
from pathlib import Path

import cadquery as cq
from soma import build

PROJECT = Path(__file__).resolve().parents[1]


def check_supported_holes(
    part: cq.Shape, diameter: float, seat: float, layer: float, rim: float
) -> None:
    bore = cq.Solid.makeCylinder(diameter / 2, 18, (-6, -9, 12), (0, 1, 0))
    assert part.intersect(bore).Volume() < 1e-6
    roof = 12 + diameter / sqrt(2) - 0.5
    assert not part.isInside((-6 + 0.49, 0, roof - 0.002))
    assert part.isInside((-6 + 0.60, 0, roof - 0.002))

    # Check both seat lands, the open slot, and the square on the next layer.
    assert not part.isInside((13, 3, seat - layer / 2))
    assert part.isInside((13, 3, seat + layer / 2))
    assert part.isInside((13, -3, seat + layer / 2))
    assert not part.isInside((16, 0, seat + layer / 2))
    assert part.isInside((16, 0, seat + 1.5 * layer))
    assert not part.isInside((15.1, 2.1, seat + 1.5 * layer))
    assert part.isInside((15.1, 2.1, seat + 2.5 * layer))
    shank = cq.Solid.makeCylinder(2.25, 24, (13, 0, 0))
    assert part.intersect(shank).Volume() < 1e-6

    # At half the chamfer height, the outside edge has moved half its width.
    assert part.isInside((24 - rim / 2 - 0.02, 0, rim / 2))
    assert not part.isInside((24 - rim / 2 + 0.02, 0, rim / 2))


def check_mounting_details(part: cq.Shape, seat: float, layer: float) -> None:
    # The cut extends past a nominal corner. Mid-wall fit remains 14 mm.
    assert not part.isInside((-10.6, -3.6, 12))
    assert not part.isInside((-11.1, -9, 12))
    assert part.isInside((-10.9, -9, 12))

    # The shallow point adds room beside the full 7 mm bore.
    bore = cq.Solid.makeCylinder(3.5, 14, (0, -9, 0))
    assert part.intersect(bore).Volume() < 1e-6
    assert not part.isInside((3.67, -9, 7))
    assert part.isInside((3.73, -9, 7))
    assert not part.isInside((3.55, -8.7, 7))
    assert part.isInside((3.62, -8.7, 7))
    assert part.isInside((-3.62, -9, 7))
    center = cq.Vector(0, -9, 14)
    top = cq.Workplane(obj=part).faces(">Z").val()
    mouth = min(top.innerWires(), key=lambda wire: (wire.Center() - center).Length)
    edges = mouth.Edges()
    assert sorted(edge.geomType() for edge in edges) == ["CIRCLE", "LINE", "LINE"]
    for edge in (edge for edge in edges if edge.geomType() == "LINE"):
        ends = (edge.startPoint() - center, edge.endPoint() - center)
        radius = min(ends, key=lambda vector: vector.Length)
        assert isclose(radius.Length, 3.5, abs_tol=1e-7)
        assert isclose(edge.tangentAt().dot(radius), 0, abs_tol=1e-7)

    # The screw pilot has an open entrance above the first full-height rib.
    assert not part.isInside((19.4, -9, 13.8))
    assert part.isInside((19.43, -8.35, 11))
    assert not part.isInside((18.88, -9, 11))
    assert part.isInside((18.92, -9, 11))

    # The tie has two open mouths and a continuous path under an intact bridge.
    assert not part.isInside((-16, 6, 13.75))
    assert not part.isInside((-16, 12, 13.75))
    assert not part.isInside((-16, 9, 10.8))
    assert part.isInside((-16, 9, 12.25))

    # The membrane closes the axial bore through one layer only.
    assert not part.isInside((13, 9, seat - 0.01))
    assert part.isInside((13, 9, seat + 0.01))
    assert part.isInside((13, 9, seat + layer - 0.01))
    assert not part.isInside((13, 9, seat + layer + 0.01))


def validate() -> None:
    with tempfile.TemporaryDirectory(prefix="cadlab-fdm-check-") as directory:
        root = Path(directory)
        shutil.copy2(PROJECT / "model.py", root / "model.py")
        shutil.copytree(PROJECT / "parts", root / "parts")
        cases = (
            (6, 0.20, 4.40),
            (8, 0.20, 4.40),
            (12, 0.20, 4.40),
            (6, 0.32, 4.48),
            (12, 0.08, 4.24),
            (8, 0.12, 4.32),
        )
        for diameter, layer, seat in cases:
            values = {"values": {"BORE_DIAMETER": diameter, "LAYER_HEIGHT": layer}}
            (root / "parameters.json").write_text(json.dumps(values))
            shapes = {part["name"]: part["shape"] for part in build.run_model(root)}
            holes = shapes["Print design example"]
            details = shapes["Mounting details"]
            for shape in shapes.values():
                assert shape.isValid() and len(shape.Solids()) == 1
                assert isclose(shape.BoundingBox().zmin, 0, abs_tol=1e-7)
            assert holes.intersect(details).Volume() < 1e-6
            check_supported_holes(holes, diameter, seat, layer, 2 * layer)
            check_mounting_details(details.translate((0, -35, 0)), seat, layer)


if __name__ == "__main__":
    validate()
    print("FDM foundations, clearances, bridges, seats, and mounting details passed.")
