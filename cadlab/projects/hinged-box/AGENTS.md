<!-- soma:folder -->
# CAD Lab Viewer

CAD Lab Viewer manages this section between the two `soma:folder` markers.

The CadQuery entry point is `model.py`. CAD Lab Viewer shows the model from this folder.
## Project layout

| Path | Purpose |
|---|---|
| `model.py` | Entry point. Builds the model and registers every part. Small models live only here |
| `parts/` | Optional. Move parts into modules here when `model.py` gets long, import them from `model.py` |
| `inputs/` | Files the user brought (STEP, images, PDF). Never modify them, load them from `model.py`. Read PDFs with `pdfplumber` (text, lines and coordinates, `page.to_image()` for a picture) |
| `parameters.json` | Values the user set in the app's Parameters panel (rule 7). Written by the app |
| `output/model.step` | Main result with all parts, written by `soma build`. Never write it yourself |
| `exports/` | Single-part exports written by `soma export` |
| `drawings/` | Optional. Technical drawings in Python (`soma.drawing`), one file per drawing or set of sheets. `soma drawing build` writes PDF and DXF to `output/drawings/`, all sheets together to `output/drawings.pdf`. The skill for technical drawings explains them |
| `renders/` | Pictures written by `soma render`. These are separate from model archives |
| `.soma/` | App data (viewer cache, build status, feedback images, skills, drawing pictures). Do not edit. Use the skill sources listed below and open files in `.soma/feedback/` when the user points you to them |

## Rules for model.py

1. `from soma import add_part, param, import_step, import_assembly`
2. **Register every part**: `add_part("Name", workplane_or_shape)`. Unregistered geometry is invisible in the viewer and missing from exports.
3. Names are unique. Umlauts are fine, they are shown as written.
4. Group related parts with `group`: `add_part("Screw front", screw, group="Housing/Screws")` (nested with `/`). Groups show up in the part tree of the app and as sub-assemblies in `output/model.step`.
5. Mark a part the user brought (for example a circuit board) with `role="reference"`: it is shown semi-transparent and skipped by `soma export --all`. Cut clearances around it, but do not export it.
6. Units are millimetres, Z is up, the front faces −Y (the front view looks from −Y), X points right. Put dimensions in named constants at the top of `model.py` so the user can ask for changes ("make the wall 3 mm"). Once parts live in `parts/`, the constants go to `parts/params.py`, and `model.py` and the part modules import them from there.
7. **Parameters for the user**: make the values the user would want to change themselves with `param()`: `BORE = param(38.0, "Cylinder bore", min=30, max=42, step=0.5, unit="mm", group="Crank train")`. They appear in the app's Parameters panel, where the user changes them without you. Good parameters are main dimensions, counts, options and positions (`CRANK = param(0, "Crank angle", min=0, max=360, unit="deg")`), usually 3 to 15 per model. Helper and derived values stay plain constants. Choose `min` and `max` so that the model builds and makes sense over the whole range. The default decides the field: `param(18, ...)` whole numbers, `param(True, ...)` a switch, `param("M3", ..., options=["M3", "M4"])` a choice. The user's values are kept in `parameters.json` and take the place of the defaults in the code, `soma build` lists them ("set by the user in the app"). So the number in the code is not always the one in the model. Do not edit `parameters.json` unless the user asks. If the user asks you for a new value of a parameter they set in the panel, change the default in the code and remove its entry from `parameters.json`, so that the code's value applies again.
8. Load user files with `import_step("inputs/board.step")`: this merges the whole file into one shape. If the file has several parts or sub-assemblies, keep them with `asm = import_assembly("inputs/board.step")` and `add_part("Board", asm, role="reference")`: every body becomes its own part with its name and color, the sub-assemblies become groups under "Board". Move an assembly with `asm.loc = cq.Location((x, y, z))`. STEP files often have their origin in a corner: check the bounding box and move the part deliberately.
9. Prefer simple, readable CadQuery. Check that operations produced solids. Do not use `show_object` or `cq_editor`.

## Commands

Run these commands from the project folder. Open the viewer on this project to make a still render.

