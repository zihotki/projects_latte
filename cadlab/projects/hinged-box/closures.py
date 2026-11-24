"""External latch geometry in the closed box coordinate system."""

from math import sqrt

import cadquery as cq
from soma.fdm import foundation_from_face, print_location


SLIDE_WIDTH = 16.0
SLIDE_TRAVEL = 17.0
GUIDE_GAP = 0.30
SLIDE_FACE = 10.7
DETENT_X = 0.0
STOP_GAP = 0.35


def side_prism(profile, start, width):
    return cq.Workplane("YZ", origin=(start, 0, 0)).polyline(profile).close().extrude(width).val()


def block(x, y, z, width, depth, height):
    return cq.Solid.makeBox(width, depth, height, (x, y, z))


def front_prism(front, profile, start, width):
    return side_prism([(front + y, z) for y, z in profile], start, width)


def snap_catch(front, base_height, lid_top, layer_height):
    """A passive pull-to-open catch. Flexure length runs along the print layers."""
    cam = base_height - 2.35
    hook_start, hook_width = 1.0, 10.5
    center = (-(hook_start + hook_width / 2), 0, 0)
    keeper = front_prism(front, [
        (-0.8, cam - 4.6), (0, cam - 4.6), (4.25, cam - 0.35),
        (4.25, cam + 0.15), (2.55, cam + 1.85), (-0.8, cam + 1.85),
    ], 0.5, 13.0)

    # Broaden the spring into the lid at the fixed end. The tip projects
    # beyond the keeper so a finger can lift the catch from below.
    beam_profile = [
        (-20, -0.8), (-14, -0.8), (-14, 2.8), (-11, 4.6),
        (11, 4.6), (14, 5.3), (14, 6.9), (11.5, 7.4),
        (8.5, 6.55), (-12, 6.55), (-20, 2.3),
    ]
    beam = (
        cq.Workplane("XY", origin=(0, front, lid_top))
        .polyline(beam_profile).close().extrude(-4.6)
    )
    root = cq.selectors.NearestToPointSelector((-14, front + 2.8, lid_top - 2.3))
    beam = beam.edges(root).fillet(1.0).val()
    hook_level = cam - 0.65
    hook = front_prism(front, [
        (4.6, lid_top - 4.35), (6.55, lid_top - 4.35), (6.55, hook_level - 1.85),
        (4.65, hook_level - 1.85), (3.65, hook_level - 0.85), (3.65, hook_level - 0.70),
        (4.6, hook_level + 0.25),
    ], hook_start, hook_width)
    latch = beam.fuse(hook).clean()
    top = cq.Workplane(obj=latch).faces(">Z").val()
    latch = latch.chamfer(2 * layer_height, None, top.outerWire().Edges())
    return keeper.translate(center), latch.translate(center)


def slide_lock(front, base_height, lid_top, layer_height):
    """The box carries a captive dovetail and the lid carries a short keeper."""
    half = SLIDE_WIDTH / 2
    rail_top = base_height - 1.85
    left_limit = -half - STOP_GAP
    right_limit = half + SLIDE_TRAVEL + STOP_GAP
    gate_x = left_limit - 3.5
    guide_depth = 8.1
    detent_z = rail_top - 3.15
    rail = front_prism(front, [
        (-0.8, rail_top - 17.1), (0, rail_top - 17.1),
        (guide_depth, rail_top - 9.0), (guide_depth, rail_top), (-0.8, rail_top),
    ], gate_x - 3.3, right_limit - gate_x + 6.0)
    entry_x = gate_x - 3.5
    channel = front_prism(
        front, dovetail_profile(rail_top, 0), entry_x, right_limit - entry_x,
    )
    gate, sockets = slide_stop(front, gate_x, left_limit, guide_depth, rail_top, layer_height)
    rail = rail.cut(channel, *sockets)

    for x in (DETENT_X, DETENT_X + SLIDE_TRAVEL):
        pocket = front_prism(front, [
            (guide_depth - 0.55, detent_z - 0.8), (guide_depth + 0.5, detent_z - 0.8),
            (guide_depth + 0.5, detent_z + 1.15), (guide_depth - 0.55, detent_z + 0.1),
        ], x - 1.7, 3.4)
        rail = rail.cut(pocket)
    front_outline = cq.Workplane(obj=rail).faces(">Y").val().outerWire()
    rail = rail.chamfer(2 * layer_height, None, front_outline.Edges())

    lid_top_edge = lid_top - 0.4
    lid_rail = front_prism(front, [
        (-0.8, lid_top - 5.65), (4.0, lid_top - 5.65),
        (4.0, lid_top_edge - 4.0), (0, lid_top_edge), (-0.8, lid_top_edge),
    ], -7.25, 14.5)
    lid_rail = cq.Workplane(obj=lid_rail).faces("|X").edges().chamfer(GUIDE_GAP).val()
    slider = slider_body(front, rail_top, lid_top_edge, guide_depth, detent_z, layer_height)
    return rail.clean(), lid_rail, slider, gate


