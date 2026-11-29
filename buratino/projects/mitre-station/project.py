"""Layout study for a HiKOKI C8FSHGWAZ mitre station. Dimensions are in mm."""

from cabineteer.layout import Row
from cabineteer.project import CabinetProject

from buratino.box_storage import BoxBay, box_storage_cabinet

PANEL = 18
PLINTH_HEIGHT = 70
TOE_RECESS = 60
BOX_SIDE_CLEARANCE = 5
WORKTOP_HEIGHT = 950
WORKTOP_THICKNESS = 18
SAW_DECK_DROP = 100
CABINET_BODY_DEPTH = 500
SAW_WIDTH = 528
OSB = "18 mm OSB"
PLANK = "18 mm birch plywood"
WORKTOP = "18 mm gray MDF"

SMALL_BOX_WIDTH, SMALL_BOX_DEPTH = 300, 400
LARGE_BOX_WIDTH, LARGE_BOX_DEPTH = 600, 400
SHALLOW_BOX_STACK = (170, 120, 120, 120, 120)
TALL_BOX_STACK = (220, 170, 170, 120)
LIDDED_BOX_STACK = (185, 185, 170, 120)
LARGE_BOX_HEIGHTS = (200, 170, 170)

variables = {
    "preview_finish": "osb",
    "observations": [
        "The station has three separate base units and a HiKOKI C8FSHGWAZ saw bay.",
        "Each 500 mm cabinet body has a separate 18 mm applied back.",
        "Small boxes face 400 mm wide on the left and 300 mm wide on the right.",
        "The three large boxes face 600 mm wide under the saw.",
    ],
    "assumptions": [
        "The drawing uses nominal box dimensions. Check the widest rims and handles.",
        "Each bay has a top plank of the same size as its box planks.",
        "The gray MDF worktops are separate plates above the cabinet tops.",
        "The finished worktop height is 950 mm. Check comfort at the saw handle.",
        "The model uses a provisional 100 mm drop to the saw deck.",
        "The saw slides forward on fixed rails. Confirm the feet and hose fit.",
        "Measure from the saw base to its table to set the deck drop.",
        "The lowest planks sit directly on the toe-kick frames.",
        "Shelf supports, saw mounting and cabinet anchoring need construction details.",
    ],
}
calculated = {
    "finished_wing_height_mm": WORKTOP_HEIGHT,
    "finished_saw_deck_height_mm": WORKTOP_HEIGHT - SAW_DECK_DROP,
}

cabinet_options = {
    "body_depth": CABINET_BODY_DEPTH,
    "panel_thickness": PANEL,
    "back_thickness": PANEL,
    "plank_thickness": PANEL,
    "side_clearance": BOX_SIDE_CLEARANCE,
    "plinth_height": PLINTH_HEIGHT,
    "toe_recess": TOE_RECESS,
    "worktop_thickness": WORKTOP_THICKNESS,
    "carcass_material": OSB,
    "plank_material": PLANK,
    "worktop_material": WORKTOP,
    "worktop_color": "#858585",
}

left, left_unit = box_storage_cabinet(
    "left-box-cabinet",
    unit_name="left",
    height=WORKTOP_HEIGHT,
    bays=tuple(
        BoxBay.from_boxes(
            f"small-{index}",
            width=SMALL_BOX_DEPTH,
            depth=SMALL_BOX_WIDTH,
            heights=SHALLOW_BOX_STACK,
        )
        for index in (1, 2)
    ),
    **cabinet_options,
)
right, right_unit = box_storage_cabinet(
    "right-box-cabinet",
    unit_name="right",
    height=WORKTOP_HEIGHT,
    bays=tuple(
        BoxBay.from_boxes(
            f"small-{index}",
            width=SMALL_BOX_WIDTH,
            depth=SMALL_BOX_DEPTH,
            heights=heights,
        )
        for index, heights in enumerate(
            (TALL_BOX_STACK, TALL_BOX_STACK, LIDDED_BOX_STACK), start=1
        )
    ),
    **cabinet_options,
)
saw, saw_unit = box_storage_cabinet(
    "saw-cabinet",
    unit_name="saw",
    height=WORKTOP_HEIGHT - SAW_DECK_DROP,
    bays=(
        BoxBay.from_boxes(
            "large",
            width=LARGE_BOX_WIDTH,
            depth=LARGE_BOX_DEPTH,
            heights=LARGE_BOX_HEIGHTS,
            vertical_clearance=50,
        ),
    ),
    **cabinet_options,
)
calculated["nominal_saw_side_clearance_mm"] = (saw.carcass.width - SAW_WIDTH) / 2

project = CabinetProject(
    name="mitre-station",
    space_cabinets=(left, saw, right),
    layout=Row(
        "station",
        (left_unit, saw_unit, right_unit),
        depth_alignment="front",
    ),
)
