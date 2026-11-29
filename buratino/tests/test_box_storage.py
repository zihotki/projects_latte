import pytest
from cabineteer.project import CabinetProject

from buratino.box_storage import BoxBay, box_storage_cabinet
from buratino.preview import catalog_projects
from buratino.project import load_project


def test_catalog_example_has_the_box_openings_and_separate_worktop(root):
    assert "eurobox-cabinet" in {entry["name"] for entry in catalog_projects(root)}
    inputs = load_project(root / "projects/eurobox-cabinet")
    plan = inputs.native_project.resolved_space_assembly()
    bays = {p["id"].rsplit("/", 1)[-1]: p for p in plan.spaces}
    assert bays["small"]["size"] == [305, 500, 812]
    assert bays["large"]["size"] == [605, 500, 812]
    assert [bays[f"opening-{i}"]["size"][2] for i in range(1, 5)] == [
        215,
        185,
        135,
        187,
    ]
    assert bays["box-1-220"]["size"][2] == 235

    parts = {p["id"].removeprefix("/eurobox-cabinet/"): p for p in plan.part_plan.parts}
    for bay, width in (("small", 305), ("large", 605)):
        upper = parts[f"body/storage/{bay}/top-plank"]
        lower = parts[f"body/storage/{bay}/plank-1"]
        assert upper["size"] == lower["size"] == [width, 420, 18]
        assert lower["origin"][2] == parts["plinth/front"]["bounds"][1][2] == 70
        assert upper["bounds"][1][2] == parts["worktop"]["origin"][2] == 882
    assert parts["body/carcass/back"]["origin"][1] == 500
    assert parts["worktop"]["size"] == [964, 518, 18]


def test_box_storage_preserves_minimum_clearance_above_the_top_box():
    with pytest.raises(ValueError, match=r"cabinet/bay: needs 336 mm.*only 330 mm"):
        box_storage_cabinet(
            "cabinet",
            height=330,
            body_depth=420,
            plinth_height=0,
            worktop_thickness=0,
            bays=(
                BoxBay.from_boxes(
                    "bay", width=300, depth=400, heights=(120, 120), top_clearance=27
                ),
            ),
        )


def test_two_bays_can_share_a_grid_of_fixed_openings():
    heights = (120, 180)
    body, layout = box_storage_cabinet(
        "cabinet",
        height=354,
        body_depth=400,
        plinth_height=0,
        worktop_thickness=0,
        bays=(
            BoxBay.from_openings("left", width=305, heights=heights),
            BoxBay.from_openings("right", width=405, heights=heights),
        ),
    )
    plan = CabinetProject(
        "cabinet", space_cabinets=(body,), layout=layout
    ).resolved_space_assembly()

    rows = {
        s["id"].split("/storage/")[1]: s for s in plan.spaces if "/opening-" in s["id"]
    }
    for index, height in enumerate(heights, start=1):
        left, right = rows[f"left/opening-{index}"], rows[f"right/opening-{index}"]
        assert left["size"] == [305, 400, height]
        assert right["size"] == [405, 400, height]
        assert left["origin"][2] == right["origin"][2]


@pytest.mark.parametrize(
    ("heights", "error"),
    [
        ((None, None), "at most one flexible opening"),
        ((120, 120), "14 mm remains"),
        ((150, 150), "need at least 354 mm"),
    ],
)
def test_open_bay_rejects_an_ambiguous_or_invalid_height_budget(heights, error):
    with pytest.raises(ValueError, match=error):
        box_storage_cabinet(
            "cabinet",
            height=308,
            body_depth=400,
            plinth_height=0,
            worktop_thickness=0,
            bays=(BoxBay.from_openings("bay", width=305, heights=heights),),
        )
