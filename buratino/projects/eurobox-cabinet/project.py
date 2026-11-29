"""An open cabinet with Euroboxes that slide on wooden planks."""

from cabineteer.project import CabinetProject

from buratino.box_storage import BoxBay, box_storage_cabinet

variables = {
    "preview_finish": "osb",
    "assumptions": [
        "Box sizes are nominal. Measure the widest rim, handle or lid.",
        "The planks are modeled. Their supports and fixings still need a design.",
    ],
}
calculated = {}

cabinet, layout = box_storage_cabinet(
    "eurobox-cabinet",
    height=900,
    body_depth=500,
    bays=(
        BoxBay.from_openings(
            "small", width=305, heights=(215, 185, 135, None), plank_depth=420
        ),
        BoxBay.from_boxes("large", width=600, depth=400, heights=(220, 200, 170)),
    ),
    worktop_material="gray MDF",
    worktop_color="#858585",
)

project = CabinetProject(
    name="eurobox-cabinet",
    space_cabinets=(cabinet,),
    layout=layout,
)
