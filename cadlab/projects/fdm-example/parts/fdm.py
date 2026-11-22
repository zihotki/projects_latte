"""CadQuery geometry for a declared filament print orientation."""

from math import ceil, cos, isclose, isfinite, pi, radians, sin, sqrt
from typing import Literal

import cadquery as cq

Vector = cq.Vector | tuple[float, float, float]
DEFAULT_LAYER_HEIGHT = 0.20
DEFAULT_RIB_DIAMETER_RATIO = 0.40
GEOMETRY_TOLERANCE = 1e-7


def _positive(**dimensions: float) -> None:
    for name, value in dimensions.items():
        if not isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")


def _point(value: Vector, name: str) -> cq.Vector:
    point = cq.Vector(value)
    if not all(isfinite(coordinate) for coordinate in point.toTuple()):
        raise ValueError(f"{name} must contain finite coordinates")
    return point


def _unit(vector: Vector, name: str) -> cq.Vector:
    value = cq.Vector(vector)
    if not isfinite(value.Length) or value.Length == 0:
        raise ValueError(f"{name} must be a finite, nonzero vector")
    return value.normalized()


def _require_in_plane(direction: cq.Vector, normal: cq.Vector) -> None:
    if abs(direction.dot(normal)) > 1e-9:
        raise ValueError("bed X direction must lie in the contact plane")


def foundation_from_face(face: cq.Face, *, x_direction: Vector) -> cq.Plane:
    """Use a planar face from the part, with the normal pointing into it."""
    if not isinstance(face, cq.Face) or face.geomType() != "PLANE":
        raise ValueError("the foundation face must be planar")
    x_axis = _unit(x_direction, "x_direction")
    print_up = -face.normalAt()
    _require_in_plane(x_axis, print_up)
    return cq.Plane(face.Center(), xDir=x_axis, normal=print_up)


def print_location(bed: cq.Plane) -> cq.Location:
    """Map the bed origin to (0, 0, 0), its X to +X, and its normal to +Z."""
    _require_in_plane(bed.xDir, bed.zDir)
    return bed.location.inverse


def layer_boundary_at_or_above(
    height: float,
    *,
    layer_height: float = DEFAULT_LAYER_HEIGHT,
    first_layer_height: float | None = None,
) -> float:
    """Find a layer boundary at or above a height measured from the bed."""
    if first_layer_height is None:
        first_layer_height = layer_height
    _positive(layer_height=layer_height, first_layer_height=first_layer_height)
    if not isfinite(height) or height < 0:
        raise ValueError("height must be finite and nonnegative")
    if height == 0:
        return 0.0

    layers = max(0.0, (height - first_layer_height) / layer_height)
    nearest = round(layers)
    boundary = first_layer_height + nearest * layer_height
    if isclose(height, boundary, rel_tol=0, abs_tol=GEOMETRY_TOLERANCE):
        return boundary
    return first_layer_height + ceil(layers) * layer_height


def teardrop_cutter(
    *,
    start: Vector,
    axis: Vector,
    print_up: Vector,
    diameter: float,
    depth: float,
    roof_angle: float = 45.0,
    roof_flat_width: float = 0.0,
) -> cq.Solid:
    """Make a horizontal clearance cutter.

    Start at the bore center on the entry plane and extrude along axis.
    The slopes are tangent to the clearance circle. Measure roof_angle
    from print vertical in the bore section. A positive roof_flat_width
    replaces the apex with a flat above the clearance circle.
    """
    _positive(diameter=diameter, depth=depth)
    if not 0 < roof_angle < 90:
        raise ValueError("roof_angle must be between 0 and 90 degrees from vertical")
    if not isfinite(roof_flat_width) or roof_flat_width < 0:
        raise ValueError("roof_flat_width must be finite and nonnegative")

    origin = _point(start, "start")
    direction = _unit(axis, "axis")
    up = _unit(print_up, "print_up")
    if abs(direction.dot(up)) > 1e-9:
        raise ValueError("axis must be perpendicular to print_up")

    plane = cq.Plane(origin, xDir=up.cross(direction), normal=direction)
    radius = diameter / 2
    angle = radians(roof_angle)
    tangent_x = radius * cos(angle)
    tangent_y = radius * sin(angle)
    half_flat = roof_flat_width / 2
    roof_height = (radius - half_flat * cos(angle)) / sin(angle)
    if roof_height <= radius:
        raise ValueError("roof flat must stay above the clearance circle")

    profile = cq.Workplane(plane).moveTo(-tangent_x, tangent_y)
    profile = profile.threePointArc((0, -radius), (tangent_x, tangent_y))
    if half_flat:
        profile = profile.lineTo(half_flat, roof_height).lineTo(-half_flat, roof_height)
    else:
        profile = profile.lineTo(0, roof_height)
    return cq.Solid.extrudeLinear(profile.close().val(), [], direction * depth)


