"""Check the box, snap release, and slide lock in build and assembly poses."""

import json
import shutil
import tempfile
from pathlib import Path

import cadquery as cq
from soma import build

PROJECT = Path(__file__).resolve().parents[1]
AXIS = ((0, 0, 17.15), (1, 0, 17.15))
TOLERANCE = 1e-5


def build_parts(project, **values):
    (project / "parameters.json").write_text(json.dumps({"values": values}))
    parts = [part["shape"] for part in build.run_model(project)]
    assert len(parts) == (1 if values["CLOSURE"] == "Snap catch" else 3)
    assert all(part.isValid() for part in parts)
    assert all(len(part.Solids()) == 1 for part in parts[1:])
    assert len(parts[0].Solids()) == 2
    return parts


def print_pose(project, closure, **settings):
    parts = build_parts(project, CLOSURE=closure, **settings)
    bodies = [body for part in parts for body in part.Solids()]
    assert all(abs(body.BoundingBox().zmin) < TOLERANCE for body in bodies)
    bounds = cq.Compound.makeCompound(bodies).BoundingBox()
    assert max(bounds.xlen, bounds.ylen) < 256
    for i, body in enumerate(bodies):
        for other in bodies[i + 1:]:
            assert body.distance(other) > TOLERANCE
    lid, base = sorted(parts[0].Solids(), key=lambda body: body.Center().y)
    return base, lid


def overlaps(a, b):
    return a.intersect(b).Volume() > TOLERANCE


def posed(lid, angle):
    return lid.rotate(*AXIS, -angle)


def check_box(base, lid):
    for shift in (-0.9, 0.9):
        assert overlaps(base, lid.translate((shift, 0, 0)))
    for angle in range(0, 176, 5):
        assert not overlaps(base, posed(lid, angle)), angle

    closed = posed(lid, 180)
    assert not overlaps(base, closed)
    for x, y in ((-33.5, 28.5), (33.5, 28.5), (0, 8.8), (0, 48.2)):
        assert base.isInside((x, y, 28.6))
        assert not closed.isInside((x, y, 28.6))


def check_snap(base, lid):
    assert overlaps(base, posed(lid, 178.5))
    tip_zone = cq.Solid.makeBox(17, 10, 11, (-6.25, -63, 2))
    hook = lid.intersect(tip_zone)
    remainder = lid.cut(tip_zone)
    released_hook = hook.translate((0, -1.2, 0))
    for step in range(1750, 1801, 5):
        angle = step / 10
        assert not overlaps(base, posed(remainder, angle)), angle
        assert not overlaps(base, posed(released_hook, angle)), angle


def check_slider(project, base, lid):
    _, slider, stop = build_parts(project, CLOSURE="Slide lock", LID_ANGLE=180)
    _, open_slider, _ = build_parts(
        project, CLOSURE="Slide lock", LID_ANGLE=180, SLIDE_POSITION="Open"
    )
    closed = posed(lid, 180)
    assert abs(open_slider.Center().x - slider.Center().x - 17) < TOLERANCE
    assert not overlaps(base, slider)
    assert not overlaps(base, open_slider)
    assert not overlaps(closed, stop)
    assert not overlaps(base, stop)
    assert overlaps(base, stop.translate((0, 0.8, 0))), "Stop arms must capture the stop"
    assert overlaps(stop, slider.translate((-0.8, 0, 0)))
    assert overlaps(base, open_slider.translate((0.8, 0, 0)))

    guide_axis = ((0, 54.5, 24.0), (1, 54.5, 24.0))
    for position in (slider, slider.translate((8.5, 0, 0)), open_slider):
        # The base alone must keep the slider, including while the lid is open.
        for dy, dz in ((0.8, 0), (-0.8, 0), (0, 0.8), (0, -0.8), (0.8, 0.8), (0.8, -0.8)):
            assert overlaps(base, position.translate((0, dy, dz))), (dy, dz)
        for angle in (-15, 15):
            assert overlaps(base, position.rotate(*guide_axis, angle)), angle

    for step in range(1710, 1801, 5):
        angle = step / 10
        moving = posed(lid, angle)
        assert not overlaps(base, moving), angle
        assert not overlaps(open_slider, moving), angle
        assert not overlaps(stop, moving), angle
    assert overlaps(slider, posed(lid, 179))

    # Mid-travel contact is confined to the flexible detent nose.
    nub_zone = cq.Solid.makeBox(4.4, 0.6, 1.2, (-2.2, 58.25, 22.45))
    guide = slider.cut(nub_zone)
    for step in range(-32, 1, 2):
        assert not overlaps(base, guide.translate((step, 0, 0))), ("insertion", step)
    for step in range(18):
        shift = (step, 0, 0)
        assert not overlaps(base, guide.translate(shift)), step
        assert not overlaps(closed, slider.translate(shift)), step
    assert overlaps(base, slider.translate((8.5, 0, 0)))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="cadlab-hinged-box-") as directory:
        project = Path(directory)
        for name in ("model.py", "closures.py"):
            shutil.copy2(PROJECT / name, project / name)

        for closure in ("Snap catch", "Slide lock"):
            base, lid = print_pose(project, closure)
            check_box(base, lid)
            if closure == "Snap catch":
                check_snap(base, lid)
            else:
                check_slider(project, base, lid)
            for layer, clearance, end_gap in ((0.12, 0.25, 0.30), (0.28, 0.60, 0.70)):
                print_pose(project, closure, LAYER_HEIGHT=layer,
                           CONE_CLEARANCE=clearance, END_GAP=end_gap)

    print("Both closures passed CAD checks for print placement, engagement, and motion.")