| Command | Purpose |
|---|---|
| `soma build` | Runs `model.py`, writes `output/model.step` and the viewer cache. **Run it after every change and read the result.** On errors it prints the file, line and message |
| `soma export <Part> --format stl --detail fine` | Exports one part (formats: step, stl, 3mf, amf, brep, iges, obj, vrml, glb, gltf, dxf, svg) |
| `soma export --all --format step` | Exports all parts except references |
| `soma export <Part> --format glb --detail coarse` | Mesh formats (stl, 3mf, amf, obj, glb, gltf) take `--units mm\|cm\|m\|in`, `--up z\|y`, `--detail coarse\|normal\|fine` or `--tolerance <mm>`. Default: glb/gltf in m with Y up (game engines, Blender), the others in mm with Z up |
| `soma render` | Saves a picture of the current model to `renders/view-iso.png` (`--view top` or a direction `--view=1,-2,1`, `--hide`/`--only` parts or groups, `--fit` parts, `--zoom 2`, `--size 1280x800`, `--out`). **Open the picture and look at it** to check your work, also inside: hide what is in the way. Needs the app with this model open, it renders with the app's viewer |
| `soma drawing build`, `soma drawing info "Name"` | Technical drawings from `drawings/` as PDF, DXF and a picture to check. Details in the skill for technical drawings |

If `soma build` fails, fix the error before doing anything else. Keep the model buildable at all times.

## Environment

Use the CAD Lab wrapper for projects in CAD Lab. For a direct call, use the project's Python in `.soma/env` with `-m soma` or `-m pip`. A build records extra packages in `.soma/requirements.txt`. The viewer can initialize the project environment when it opens the folder.

## Feedback from the user

Read all pending comments with `soma review list` when the user says they reviewed the model. The project log is `.soma/feedback/review.jsonl`. Each comment has an ID and a reference to the selected part, face, drawing item or other viewer context. References from an earlier build can require comparison with the current model. Open any PNG referenced by a markup comment.

After you address and verify a comment, record it by ID with `soma review address <id>`. Leave other comments pending. Keep the earlier notes in the log.

<!-- soma:skills -->
## Skills

Run each CAD Lab command from the repository root. Replace `<project-folder>` with this project's path.

### Always follow

The user switched these rule sets on for this model. **Read each skill before you change the model and follow it.**
They take precedence over your general habits, but not over explicit wishes of the user. If a rule cannot be met, say so.

- `cadlab/bin/cadlab skill design-workflow --project <project-folder>`: Design workflow
- `cadlab/bin/cadlab skill cadquery --project <project-folder>`: Clean CadQuery modeling
- `cadlab/bin/cadlab skill parametric --project <project-folder>`: Parametric models
- `cadlab/bin/cadlab skill standard-parts --project <project-folder>`: Standard parts

### Read when relevant

These rule sets are available, but not switched on for every change. **Read one as soon as the conversation turns to
its topic** (for example the user wants the part 3D printed), not all of them up front. Follow it while the topic applies.

- `cadlab/bin/cadlab skill cadquery-scripts --project <project-folder>`: CadQuery scripts. Read when `soma build` reports "Compatibility mode", the model came from an existing CadQuery script, the code calls show_object() or ocp_vscode, or a file contains a "soma-compat" block.
- `cadlab/bin/cadlab skill shell-environment --project <project-folder>`: Shell environment. Read when `soma` or `pip` is unavailable, or files appear with incorrect characters in PowerShell.
- `cadlab/bin/cadlab skill 3d-printing --project <project-folder>`: 3D printing (FDM). Read when the parts will be 3D printed on a filament printer (FDM).
- `cadlab/bin/cadlab skill tolerances --project <project-folder>`: Tolerances and fits. Read when parts must fit together: clearances, holes for screws, sliding or press fits.
- `cadlab/bin/cadlab skill joints --project <project-folder>`: Joints and fasteners. Read when parts are joined: screws, snap fits, hinges, pins, magnets or glue.
- `cadlab/bin/cadlab skill strength --project <project-folder>`: Strength and stiffness. Read when a part carries load or must be stiff, strong or light.
- `cadlab/bin/cadlab skill assemblies --project <project-folder>`: Assemblies and motion. Read when several parts are assembled or move against each other.
- `cadlab/bin/cadlab skill drawings --project <project-folder>`: Technical drawings. Read when the user wants a technical drawing, a manufacturing or assembly drawing, a PDF or DXF with dimensions, or a parts list.
<!-- /soma:skills -->
<!-- /soma:folder -->