def counterbore_cutter(
    *,
    start: Vector,
    shank_diameter: float,
    head_diameter: float,
    head_depth: float,
    depth: float,
    layer_height: float = DEFAULT_LAYER_HEIGHT,
    first_layer_height: float | None = None,
    strategy: Literal["stepped", "membrane"] = "stepped",
) -> cq.Shape:
    """Cut a bed-facing counterbore along +Z in print coordinates.

    Diameters define the clearances. Depths start at the opening. The
    head seat must lie on a layer boundary measured from the bed at Z=0.
    By default all layers use layer_height.
    The membrane strategy leaves one full layer to remove after printing.
    """
    _positive(
        shank_diameter=shank_diameter,
        head_diameter=head_diameter,
        head_depth=head_depth,
        depth=depth,
    )
    if strategy not in ("stepped", "membrane"):
        raise ValueError("strategy must be stepped or membrane")
    if head_diameter <= shank_diameter:
        raise ValueError("head diameter must exceed the shank diameter")

    origin = _point(start, "start")
    seat_height = origin.z + head_depth
    aligned_height = layer_boundary_at_or_above(
        seat_height, first_layer_height=first_layer_height, layer_height=layer_height
    )
    if aligned_height == 0 or not isclose(
        seat_height, aligned_height, rel_tol=0, abs_tol=GEOMETRY_TOLERANCE
    ):
        raise ValueError("head seat must align with a print layer boundary")

    transition_depth = head_depth + layer_height * (2 if strategy == "stepped" else 1)
    if depth <= transition_depth:
        raise ValueError("depth must leave room for the shank above the bridge layers")

    head_radius, shank_radius = head_diameter / 2, shank_diameter / 2
    head = cq.Solid.makeCylinder(head_radius, head_depth)
    if strategy == "membrane":
        shank = cq.Solid.makeCylinder(
            shank_radius, depth - transition_depth, (0, 0, transition_depth)
        )
        return cq.Compound.makeCompound([head, shank]).translate(origin)

    if head_diameter <= sqrt(2) * shank_diameter:
        raise ValueError("the stepped square must fit inside the head recess")

    round_limit = cq.Solid.makeCylinder(head_radius, layer_height, (0, 0, head_depth))
    slot = cq.Solid.makeBox(
        head_diameter,
        shank_diameter,
        layer_height,
        (-head_radius, -shank_radius, head_depth),
    ).intersect(round_limit)
    square = cq.Solid.makeBox(
        shank_diameter,
        shank_diameter,
        2 * layer_height,
        (-shank_radius, -shank_radius, head_depth),
    )
    shank = cq.Solid.makeCylinder(shank_radius, depth)
    return head.fuse(slot, square, shank).clean().translate(origin)


def relieved_pocket_cutter(
    entry: cq.Plane,
    *,
    width: float,
    length: float,
    depth: float,
    relief_radius: float,
) -> cq.Shape:
    """Cut a centered rectangle with a small circular cut at each corner.

    The entry normal points into the part. Width and length include the
    intended fit clearance. The straight locating flats retain those dimensions.
    """
    _positive(width=width, length=length, depth=depth, relief_radius=relief_radius)
    if 2 * relief_radius >= min(width, length):
        raise ValueError("corner relief must leave a straight flat on each wall")

    half_width, half_length = width / 2, length / 2
    rectangle = cq.Solid.makeBox(width, length, depth, (-half_width, -half_length, 0))
    corners = [
        cq.Solid.makeCylinder(relief_radius, depth, (x, y, 0))
        for x in (-half_width, half_width)
        for y in (-half_length, half_length)
    ]
    return rectangle.fuse(*corners).clean().moved(entry.location)