def dovetail_profile(top, clearance):
    """Inward clearance on both sidewalls, the floor, and the 45° shoulders."""
    center = 4.0
    head, neck = 2.6 - clearance, 1.4 - clearance
    floor = top - 4.2 + clearance
    shoulder = top - 3.2 - (sqrt(2) - 1) * clearance
    return [
        (center - head, floor), (center + head, floor),
        (center + head, shoulder), (center + neck, shoulder + 1.2),
        (center + neck, top + 1.65), (center - neck, top + 1.65),
        (center - neck, shoulder + 1.2), (center - head, shoulder),
    ]


def slide_stop(front, center, limit, guide_depth, top, layer_height):
    """Snap the stop into the front of the guide after inserting the slider."""
    bottom = top - 7.8
    shoulder = guide_depth - 5.9
    slot = block(center - 2.35, front + shoulder - 1.65, bottom - 0.18, 4.7, 8.4, 2.96)
    catch_pocket = block(center - 2.77, front + shoulder - 1.55, bottom - 0.1, 5.54, 1.80, 2.8)
    cap = block(center - 2.95, front + guide_depth, bottom, limit - center + 2.95, 2.45, 5.1)
    arm = [
        (0.60, guide_depth + 0.3), (2.08, guide_depth + 0.3),
        (2.08, shoulder), (2.62, shoulder), (2.62, shoulder - 0.37),
        (1.82, shoulder - 1.30), (0.74, shoulder - 1.30),
    ]
    legs = [
        cq.Workplane("XY", origin=(center, front, bottom))
        .polyline([(side * x, y) for x, y in arm]).close().extrude(2.6).val()
        for side in (-1, 1)
    ]
    stop = cap.fuse(*legs).clean()
    face = cq.Workplane(obj=stop).faces("<Z").val()
    return stop.chamfer(min(layer_height, 0.2), None, face.outerWire().Edges()), (slot, catch_pocket)


def slider_body(front, top, lid_edge, guide_depth, detent_z, layer_height):
    half = SLIDE_WIDTH / 2
    jaw_start = 1.45
    latch_gap = sqrt(2) * GUIDE_GAP
    wall = guide_depth + GUIDE_GAP
    slider = front_prism(front, [
        (jaw_start, lid_edge - jaw_start + latch_gap),
        (jaw_start, lid_edge - jaw_start + latch_gap + 2.4),
        (8.5, lid_edge - 1.4), (SLIDE_FACE, lid_edge - 3.0),
        (SLIDE_FACE, detent_z - 7.8), (wall, detent_z - 7.8),
        (wall, top + 0.35), (3.0, top + 0.35), (3.0, top + 2.3),
        (4.0 + GUIDE_GAP, top + 2.3),
        (4.0 + GUIDE_GAP, lid_edge - (4.0 + GUIDE_GAP) + latch_gap),
    ], -half, SLIDE_WIDTH)
    key = front_prism(front, dovetail_profile(top, GUIDE_GAP), -half, SLIDE_WIDTH)
    slider = slider.fuse(key).clean()
    slider = cq.Workplane(obj=slider).faces("|X").edges().chamfer(layer_height).val()

    # Both ends of the detent spring support its first bridge. It bends
    # within the YZ print layers and carries only the small detent load.
    spring_half = 2.30
    span, slit = 10.8, 0.68
    end = span / 2
    back = SLIDE_FACE - 0.90
    slots = [
        (cq.Workplane("XZ", origin=(0, front + SLIDE_FACE + 0.15, 0))
         .moveTo(x, detent_z).slot2D(span, slit, angle=90).extrude(SLIDE_FACE - wall + 0.35).val())
        for x in (-spring_half - slit / 2, spring_half + slit / 2)
    ]
    relief = front_prism(front, [
        (wall - 0.2, detent_z - end), (back, detent_z - end + 0.6),
        (back, detent_z + end - 0.6), (wall - 0.2, detent_z + end),
    ], -spring_half, 2 * spring_half)
    slider = slider.cut(*slots, relief)
    nose_outline = [
        (-2.2, back + 0.2), (-0.22, guide_depth - 0.16),
        (0.22, guide_depth - 0.16), (2.2, back + 0.2),
    ]
    nose = (
        cq.Workplane("XY", origin=(DETENT_X, front, detent_z - 0.48))
        .polyline(nose_outline).close().extrude(0.80).val()
    )
    slider = slider.fuse(nose).clean()
    for x in (-3.6, 0, 3.6):
        grip = cq.Solid.makeCylinder(0.85, 2.8, (x, front + SLIDE_FACE + 0.22, top - 0.45))
        slider = slider.cut(grip)
    return slider.clean()


def on_bed(shape, bed_face, x, y, *, x_direction=(1, 0, 0)):
    face = cq.Workplane(obj=shape).faces(bed_face).val()
    foundation = foundation_from_face(face, x_direction=x_direction)
    part = shape.moved(print_location(foundation))
    bounds = part.BoundingBox()
    return part.translate((x - bounds.xmin, y - bounds.ymin, 0))
