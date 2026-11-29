from types import SimpleNamespace

import pytest

pytest.importorskip('cadquery')

from cabineteer.layout import CabinetRef, Frame, Row, Stack, Worktop, layout_from_dict, layout_to_dict
from cabineteer.space_adapter import materialize_model, validate_model
from cabineteer.space_assembly import resolve_space_assembly
from cabineteer.spaces import AppliedFaceboard, Carcass, Divider, Door, Fixed, Fr, Space, SpaceCabinetDefinition, Split


def test_two_cabinets_and_frame_materialize_from_plan():
    left = SpaceCabinetDefinition('left', Carcass(Fr(), 720, 560), Space('inside'), (Door('door', 'inside', hinge_side='left'),))
    right_root = Space('inside', split=Split('height', (Space('lower', Fr()), Space('upper', Fr()))))
    right = SpaceCabinetDefinition('right', Carcass(Fr(), 720, 560), right_root, (Door('door', 'upper', hinge_side='right'), AppliedFaceboard('board', 'lower')))
    row = Row('row', (CabinetRef('a', 'left'), CabinetRef('b', 'right')), size_x=Fixed(1440))
    stack = Stack('stack', (row, Frame('frame', 1440, 560, 100, 30)))
    project = SimpleNamespace(layout=stack, space_model=None, space_cabinets=(left, right), space_modules=())
    plan = resolve_space_assembly(project)
    shapes = materialize_model(plan)
    assert set(shapes) == {part['id'] for part in plan.part_plan.parts}
    assert validate_model(plan, shapes=shapes) == {'status': 'passed', 'diagnostics': []}


def test_inset_cabinet_top_with_separate_worktop():
    body = SpaceCabinetDefinition(
        'body',
        Carcass(641, 800, 500, bottom_thickness=0, top_thickness=0, back_thickness=18),
        Space('storage', split=Split('height', (
            Divider('bottom-plank', depth=420, material='plywood'),
            Space('box', Fr()),
            Divider('top-plank', depth=420, material='plywood'),
        ))),
    )
    plinth = Frame('base', 641, 440, 70, 18)
    worktop = Worktop('worktop', 641, 500, 18, material='gray MDF', preview_color='#858585')
    stack = Stack('unit', (plinth, CabinetRef('cabinet', 'body'), worktop))
    assert layout_from_dict(layout_to_dict(stack)) == stack
    project = SimpleNamespace(
        layout=stack,
        space_model=None, space_cabinets=(body,), space_modules=(),
    )
    plan = resolve_space_assembly(project)
    parts = {part['id']: part for part in plan.part_plan.parts}
    assert '/unit/cabinet/carcass/bottom' not in parts
    assert plan.spaces[0]['boundaries']['bottom'] is None
    assert plan.spaces[1]['boundaries']['bottom'] == '/unit/cabinet/storage/bottom-plank'
    assert plan.spaces[1]['boundaries']['top'] == '/unit/cabinet/storage/top-plank'
    assert plan.spaces[0]['origin'][2] == 70
    assert parts['/unit/cabinet/storage/bottom-plank']['bounds'] == [[18, 0, 70], [623, 420, 88]]
    assert parts['/unit/base/front']['bounds'][1][2] == 70
    assert parts['/unit/cabinet/carcass/side_left']['bounds'][1][2] == 870
    assert parts['/unit/cabinet/storage/top-plank']['bounds'] == [[18, 0, 852], [623, 420, 870]]
    assert parts['/unit/worktop']['bounds'] == [[0, 0, 870], [641, 500, 888]]
    assert parts['/unit/worktop']['material'] == 'gray MDF'
    assert parts['/unit/worktop']['preview_color'] == '#858585'
    assert validate_model(plan, shapes=materialize_model(plan)) == {
        'status': 'passed', 'diagnostics': [],
    }
