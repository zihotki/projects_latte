"""Print-in-place box with a locating rim and two latch options."""

import cadquery as cq
from soma import add_part, param
from soma.fdm import DEFAULT_LAYER_HEIGHT, conical_hinge, rounded_bed_edge

from closures import SLIDE_TRAVEL, on_bed, side_prism, slide_lock, snap_catch

LAYER_HEIGHT = param(DEFAULT_LAYER_HEIGHT, "Layer height", min=0.12, max=0.28, step=0.04, unit="mm")
CONE_CLEARANCE = param(0.35, "Cone surface clearance", min=0.25, max=0.60, step=0.05, unit="mm")
END_GAP = param(0.45, "Knuckle end gap", min=0.30, max=0.70, step=0.05, unit="mm")
LID_ANGLE = param(
    0, "Lid rotation from print pose", min=0, max=180, step=5, unit="°",
    help="Set to 0° for export or 180° to inspect the closed fit.",
)

CLOSURE = param("Slide lock", "Closure", options=["Slide lock", "Snap catch"])
SLIDE_POSITION = param(
    "Locked", "Slider position", options=["Locked", "Open"],
    help="Show the lock position with the lid at 180°. During lid travel the slider stays open.",
)

WIDTH, DEPTH = 72.0, 44.0
BASE_HEIGHT, LID_HEIGHT = 28.0, 6.0
WALL, FLOOR, CORNER = 2.4, 2.4, 4.5
SEATING_GAP = 0.30
RIM_INSET, RIM_WIDTH, RIM_RISE = 1.55, 1.5, 1.30
RIM_CLEARANCE, RECESS_DEPTH = 0.25, 1.7
BACK = 6.5
FRONT = BACK + DEPTH
CLOSED_HEIGHT = BASE_HEIGHT + SEATING_GAP + LID_HEIGHT
AXIS_Z = CLOSED_HEIGHT / 2
HINGE_START, HINGE_END = (0, 0, AXIS_Z), (1, 0, AXIS_Z)
BARREL_RADIUS = 5.2
FIXED_WIDTH, MOVING_WIDTH = 7.0, 11.0
RIM_CHAMFER = 2 * LAYER_HEIGHT
PRINT_FOUNDATION = cq.Plane.XY()
SLIDER_BED_FACE = "<X"
STOP_BED_FACE = "<Z"


def rounded_prism(inset: float, z: float, height: float) -> cq.Shape:
    return (
        cq.Workplane(PRINT_FOUNDATION).transformed(offset=(0, BACK + DEPTH / 2, z))
        .box(WIDTH - 2 * inset, DEPTH - 2 * inset, height, centered=(True, True, False))
        .edges("|Z").fillet(CORNER - inset).val()
    )


def tray(height: float) -> cq.Shape:
    return rounded_prism(0, 0, height).cut(rounded_prism(WALL, FLOOR, height)).clean()


def locating_rim() -> cq.Shape:
    """A continuous tongue that registers the lid around the opening."""
    root = BASE_HEIGHT - 0.8
    rise = BASE_HEIGHT + RIM_RISE - root
    inner_inset = RIM_INSET + RIM_WIDTH
    ramp_height = inner_inset - WALL
    tongue = rounded_prism(RIM_INSET, root, rise)
    ramp = rounded_prism(WALL, root - 0.3, ramp_height + 0.3)
    edges = cq.Workplane(obj=ramp).faces(">Z").val().outerWire().Edges()
    ramp = ramp.chamfer(ramp_height, None, edges)
    opening = rounded_prism(inner_inset, root + ramp_height, rise - ramp_height + 0.2)
    return tongue.cut(ramp, opening).clean()


def lid_tray() -> cq.Shape:
    recess_z = LID_HEIGHT - RECESS_DEPTH
    recess = rounded_prism(RIM_INSET - RIM_CLEARANCE, recess_z, RECESS_DEPTH + 0.2)
    return tray(LID_HEIGHT).cut(recess).clean()