def seam_relief_bore_cutter(
    entry: cq.Plane,
    *,
    diameter: float,
    depth: float,
    relief_depth: float,
) -> cq.Shape:
    """Cut a round bore with a shallow point in entry +X for the seam.

    Measure relief_depth beyond the nominal radius. Both sides of the
    point are tangent to the bore. The entry normal points into the part.
    """
    _positive(diameter=diameter, depth=depth, relief_depth=relief_depth)
    radius = diameter / 2
    tip_x = radius + relief_depth
    tangent_x = radius * (radius / tip_x)
    tangent_y = sqrt((radius - tangent_x) * (radius + tangent_x))
    profile = (
        cq.Workplane(entry)
        .moveTo(tangent_x, tangent_y)
        .threePointArc((-radius, 0), (tangent_x, -tangent_y))
        .lineTo(tip_x, 0)
        .close()
    )
    return cq.Solid.extrudeLinear(profile.val(), [], entry.zDir * depth)


def zip_tie_channel_cutter(
    surface: cq.Plane,
    *,
    width: float,
    thickness: float,
    bridge_radius: float,
) -> cq.Shape:
    """Cut a half-ring passage below a planar surface.

    The normal points into the part. The tie width runs in surface X and
    the two mouths are on opposite sides of the bridge in surface Y.
    Width and thickness include clearance for the tie.
    """
    _positive(width=width, thickness=thickness, bridge_radius=bridge_radius)
    outer_radius = bridge_radius + thickness
    start = (-width / 2, 0, 0)
    outer = cq.Solid.makeCylinder(outer_radius, width, start, (1, 0, 0))
    inner = cq.Solid.makeCylinder(bridge_radius, width, start, (1, 0, 0))
    below_surface = cq.Solid.makeBox(
        width, 2 * outer_radius, outer_radius, (-width / 2, -outer_radius, 0)
    )
    return outer.cut(inner).intersect(below_surface).clean().moved(surface.location)


def ribbed_screw_bore_cutter(
    entry: cq.Plane,
    *,
    clearance_diameter: float,
    rib_tip_diameter: float,
    depth: float,
    lead_in_depth: float,
    rib_diameter: float | None = None,
    rib_count: int = 3,
) -> cq.Shape:
    """Cut a screw pilot bore that leaves round ribs and a tapered entrance.

    The normal points into the part. Rib tips lie on rib_tip_diameter.
    By default, rib_diameter is 40% of clearance_diameter as a starting
    size. Supply the tip diameter and any rib override for the screw.
    """
    if rib_diameter is None:
        rib_diameter = DEFAULT_RIB_DIAMETER_RATIO * clearance_diameter
    _positive(
        clearance_diameter=clearance_diameter,
        rib_tip_diameter=rib_tip_diameter,
        rib_diameter=rib_diameter,
        depth=depth,
        lead_in_depth=lead_in_depth,
    )
    if not isinstance(rib_count, int) or rib_count < 3:
        raise ValueError("rib_count must be an integer of at least 3")
    if lead_in_depth >= depth:
        raise ValueError("lead-in must be shallower than the bore")

    clearance_radius, tip_radius = clearance_diameter / 2, rib_tip_diameter / 2
    rib_radius = rib_diameter / 2
    center_radius = tip_radius + rib_radius
    if not tip_radius < clearance_radius < center_radius + rib_radius:
        raise ValueError("each rib must project into the bore and connect to its wall")
    if rib_diameter >= 2 * center_radius * sin(pi / rib_count):
        raise ValueError("adjacent ribs must have space between them")

    angles = [2 * pi * index / rib_count for index in range(rib_count)]
    ribs = [
        cq.Solid.makeCylinder(
            rib_radius,
            depth,
            (center_radius * cos(angle), center_radius * sin(angle), 0),
        )
        for angle in angles
    ]
    bore = cq.Solid.makeCylinder(clearance_radius, depth)
    lead_in = cq.Solid.makeCone(clearance_radius, tip_radius, lead_in_depth)
    return bore.cut(*ribs).fuse(lead_in).clean().moved(entry.location)
