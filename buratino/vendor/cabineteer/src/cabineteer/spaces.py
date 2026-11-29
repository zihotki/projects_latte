"""Rectangular clear-space resolution and CAD-independent physical part plans.

Coordinates are millimetres, with X left-to-right, Y front-to-back, and Z up.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from itertools import combinations
import math
from typing import Any, Literal

from .cabinet import CabinetConfig, back_capture_geometry, carcass_panel
from .drawer import DEFAULT_VERTICAL_GAP, DrawerConfig, drawer_recipe
from .door import DoorConfig
from .hardware import OverlayType, get_slide
from .joinery import DominoJoinery, DrawerJoineryStyle, component_domino_rows, validate_domino_joinery
from .space_parts import box_part


from .allocation import Fixed, Fr, Natural, allocate_tracks


@dataclass(frozen=True)
class DrawerBox:
    name: str
    bottom_clearance: float
    height: float | str = "fit"
    top_clearance: float | None = None
    slide_key: str = "blum_tandem_550h"
    side_thickness: float = 15
    front_back_thickness: float = 15
    bottom_thickness: float | None = None
    bottom_dado_depth: float = 6
    bottom_dado_inset: float | None = None
    front_gap: float = 2
    joinery_style: str = "butt"
    material: str = "baltic_birch"
    bottom_material: str = "baltic_birch"
    depth: float | None = None
    corner_joinery: DominoJoinery | None = None
    runner_relief_depth: float = 0


@dataclass(frozen=True)
class Divider:
    name: str
    thickness: float = 18
    role: str = "structural"
    material: str = "baltic_birch"
    recess: float | None = None
    depth: float | None = None
    joinery: DominoJoinery | None | Literal["inherit"] = "inherit"


@dataclass(frozen=True)
class Split:
    axis: str
    children: tuple[Space | Divider, ...] | list[Space | Divider]
    allowance_edge: str | None = None


@dataclass(frozen=True)
class Space:
    name: str
    size: Fixed | Fr | None = None
    split: Split | None = None
    content: DrawerBox | AssemblyRef | None = None


@dataclass(frozen=True)
class Door:
    name: str
    covers: str
    hinge_key: str = "blum_clip_top_blumotion_110_full"
    thickness: float = 18
    material: str = "finished_wood"
    hinge_side: str = "right"


@dataclass(frozen=True)
class AppliedDrawerFront:
    name: str
    covers: str
    attached_to: str
    thickness: float = 18
    material: str = "finished_wood"
    top_reveal: float | None = None


@dataclass(frozen=True)
class AppliedFaceboard:
    name: str
    covers: str
    thickness: float = 18
    material: str = "finished_wood"
    boundary_gap: float | None = None


@dataclass(frozen=True)
class Insets:
    left: int = 0
    right: int = 0
    front: int = 0
    back: int = 0
    bottom: int = 0
    top: int = 0


@dataclass(frozen=True)
class AssemblyRef:
    name: str
    module: str
    insets: Insets = field(default_factory=Insets)


@dataclass(frozen=True)
class AssemblyModule:
    name: str
    root: Any
    size_x: Fixed | Fr | Natural = field(default_factory=Natural)
    size_y: Fixed | Fr | Natural = field(default_factory=Natural)
    size_z: Fixed | Fr | Natural = field(default_factory=Natural)
    fronts: tuple[Door | AppliedDrawerFront | AppliedFaceboard, ...] = ()


@dataclass(frozen=True)
class SpaceCabinetDefinition:
    name: str
    carcass: Carcass
    root: Space
    fronts: tuple[Door | AppliedDrawerFront | AppliedFaceboard, ...] = ()


@dataclass(frozen=True)
class Carcass:
    width: float
    height: float
    depth: float
    side_thickness: float = 18
    bottom_thickness: float = 18
    top_thickness: float = 18
    back_thickness: float = 6
    material: str = "baltic_birch"
    back_material: str = "plywood"
    door_gap: float = 2
    drawer_front_gap: float = 2
    outer_reveal: float = 2
    joinery: DominoJoinery | None = None
    back_height: float | None = None
    horizontal_panels_full_width: bool = False


@dataclass(frozen=True)
class PhysicalPartPlan:
    parts: list[dict[str, Any]]
    contacts: list[dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True)
class ResolvedModel:
    spaces: list[dict[str, Any]]
    dividers: list[dict[str, Any]]
    allowances: list[dict[str, Any]]
    contents: list[dict[str, Any]]
    fronts: list[dict[str, Any]]
    part_plan: PhysicalPartPlan
    inputs: dict[str, Any]
    placements: list[dict[str, Any]] = field(default_factory=list)
    allocations: list[dict[str, Any]] = field(default_factory=list)
    structural_bounds: Any = None
    occupied_bounds: Any = None
    diagnostics: list[dict[str, Any]] = field(default_factory=list)
    plan_version: int = 1

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ResolvedModel:
        data = dict(data)
        data["part_plan"] = PhysicalPartPlan(**data["part_plan"])
        return cls(**data)


def _number(value: float, label: str, *, zero: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or (value < 0 if zero else value <= 0):
        raise ValueError(f"{label}: expected a {'nonnegative' if zero else 'positive'} finite number")
    return value


def _integer(value: float, label: str, *, zero: bool = False) -> int:
    value = _number(value, label, zero=zero)
    rounded = round(value)
    if not math.isclose(value, rounded, rel_tol=0, abs_tol=1e-9):
        raise ValueError(f"{label}: incompatible fractional millimetre value {value:g}")
    return rounded


def _name(name: str, path: str) -> None:
    if not isinstance(name, str) or not name or "/" in name or name in (".", ".."):
        raise ValueError(f"{path}: invalid name {name!r}")


def _input(value: Any) -> Any:
    if hasattr(value, "__dataclass_fields__"):
        return {"type": type(value).__name__, **{k: _input(getattr(value, k)) for k in value.__dataclass_fields__}}
    if isinstance(value, (list, tuple)):
        return [_input(v) for v in value]
    return value


def resolve_model(carcass: Carcass, root: Space, fronts: tuple[Door | AppliedDrawerFront | AppliedFaceboard, ...] | list[Door | AppliedDrawerFront | AppliedFaceboard] = (), *, _bare: bool = False, _defer_joinery: bool = False) -> ResolvedModel:
    """Resolve an applied-back, butt carcass and its rectangular clear spaces."""
    for k in ("width", "height", "depth", "side_thickness", "back_thickness"):
        _number(getattr(carcass, k), f"carcass.{k}")
    bottom_thickness = _number(carcass.bottom_thickness, "carcass.bottom_thickness", zero=True)
    top_thickness = _number(carcass.top_thickness, "carcass.top_thickness", zero=True)
    bottom_id = "/carcass/bottom" if bottom_thickness else None
    top_id = "/carcass/top" if top_thickness else None
    if carcass.back_height is not None:
        _number(carcass.back_height, "carcass.back_height")
        if carcass.back_height < carcass.height:
            raise ValueError("carcass.back_height cannot be less than carcass.height")
    if not isinstance(carcass.horizontal_panels_full_width, bool):
        raise ValueError("carcass.horizontal_panels_full_width must be a boolean")
    for key in ("door_gap", "drawer_front_gap", "outer_reveal"):
        _number(getattr(carcass, key), f"carcass.{key}", zero=True)
    validate_domino_joinery(carcass.joinery, "carcass.joinery")
    cfg = CabinetConfig(width=carcass.width, height=carcass.height, depth=carcass.depth,
                        side_thickness=carcass.side_thickness, bottom_thickness=carcass.bottom_thickness,
                        top_thickness=carcass.top_thickness, back_thickness=carcass.back_thickness,
                        back_capture="overlay")
    volume = (carcass.width, carcass.depth, carcass.height) if _bare else (cfg.interior_width, cfg.interior_depth, cfg.interior_height)
    dims = tuple(_integer(v, f"root {a}") for a, v in zip(("width", "depth", "height"), volume))
    spaces, dividers, allowances, contents, faces, parts = [], [], [], [], [], []
    active: set[int] = set()
    contacts: list[dict[str, Any]] = []
    contact_keys: set[tuple[str, str, str]] = set()
    part_ids: set[str] = set()

    def contact(a: str | None, b: str | None, kind: str, recipe=None) -> None:
        if a is None or b is None or a == b:
            return
        a, b = sorted((a, b))
        key = (a, b, kind)
        if key not in contact_keys:
            contact_keys.add(key)
            record = dict(part_a=a, part_b=b, type=kind)
            if recipe is not None:
                record["joinery"] = _input(recipe)
            contacts.append(record)

    def part(id: str, kind: str, origin: tuple, size: tuple, material: str, thickness: float, thickness_axis: int, **extra: Any) -> None:
        if id in part_ids:
            raise ValueError(f"duplicate part ID {id}: choose different space or part names")
        part_ids.add(id)
        if any(v <= 0 for v in size):
            raise ValueError(f"{id}: invalid part dimensions {size}")
        parts.append(box_part(id, kind, size, origin, material, thickness, thickness_axis, **extra))

    if not _bare:
        # Existing panel dimension helpers are the source of butt carcass stock.
        side = carcass_panel(cfg, "side")
        top = carcass_panel(cfg, "top")
        back = back_capture_geometry(cfg)
        full_width = carcass.horizontal_panels_full_width
        side_z = carcass.bottom_thickness if full_width else 0
        side_height = cfg.interior_height if full_width else carcass.height
        panel_x = 0 if full_width else carcass.side_thickness
        panel_width = carcass.width if full_width else top.length
        part("/carcass/side_left", "carcass", (0,0,side_z), (carcass.side_thickness,side.width,side_height), carcass.material, carcass.side_thickness, 0, report_member="side_left")
        part("/carcass/side_right", "carcass", (carcass.width-carcass.side_thickness,0,side_z), (carcass.side_thickness,side.width,side_height), carcass.material, carcass.side_thickness, 0, report_member="side_right")
        if bottom_id:
            bottom = carcass_panel(cfg, "bottom")
            part(bottom_id, "carcass", (panel_x,0,0), (panel_width,bottom.width,bottom_thickness), carcass.material, bottom_thickness, 2, report_member="bottom")
        if top_id:
            part(top_id, "carcass", (panel_x,0,carcass.height-top_thickness), (panel_width,top.width,top_thickness), carcass.material, top_thickness, 2, report_member="top")
        part("/carcass/back", "carcass", (0,carcass.depth-carcass.back_thickness,0), (back.width,carcass.back_thickness,carcass.back_height or back.height), carcass.back_material, carcass.back_thickness, 1, report_member="back")

        sides = ("/carcass/side_left", "/carcass/side_right")
        horizontal = (bottom_id, top_id)
        for member in (*sides, *horizontal):
            contact("/carcass/back", member, "butt")
        for side_id in sides:
            for panel_id in horizontal:
                contact(side_id, panel_id, "butt", carcass.joinery)

    def visit(space: Space, path: str, origin: tuple, size: tuple, boundaries: dict[str, str | None]) -> None:
        if id(space) in active:
            raise ValueError(f"{path}: cyclic space tree")
        active.add(id(space))
        spaces.append(dict(id=path, origin=list(origin), size=list(size), boundaries=dict(boundaries)))
        if space.split and space.content:
            raise ValueError(f"{path}: a space cannot contain both a split and content")
        if isinstance(space.content, AssemblyRef):
            _name(space.content.name, path)
            contents.append(dict(id=path + "/" + space.content.name, space=path, origin=list(origin), size=list(size), boundaries=dict(boundaries), assembly_ref=_input(space.content)))
        elif space.content:
            box = space.content
            validate_domino_joinery(box.corner_joinery, path + ".corner_joinery")
            if box.corner_joinery is not None and box.joinery_style != "butt":
                raise ValueError(f"{path}: corner_joinery requires butt drawer geometry")
            _name(box.name, path)
            cid = path + "/" + box.name
            bottom_clear = _number(box.bottom_clearance, cid + " bottom clearance", zero=True)
            top_clear = _number(box.top_clearance, cid + " top clearance", zero=True) if box.top_clearance is not None else (DEFAULT_VERTICAL_GAP if box.height == "fit" else 0)
            height = size[2] - bottom_clear - top_clear if box.height == "fit" else _number(box.height, cid + " height")
            if height <= 0 or height + bottom_clear + top_clear > size[2]:
                raise ValueError(f"{cid}: drawer box does not fit its allocated space")
            for key in ("side_thickness", "front_back_thickness", "bottom_dado_depth"):
                _number(getattr(box, key), cid + " " + key)
            for key in ("front_gap", "bottom_dado_inset", "runner_relief_depth"):
                if getattr(box, key) is not None:
                    _number(getattr(box, key), cid + " " + key, zero=True)
            if box.bottom_thickness is not None:
                _number(box.bottom_thickness, cid + " bottom_thickness")
            try:
                d = DrawerConfig(opening_width=size[0], opening_height=size[2], opening_depth=size[1], slide_key=box.slide_key, box_depth_override=box.depth,
                    side_thickness=box.side_thickness, front_back_thickness=box.front_back_thickness, bottom_thickness=box.bottom_thickness,
                    bottom_dado_depth=box.bottom_dado_depth, bottom_dado_inset=box.bottom_dado_inset, front_gap=box.front_gap,
                    runner_relief_depth=box.runner_relief_depth,
                    vertical_gap=size[2] - height - get_slide(box.slide_key).min_bottom_clearance,
                    use_standard_height=False, applied_face=False, joinery_style=DrawerJoineryStyle(box.joinery_style))
                if bottom_clear < d.slide.min_bottom_clearance or d.box_width <= 2*d.side_thickness or d.box_depth > size[1] or d.box_depth <= 2*d.front_back_thickness or d.bottom_dado_depth <= 0 or d.bottom_dado_depth > min(d.side_thickness, d.front_back_thickness) or d.bottom_dado_inset + d.bottom_thickness > height:
                    raise ValueError("drawer recipe does not fit")
                box_origin = (origin[0]+d.side_gap, origin[1]+d.front_gap, origin[2]+bottom_clear)
                box_size = (d.box_width, d.box_depth, height)
                if any(start < low or start + length > low + span for start, length, low, span in zip(box_origin, box_size, origin, size)):
                    raise ValueError("drawer box extends outside its allocated space")
                for panel in drawer_recipe(d, cid + "/"):
                    name = panel["id"].rsplit("/", 1)[-1]
                    p = tuple(a+b for a,b in zip(box_origin, panel["transform"]["translation"]))
                    stock = panel["stock"]
                    part(panel["id"], panel["kind"], p, stock["dimensions"], box.bottom_material if name == "bottom" else box.material, stock["thickness"], stock["thickness_axis"], owner=cid, motion_group=cid, report_member={"side_L": "side_left", "side_R": "side_right", "sub_front": "front", "back": "back", "bottom": "bottom"}[name])
                    parts[-1]["operations"] = panel["operations"]
                for wall in ("side_L", "side_R", "sub_front", "back"):
                    contact(cid + "/bottom", cid + "/" + wall, "bottom_groove")
                for side_name in ("side_L", "side_R"):
                    for end_name in ("sub_front", "back"):
                        contact(cid + "/" + side_name, cid + "/" + end_name, "drawer_corner", box.corner_joinery)
                contents.append(dict(id=cid, space=path, origin=list(box_origin), size=[d.box_width,d.box_depth,height], bottom_clearance=bottom_clear, top_clearance=top_clear, slide_key=box.slide_key, runner_travel_mm=d.slide.travel_mm))
            except (ValueError, KeyError, TypeError) as exc:
                raise ValueError(f"{cid}: {exc}") from exc
        if space.split:
            split = space.split
            if split.axis not in ("width", "height"):
                raise ValueError(f"{path}: invalid split axis {split.axis!r}")
            axis = 0 if split.axis == "width" else 2
            edges = ("left", "right") if axis == 0 else ("bottom", "top")
            edge = split.allowance_edge or edges[1]
            if edge not in edges:
                raise ValueError(f"{path}: invalid allowance edge {edge!r}")
            children = split.children
            if not any(isinstance(child, Space) for child in children):
                raise ValueError(f"{path}: split must contain a space")
            if axis == 0 and not all(isinstance(child, Space) for child in (children[0], children[-1])):
                raise ValueError(f"{path}: a width split must start and end with a space")
            names = set()
            fixed = 0
            weighted = []
            for i, child in enumerate(children):
                if not isinstance(child, (Space, Divider)):
                    raise ValueError(f"{path}: invalid split child")
                _name(child.name, path)
                if child.name in names:
                    raise ValueError(f"{path}: duplicate child name {child.name!r}")
                names.add(child.name)
                if isinstance(child, Divider):
                    if (i and not isinstance(children[i-1], Space)) or (
                        i + 1 < len(children) and not isinstance(children[i+1], Space)
                    ):
                        raise ValueError(f"{path}/{child.name}: divider cannot touch another divider")
                    fixed += _integer(child.thickness, path + "/" + child.name + " thickness")
                elif isinstance(child.size, Fixed):
                    fixed += _integer(child.size.mm, path + "/" + child.name + " size")
                elif isinstance(child.size, Fr):
                    if isinstance(child.size.weight, bool) or not isinstance(child.size.weight, int) or child.size.weight <= 0:
                        raise ValueError(f"{path}/{child.name}: fr weight must be a positive integer")
                    weighted.append(child)
                else:
                    raise ValueError(f"{path}/{child.name}: split child needs Fixed or Fr size")
            tracks = [child.size for child in children if isinstance(child, Space)]
            reserved = sum(child.thickness for child in children if isinstance(child, Divider))
            try:
                result = allocate_tracks(size[axis], tracks, reserved)
            except ValueError as exc:
                raise ValueError(f"{path}: split overfills or has invalid tracks: {exc}") from exc
            slack = result.slack
            if not weighted and slack:
                raise ValueError(f"{path}: split has {slack:g} mm unallocated; add a flexible space")
            allocation = {id(child): length for child, length in zip(
                (child for child in children if isinstance(child, Space)), result.lengths)}
            cursor = origin[axis] + (slack if edge == edges[0] else 0)
            if slack:
                ao = list(origin); ao[axis] = origin[axis] if edge == edges[0] else origin[axis]+size[axis]-slack
                az = list(size); az[axis] = slack
                allowances.append(dict(owner=path, edge=edge, origin=ao, size=az))
            for index, child in enumerate(children):
                length = _integer(child.thickness, path) if isinstance(child, Divider) else (_integer(child.size.mm, path) if isinstance(child.size, Fixed) else allocation[id(child)])
                co = list(origin); co[axis] = cursor
                cs = list(size); cs[axis] = length
                child_path = path + "/" + child.name
                if isinstance(child, Divider):
                    if child.role not in ("structural", "adjustable") or (child.role == "adjustable" and axis != 2):
                        raise ValueError(f"{child_path}: adjustable dividers must be horizontal")
                    recess = child.recess if child.recess is not None else (3 if child.role == "adjustable" else 0)
                    _number(recess, child_path + " recess", zero=True)
                    if recess >= cs[1]: raise ValueError(f"{child_path}: recess exceeds depth")
                    available_depth = cs[1] - recess
                    depth = available_depth if child.depth is None else _number(child.depth, child_path + " depth")
                    if depth > available_depth: raise ValueError(f"{child_path}: divider depth exceeds available space")
                    co[1] += recess; cs[1] = depth
                    validate_domino_joinery(child.joinery, child_path + ".joinery", inherit=True)
                    recipe = carcass.joinery if child.joinery == "inherit" else child.joinery
                    if child.role != "structural":
                        if isinstance(child.joinery, DominoJoinery):
                            raise ValueError(f"{child_path}: adjustable divider cannot have fixed joinery")
                        recipe = None
                    dividers.append(dict(id=child_path, owner=path, axis=split.axis, role=child.role, origin=co, size=cs, recess=recess))
                    part(child_path, "divider", tuple(co), tuple(cs), child.material, length, axis, owner=path, role=child.role, report_member="shelf" if axis == 2 else "divider")
                    # The panel spans the parent in the perpendicular direction.
                    ends = ("bottom", "top") if axis == 0 else ("left", "right")
                    for boundary in ends:
                        contact(child_path, boundaries[boundary], "butt", recipe if boundaries[boundary] and boundaries[boundary].startswith("/carcass/") else None)
                    if depth == available_depth:
                        contact(child_path, boundaries["back"], "butt")
                else:
                    cb = dict(boundaries)
                    low, high = (("left", "right") if axis == 0 else ("bottom", "top"))
                    before = children[index-1] if index else None
                    after = children[index+1] if index+1 < len(children) else None
                    cb[low] = (path + "/" + before.name if isinstance(before, Divider) else boundaries[low] if before is None and not (slack and edge == edges[0]) else None)
                    cb[high] = (path + "/" + after.name if isinstance(after, Divider) else boundaries[high] if after is None and not (slack and edge == edges[1]) else None)
                    visit(child, child_path, tuple(co), tuple(cs), cb)
                cursor += length
        active.remove(id(space))

    _name(root.name, "root")
    if root.size is not None: raise ValueError("root: size comes from carcass")
    visit(root, "/"+root.name, (0,0,0) if _bare else (carcass.side_thickness,0,bottom_thickness), dims,
          dict(left=None, right=None, bottom=None, top=None, back=None) if _bare else dict(left="/carcass/side_left", right="/carcass/side_right", bottom=bottom_id, top=top_id, back="/carcass/back"))
    def reference(ref: str, records: list[dict], kind: str) -> dict:
        matches = [r for r in records if r["id"] == ref or (not ref.startswith("/") and r["id"].rsplit("/",1)[-1] == ref)]
        if len(matches) != 1:
            raise ValueError(f"{kind} reference {ref!r} is {'ambiguous' if matches else 'unknown'}")
        return matches[0]

    from .front_boundaries import resolve_front_boundaries

    selected = []
    seen = set()
    for front in fronts:
        _name(front.name, "front")
        if front.name in seen: raise ValueError(f"front: duplicate name {front.name!r}")
        seen.add(front.name)
        if not isinstance(front, (Door, AppliedDrawerFront, AppliedFaceboard)):
            raise ValueError("invalid front")
        _number(front.thickness, f"front/{front.name} thickness")
        if isinstance(front, Door) and front.hinge_side not in ("left", "right"):
            raise ValueError(f"front/{front.name}: invalid hinge side")
        if isinstance(front, AppliedFaceboard) and front.boundary_gap is not None:
            _number(front.boundary_gap, f"front/{front.name} boundary gap", zero=True)
        if isinstance(front, AppliedDrawerFront) and front.top_reveal is not None:
            _number(front.top_reveal, f"front/{front.name} top reveal", zero=True)
        region = reference(front.covers, spaces, "coverage")
        attachment = None
        if isinstance(front, AppliedDrawerFront):
            attachment = reference(front.attached_to, contents, "drawer attachment")
            if not (attachment["space"] == region["id"] or attachment["space"].startswith(region["id"] + "/")):
                raise ValueError(f"front/{front.name}: attachment is outside coverage {region['id']}")
        x, y, z = region["origin"]
        w, depth, h = region["size"]
        coverage = [x, x+w, z, z+h]
        for idx, edge in enumerate(("left", "right", "bottom", "top")):
            owner = region["boundaries"][edge]
            if owner and owner.startswith("/carcass/"):
                coverage[idx] = (0, carcass.width, 0, carcass.height)[idx]
            elif owner:
                divider = next(d for d in dividers if d["id"] == owner)
                axis = 0 if idx < 2 else 2
                coverage[idx] = divider["origin"][axis] + divider["size"][axis] / 2
            else:
                # Follow adjoining allowances toward an inherited exterior
                # boundary. An allowance against a virtual or divider edge
                # remains owned by its parent, not by this child.
                axis = 0 if idx < 2 else 2
                coordinate = coverage[idx]
                for allowance in reversed(allowances):
                    owner_path = allowance["owner"]
                    if not region["id"].startswith(owner_path + "/") or allowance["edge"] != edge:
                        continue
                    low = allowance["origin"][axis]
                    high = low + allowance["size"][axis]
                    inside = high if idx in (0, 2) else low
                    if abs(inside - coordinate) >= 1e-8:
                        continue
                    coordinate = low if idx in (0, 2) else high
                    owner_space = next(s for s in spaces if s["id"] == owner_path)
                    boundary = owner_space["boundaries"][edge]
                    exterior = (0, carcass.width, 0, carcass.height)[idx]
                    if (boundary and boundary.startswith("/carcass/")) or (
                        _bare and boundary is None and abs(coordinate - exterior) < 1e-8
                    ):
                        coverage[idx] = exterior
                        break
                    if boundary:
                        break
        kind = "door" if isinstance(front, Door) else "drawer_front" if isinstance(front, AppliedDrawerFront) else "applied_faceboard"
        inset = isinstance(front, Door) and DoorConfig(opening_width=w, opening_height=h, hinge_key=front.hinge_key, door_thickness=front.thickness).hinge.overlay_type == OverlayType.INSET
        fid = "/front/" + front.name
        candidate = dict(id=fid, coverage=coverage, plane=0, kind=kind, reveal=carcass.outer_reveal,
                         door_gap=carcass.door_gap, drawer_front_gap=carcass.drawer_front_gap,
                         top_reveal=getattr(front, "top_reveal", None),
                         boundary_gap=getattr(front, "boundary_gap", None), instance="cabinet")
        selected.append((front, region, attachment, inset, candidate))
    boundaries = resolve_front_boundaries([candidate for _, _, _, inset, candidate in selected if not inset])
    for front, region, attachment, inset, candidate in selected:
        x, y, z = region["origin"]; w, depth, h = region["size"]
        if inset:
            door = DoorConfig(opening_width=w, opening_height=h, hinge_key=front.hinge_key, door_thickness=front.thickness)
            bounds = (x+door.gap_side, x+w-door.gap_side, z+door.gap_bottom, z+h-door.gap_top)
        else:
            bounds = boundaries[candidate["id"]]
        fid = candidate["id"]
        pos = (bounds[0], -front.thickness, bounds[2]); sz = (bounds[1]-bounds[0], front.thickness, bounds[3]-bounds[2])
        motion = attachment["id"] if attachment else (fid if isinstance(front, Door) else None)
        extra = dict(owner=region["id"], motion_group=motion, attached_to=attachment["id"] if attachment else None)
        if isinstance(front, Door): extra["hinge_side"] = front.hinge_side
        part(fid, candidate["kind"], pos, sz, front.material, front.thickness, 1, **extra)
        faces.append(dict(id=fid, covers=region["id"], attached_to=attachment["id"] if attachment else None, motion_group=motion, origin=list(pos), size=list(sz), hinge_side=getattr(front, "hinge_side", None), hinge_key=getattr(front, "hinge_key", None), coverage=candidate["coverage"], boundary_policy=candidate, inset=inset))
    front_parts = [p for p in parts if p["id"] in {face["id"] for face in faces}]
    for left, right in combinations(front_parts, 2):
        if all(min(left["bounds"][1][i], right["bounds"][1][i]) - max(left["bounds"][0][i], right["bounds"][0][i]) > 1e-6 for i in range(3)):
            raise ValueError(f"overlapping closed fronts: {left['id']} and {right['id']}")
    if not _defer_joinery:
        from .operations import resolve_operations
        by_id = {part["id"]: part for part in parts}
        for operation in resolve_operations(parts, (), component_domino_rows(parts, contacts)):
            by_id[operation["part_id"]]["operations"].append(operation)
    return ResolvedModel(spaces, dividers, allowances, contents, faces, PhysicalPartPlan(parts, contacts), dict(carcass=_input(carcass), root=_input(root), fronts=_input(fronts)))