def supported_knuckle(knuckle: cq.Shape, start: float, width: float, side: int) -> cq.Shape:
    """Connect a knuckle to its rear wall with a 45-degree ramp."""
    root_y = BACK + WALL / 2
    ramp_z = AXIS_Z - BARREL_RADIUS - 0.4
    bottom = [(root_y, ramp_z - root_y), (0, ramp_z), (-BARREL_RADIUS, ramp_z + BARREL_RADIUS)]
    crown = [(-BARREL_RADIUS, AXIS_Z), (0, AXIS_Z + 1.5)]
    if side == -1:
        crown.extend([(BACK - 0.45, LID_HEIGHT - 0.3), (root_y, LID_HEIGHT - 0.3)])
    else:
        crown.append((root_y, AXIS_Z + 1.5))
    mask = [bottom[0], bottom[1], (-BARREL_RADIUS - 1, ramp_z + BARREL_RADIUS + 1),
            (-BARREL_RADIUS - 1, AXIS_Z + BARREL_RADIUS + 1), (root_y, AXIS_Z + BARREL_RADIUS + 1)]
    support = side_prism([(side * y, z) for y, z in bottom + crown], start, width)
    if side == -1:
        socket_space = cq.Solid.makeCylinder(4, width, (start, 0, AXIS_Z), (1, 0, 0))
        support = support.cut(socket_space)
    trim = side_prism([(side * y, z) for y, z in mask], -WIDTH, 2 * WIDTH)
    return knuckle.intersect(trim).fuse(support).clean()


def hinge_pair(center: float) -> tuple[list[cq.Shape], cq.Shape]:
    plane = cq.Plane((center, 0, AXIS_Z))
    fixed, moving = conical_hinge(
        plane, barrel_radius=BARREL_RADIUS, moving_width=MOVING_WIDTH, fixed_width=FIXED_WIDTH,
        cone_radius=3, tip_radius=0.8, cone_clearance=CONE_CLEARANCE, end_gap=END_GAP,
    )
    half = MOVING_WIDTH / 2
    first = supported_knuckle(fixed[0], center - half - END_GAP - FIXED_WIDTH, FIXED_WIDTH, 1)
    second = supported_knuckle(fixed[1], center + half + END_GAP, FIXED_WIDTH, 1)
    lid_knuckle = supported_knuckle(moving, center - half, MOVING_WIDTH, -1)
    return [first, second], lid_knuckle


def finish(body: cq.Shape, shell: cq.Shape, rim_tongue: cq.Shape | None = None) -> cq.Shape:
    bed = cq.Workplane(obj=shell).faces("<Z").val()
    bed_finish = rounded_bed_edge(shell, bed, chamfer=RIM_CHAMFER, radius=RIM_CHAMFER * 0.75)
    bed_cuts = shell.cut(bed_finish)
    # Use the uninterrupted shell loops to size the final edge cuts.
    rim = cq.Workplane(obj=shell).faces(">Z").val()
    rim_cuts = shell.cut(shell.chamfer(RIM_CHAMFER, None, rim.outerWire().Edges()))
    if rim_tongue is None:
        return body.cut(bed_cuts, rim_cuts).clean()
    top = cq.Workplane(obj=rim_tongue).faces(">Z").val()
    lead = rim_tongue.cut(rim_tongue.chamfer(0.55, None, top.outerWire().Edges()))
    return body.cut(bed_cuts, rim_cuts, lead).clean()


def box_parts(base_catch: cq.Shape, lid_catch: cq.Shape) -> tuple[cq.Shape, cq.Shape]:
    fixed, moving = [], []
    for center in (-17, 17):
        posts, leaf = hinge_pair(center)
        fixed.extend(posts)
        moving.append(leaf)
    base_shell = tray(BASE_HEIGHT)
    lid_shell = lid_tray().rotate((0, 0, 0), (0, 0, 1), 180)
    rim = locating_rim()
    lid_catch = lid_catch.rotate(HINGE_START, HINGE_END, 180)
    base = base_shell.fuse(*fixed, rim, base_catch).clean()
    lid = lid_shell.fuse(*moving, lid_catch).clean()
    return finish(base, base_shell, rim), finish(lid, lid_shell)


if CLOSURE == "Slide lock":
    base_catch, lid_catch, slider, stop = slide_lock(FRONT, BASE_HEIGHT, CLOSED_HEIGHT, LAYER_HEIGHT)
else:
    base_catch, lid_catch = snap_catch(FRONT, BASE_HEIGHT, CLOSED_HEIGHT, LAYER_HEIGHT)

base, lid = box_parts(base_catch, lid_catch)
lid_position = lid.rotate(HINGE_START, HINGE_END, -LID_ANGLE)
box = cq.Compound.makeCompound([base, lid_position])
add_part("Conical hinge box", box)

if CLOSURE == "Slide lock":
    if LID_ANGLE == 0:
        slider = on_bed(slider, SLIDER_BED_FACE, -16, FRONT + 12, x_direction=(0, 1, 0))
        stop = on_bed(stop, STOP_BED_FACE, 6, FRONT + 12)
    elif LID_ANGLE != 180 or SLIDE_POSITION == "Open":
        slider = slider.translate((SLIDE_TRAVEL, 0, 0))
    add_part("Thumb slider", slider)
    add_part("Slide travel stop", stop)
