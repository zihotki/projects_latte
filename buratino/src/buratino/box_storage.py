"""Build Space cabinets for boxes that slide on wooden planks."""

from dataclasses import dataclass

from cabineteer.layout import CabinetRef, Frame, Stack, Worktop
from cabineteer.spaces import (
    Carcass,
    Divider,
    Fixed,
    Fr,
    Space,
    SpaceCabinetDefinition,
    Split,
)


@dataclass(frozen=True)
class BoxBay:
    """One bay for sliding boxes. Use box sizes or clear opening sizes in mm."""

    name: str
    width: int
    heights: tuple[int | None, ...]
    box_depth: int | None = None
    plank_depth: int | None = None
    vertical_clearance: int = 15
    top_clearance: int | None = None

    @classmethod
    def from_boxes(
        cls,
        name: str,
        *,
        width: int,
        depth: int,
        heights: tuple[int, ...],
        vertical_clearance: int = 15,
        top_clearance: int | None = None,
    ) -> "BoxBay":
        """Size the bay from box dimensions and add the specified clearances."""
        return cls(
            name,
            width,
            heights,
            box_depth=depth,
            vertical_clearance=vertical_clearance,
            top_clearance=top_clearance,
        )

    @classmethod
    def from_openings(
        cls,
        name: str,
        *,
        width: int,
        heights: tuple[int | None, ...],
        plank_depth: int | None = None,
    ) -> "BoxBay":
        """Set clear opening dimensions. One None height uses the space left."""
        return cls(name, width, heights, plank_depth=plank_depth)


def _box_openings(bay, label, body_height, plank_thickness):
    heights = bay.heights
    if (
        not heights
        or min(bay.width, bay.box_depth) <= 0
        or any(height is None or height <= 0 for height in heights)
    ):
        raise ValueError(f"{label}: enter positive dimensions for at least one box")
    vertical_clearance = bay.vertical_clearance
    top_clearance = (
        vertical_clearance if bay.top_clearance is None else bay.top_clearance
    )
    if min(vertical_clearance, top_clearance) < 0:
        raise ValueError(f"{label}: vertical clearances must be nonnegative")

    count = len(heights)
    required_height = (
        sum(heights)
        + (count + 1) * plank_thickness
        + (count - 1) * vertical_clearance
        + top_clearance
    )
    if required_height > body_height:
        raise ValueError(
            f"{label}: needs {required_height} mm inside the cabinet, "
            f"but only {body_height} mm is available"
        )
    return [
        Space(
            f"box-{index}-{height}",
            Fr(1) if index == count else Fixed(height + vertical_clearance),
        )
        for index, height in enumerate(heights, start=1)
    ]


def _clear_openings(bay, label, body_height, plank_thickness):
    heights = bay.heights
    fixed = [height for height in heights if height is not None]
    flexible = len(heights) - len(fixed)
    if not heights or any(height <= 0 for height in fixed):
        raise ValueError(f"{label}: enter positive opening heights or use None")
    if flexible > 1:
        raise ValueError(f"{label}: use None for at most one flexible opening")
    stock_height = (len(heights) + 1) * plank_thickness
    spare_height = body_height - stock_height - sum(fixed)
    if spare_height < flexible:
        raise ValueError(
            f"{label}: openings and planks need at least "
            f"{body_height - spare_height + flexible} mm, "
            f"but only {body_height} mm is available"
        )
    if not flexible and spare_height:
        raise ValueError(
            f"{label}: {spare_height} mm remains. Increase an opening or set it to None"
        )
    return [
        Space(f"opening-{index}", Fr(1) if height is None else Fixed(height))
        for index, height in enumerate(heights, start=1)
    ]


def box_storage_cabinet(
    name: str,
    *,
    bays: tuple[BoxBay, ...],
    height: int,
    body_depth: int,
    panel_thickness: int = 18,
    back_thickness: int = 18,
    plank_thickness: int = 18,
    side_clearance: int = 5,
    plank_depth_allowance: int = 20,
    plinth_height: int = 70,
    toe_recess: int = 60,
    worktop_thickness: int = 18,
    carcass_material: str = "osb",
    plank_material: str = "plywood",
    worktop_material: str = "mdf",
    worktop_color: str | None = None,
    unit_name: str | None = None,
) -> tuple[SpaceCabinetDefinition, Stack]:
    """Return a cabinet definition and its placement in a Space project.

    Height includes the plinth and worktop. Body depth excludes the applied back.
    Set the plinth height or worktop thickness to zero to omit that part.
    Use BoxBay.from_openings for clear openings. One None height in a bay takes
    the remaining space after the other openings and planks.
    """
    if not bays:
        raise ValueError(f"{name}: add at least one bay")
    if (
        min(
            side_clearance,
            plank_depth_allowance,
            plinth_height,
            toe_recess,
            worktop_thickness,
        )
        < 0
    ):
        raise ValueError(
            f"{name}: clearances and optional dimensions must be nonnegative"
        )

    body_height = height - plinth_height - worktop_thickness
    depth = body_depth + back_thickness
    columns = []
    for bay in bays:
        label = f"{name}/{bay.name}"
        if bay.box_depth is None:
            width = bay.width
            plank_depth = body_depth if bay.plank_depth is None else bay.plank_depth
            openings = _clear_openings(bay, label, body_height, plank_thickness)
        else:
            width = bay.width + side_clearance
            plank_depth = bay.box_depth + plank_depth_allowance
            openings = _box_openings(bay, label, body_height, plank_thickness)
        if not 0 < plank_depth <= body_depth:
            raise ValueError(
                f"{label}: plank depth must be greater than 0 and at most "
                f"{body_depth} mm"
            )

        rows = []
        for index, opening in enumerate(openings, start=1):
            rows.extend(
                (
                    Divider(
                        f"plank-{index}",
                        thickness=plank_thickness,
                        role="adjustable",
                        material=plank_material,
                        recess=0,
                        depth=plank_depth,
                    ),
                    opening,
                )
            )
        rows.append(
            Divider(
                "top-plank",
                thickness=plank_thickness,
                material=plank_material,
                depth=plank_depth,
            )
        )
        columns.append(
            Space(bay.name, Fixed(width), split=Split("height", tuple(rows)))
        )

    width = (
        sum(column.size.mm for column in columns) + (len(columns) + 1) * panel_thickness
    )
    children = [columns[0]]
    for index, column in enumerate(columns[1:], start=1):
        children.extend(
            (
                Divider(
                    f"partition-{index}",
                    thickness=panel_thickness,
                    material=carcass_material,
                ),
                column,
            )
        )
    definition = SpaceCabinetDefinition(
        name,
        Carcass(
            width=width,
            height=body_height,
            depth=depth,
            side_thickness=panel_thickness,
            bottom_thickness=0,
            top_thickness=0,
            back_thickness=back_thickness,
            material=carcass_material,
            back_material=carcass_material,
        ),
        Space("storage", split=Split("width", tuple(children))),
    )
    layout = [CabinetRef("body", definition.name)]
    if plinth_height:
        layout.insert(
            0,
            Frame(
                "plinth",
                width,
                depth - toe_recess,
                plinth_height,
                panel_thickness,
                carcass_material,
            ),
        )
    if worktop_thickness:
        layout.append(
            Worktop(
                "worktop",
                width,
                depth,
                worktop_thickness,
                material=worktop_material,
                preview_color=worktop_color,
            )
        )
    return definition, Stack(unit_name or name, tuple(layout), depth_alignment="back")
