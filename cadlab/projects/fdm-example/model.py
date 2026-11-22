"""Show FDM geometry on two parts with independent print foundations."""

import cadquery as cq
from soma import add_part, param

from parts.fdm import (
    DEFAULT_LAYER_HEIGHT,
    counterbore_cutter,
    foundation_from_face,
    layer_boundary_at_or_above,
    print_location,
    relieved_pocket_cutter,
    ribbed_screw_bore_cutter,
    seam_relief_bore_cutter,
    teardrop_cutter,
    zip_tie_channel_cutter,
)

BORE_DIAMETER = param(8.0, "Clearance diameter", min=6, max=12, step=0.5, unit="mm")
LAYER_HEIGHT = param(
    DEFAULT_LAYER_HEIGHT,
    "Layer height",
    min=0.08,
    max=0.32,
    step=0.01,
    unit="mm",
    group="Print",
)
WIDTH, DEPTH, HEIGHT = 48, 18, 24
DETAILS_WIDTH, DETAILS_DEPTH, DETAILS_HEIGHT = 64, 40, 14
ROOF_ANGLE = 45.0
ROOF_FLAT_WIDTH = 1.0
CORNER_CHAMFER = 1.0
RIM_CHAMFER = 2 * LAYER_HEIGHT
HEAD_CLEARANCE_DIAMETER = 8.2
SHANK_DIAMETER = 4.5
MIN_HEAD_DEPTH = 4.24
HEAD_SEAT_Z = layer_boundary_at_or_above(MIN_HEAD_DEPTH, layer_height=LAYER_HEIGHT)


def finish_block(block: cq.Shape) -> cq.Workplane:
    corners = cq.Workplane(obj=block).edges("|Z and (<X or >X)").chamfer(CORNER_CHAMFER)
    rims = [
        edge
        for face in corners.faces("<Z or >Z").vals()
        for edge in face.outerWire().Edges()
    ]
    return corners.newObject(rims).chamfer(RIM_CHAMFER)


def supported_holes() -> cq.Workplane:
    # This part prints on its assembly -Y face.
    blank = cq.Solid.makeBox(WIDTH, HEIGHT, DEPTH, (-3, 14, 3))
    face = cq.Workplane(obj=blank).faces("<Y").val()
    foundation = foundation_from_face(face, x_direction=(1, 0, 0))
    bore = teardrop_cutter(
        start=foundation.toWorldCoords((-6, DEPTH / 2 + 1, HEIGHT / 2)),
        axis=-foundation.yDir,
        print_up=foundation.zDir,
        diameter=BORE_DIAMETER,
        depth=DEPTH + 2,
        roof_angle=ROOF_ANGLE,
        roof_flat_width=ROOF_FLAT_WIDTH,
    )
    part = blank.cut(bore).moved(print_location(foundation))
    counterbore = counterbore_cutter(
        start=(13, 0, 0),
        shank_diameter=SHANK_DIAMETER,
        head_diameter=HEAD_CLEARANCE_DIAMETER,
        head_depth=HEAD_SEAT_Z,
        depth=HEIGHT,
        layer_height=LAYER_HEIGHT,
    )
    return finish_block(part.cut(counterbore))


def details_entry(x: float, y: float) -> cq.Plane:
    return cq.Plane((x, y, DETAILS_HEIGHT), xDir=(1, 0, 0), normal=(0, 0, -1))


def mounting_details() -> cq.Workplane:
    # This part prints on its assembly -Z face.
    blank = cq.Solid.makeBox(DETAILS_WIDTH, DETAILS_DEPTH, DETAILS_HEIGHT, (53, 20, 10))
    face = cq.Workplane(obj=blank).faces("<Z").val()
    foundation = foundation_from_face(face, x_direction=(1, 0, 0))
    part = blank.moved(print_location(foundation))

    pocket = relieved_pocket_cutter(
        details_entry(-18, -9), width=14, length=10, depth=4, relief_radius=1
    )
    seam_bore = seam_relief_bore_cutter(
        details_entry(0, -9),
        diameter=7,
        depth=DETAILS_HEIGHT,
        relief_depth=0.20,
    )
    ribbed_bore = ribbed_screw_bore_cutter(
        details_entry(17, -9),
        clearance_diameter=5.2,
        rib_tip_diameter=3.8,
        depth=8,
        lead_in_depth=1.5,
    )
    tie_channel = zip_tie_channel_cutter(
        details_entry(-16, 9), width=4, thickness=1.5, bridge_radius=2.5
    )
    membrane = counterbore_cutter(
        start=(13, 9, 0),
        shank_diameter=SHANK_DIAMETER,
        head_diameter=HEAD_CLEARANCE_DIAMETER,
        head_depth=HEAD_SEAT_Z,
        depth=DETAILS_HEIGHT,
        layer_height=LAYER_HEIGHT,
        strategy="membrane",
    )
    return finish_block(part.cut(pocket, seam_bore, ribbed_bore, tie_channel, membrane))


add_part("Print design example", supported_holes())
add_part("Mounting details", mounting_details().translate((0, 35, 0)))
