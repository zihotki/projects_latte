# Design for filament printing

Use the shared SOMA `3d-printing` and `tolerances` skills with the intended
print profile. Keep the dimensions that affect the model in its parameters
or existing project notes.

## Apply the guidance in CAD Lab

1. Define a print foundation for each printable part. Identify the surfaces
   and dimensions that control fit and function.
2. Complete the base model and check it in assembly where applicable. Add
   the print details the part needs, then apply chamfers and other edge
   finishing as the last modeling operations.
3. Inspect the finished solid in SOMA in print orientation and, where
   applicable, in assembly. Use sections to check the edges and features
   that changed. After a base geometry or orientation change, check those
   features again on the rebuilt solid.

## Set the layer height

Set the model's `LAYER_HEIGHT` parameter to the intended profile.
Use 0.20 mm as the default and use the same height for all layers.
Use the layer height for bridge and membrane thickness, first-layer
chamfers, and other details that rely on a specific number of layers.
Keep the required fit and working dimensions. Use
`layer_boundary_at_or_above` to start a layer-controlled cut at or above
its required height, such as the minimum depth of a screw-head recess.

## Define the print foundation

- Choose a broad, stable contact face where possible. Consider load direction
  and which faces need a clean finish. This face defines the part's print
  foundation. If the part stands on several pads, use their common contact
  plane. In print orientation, the foundation is at Z=0 and +Z points into
  the part.
- Define a foundation for every printable body, including parts that you
  model together. Keep the assembly placement for checking fit. Apply
  each part's own transform for its print view and export. For example,
  a plate can print on its broad face while a fence in the same project
  prints on its angled face.
- Define the plane in model code from a stable face selector or a datum.
  Set the origin on the contact plane and choose an X direction in that
  plane. The example selects its planar −Y face with `faces("<Y")`, puts the
  origin at that face's center, and reverses the outward normal to get print
  +Z. Use a selector that identifies the intended face as dimensions change.
  [Example model](projects/fdm-example/model.py)
- Keep support away from surfaces that locate, slide, or guide other parts.
  Split a part when a simpler orientation improves the finish or reduces
  support. Where possible, keep the main tensile loads in the plane of the
  layers. Determine where the split parts will locate and how the fasteners
  can be reached in assembly. A stepped joint can help locate split parts
  when the joint is clear of the working surfaces.

## Holes and recesses

Choose a hole profile from the bore axis relative to the part's print
foundation. Put critical round bores along print Z where the part
orientation allows it.

- **Teardrop hole.** For a round clearance hole with an axis parallel to the
  bed, keep the center and required circular opening. Add two tangent slopes
  that meet above the hole in print +Z. Start with slopes at 45° from vertical
  and adjust for the print profile. Check how much material remains above the
  point. Use the round profile for bushings, pin seats, and other features
  that need full circular contact.
- **Short roof bridge.** End the slopes at a short flat to lower the roof.
  Keep the flat above the clearance circle by enough to allow for sag.
  Use a flat width within the bridge limit for the print profile. The
  example uses a 1 mm flat. Apply the same roof to the head recess of a
  horizontal counterbore if that recess needs support. If the part must
  print either way up, model a roof on each side of the clearance circle.
- **House-shaped opening.** If the opening also needs space at its sides
  or floor, use vertical walls and a flat floor under a sloped roof.
  Set the dimensions from the required clearance and print profile.
- **Sloped pocket roof.** For a long rectangular recess, consider a peaked
  cross-section that runs along the recess. The sides support each
  new layer as the roof closes. Keep the peaks and slopes outside the
  workpiece and tool clearance.
- **Printed pilot for a precision bore.** If a bore needs finishing to size,
  model an undersized bore on its final axis. Reserve enough material around
  it to keep solid perimeters after drilling or reaming.
- **Seam relief.** For a printed bore with an axis normal to the bed, use a
  round profile by default. Where the intended contact allows it, a shallow
  point outside the working diameter can give the seam a place to form.
  Connect both sides tangent to the bore so the tip is the only corner.
  Size the relief for the perimeter width. Seam placement depends on how
  the slicer generates the perimeter.

## One-layer bridges

- **Stepped counterbore.** When the head recess opens toward the bed, end
  the round recess at the head seat. In the next layer, leave a slot as wide
  as the shank clearance. In the layer above, leave a centered square of
  the same width. The first pair of bridges gives the perpendicular pair
  an anchor. Start the round through-hole above the square. Keep the square
  inside the recess outline and check that the screw head bears on both
  remaining flats at the seat. Align the seat with a layer boundary
  measured from the foundation. At a 4.40 mm seat and a 0.20 mm layer
  height, the slot runs from 4.40 to 4.60 mm, the square from 4.60 to
  4.80 mm, and the round bore continues above it.
- **Sacrificial membrane.** If the opening is accessible after printing,
  bridge across it with one full layer before starting the hole above.
  The membrane supports the new perimeter. Remove the membrane after
  printing. Check that the full span is suitable for the profile.
- **Irregular opening.** Bridge first between the nearest solid supports.
  Use those bridges as anchors for later spans. Keep each span within the
  profile's allowance and keep the new material clear of the required
  opening. Thicken a lower bridge if it needs to carry a larger span.
- Set bridge and overhang limits from the intended print profile.
  Protolabs uses 5 mm as a reference for visible sag. Hydra Research uses
  spans under 10 mm as a starting point for unsupported bridges. Material,
  cooling, and layer height affect both limits. Shorten the span where
  sag would interfere with a bore or affect its finish.

## Corners and mating edges

- Use a 45° chamfer on exposed bed-facing edges where the first layer can
  spread. Start with a chamfer two layers high, or 0.40 mm at the default
  layer height. Use a separate lead-in where a part slides into a seat.
  Preserve the working flat beyond the chamfer.
- Check the outline in print orientation. Break exposed 90° corners that
  run through the layers. Use continuous edge breaks around free corners.
  Preserve the working flats and specified clearance of mating features.
  Round broad footprint corners where this can reduce lifting. If a bottom
  edge needs a rounded appearance, keep a chamfer at the bed and blend
  the upper edge of the chamfer.
- Round accessible outline corners in the plane of the layers. Use a fillet
  at loaded internal transitions where it preserves wall thickness and can
  print without support. Check that radii leave the locating faces, stops,
  contact pads, and tool clearances intact.
- If a square tab stops short at the rounded inside corners of its pocket,
  cut a small circular or triangular recess at each interfering corner.
  Keep the straight locating faces at their specified clearance and check
  the material left around each relief.

## Walls and marks

- Size walls for the intended number of extrusion lines. The line width is
  profile-specific. Add material or a fillet where clamps, screws, or inserts
  transfer load. Keep broad walls reasonably uniform to reduce uneven
  shrinkage.
- Brace a loaded screw boss with ribs or gussets that connect it to the main
  body. Use a rounded transition where the orientation permits it. For a wall
  that turns a corner, concentric inner and outer fillets keep its thickness
  uniform.
- Give recessed marks enough width for the selected nozzle and enough depth
  for several layers when engraved on a flat top face. On a vertical wall,
  taper the recess with build height so each layer closes it a little. Keep
  marks clear of surfaces that guide or locate other parts.
- A V-groove opens toward the marked surface and removes less material than
  a rectangular groove of the same width and depth. The narrow bottom can
  print shallower than the CAD section. Check the mark in its intended build
  orientation.

## Fits and fastening

- Dimension fits from working faces. Give moving parts and holes clearance
  based on the mating hardware, print orientation, and material. State
  whether a clearance is per side or across the full diameter.
- For a screw that forms its own thread, put ribs along the bore and
  taper them at the entrance. Set the diameter between the rib tips
  for the screw. The helper starts with a rib diameter of 40% of the
  clearance bore diameter. Use `rib_diameter` to set a different size.
  Orient the bore along print +Z where possible. Use these ribs for
  joints that rarely come apart.
- Use the insert maker's bore diameter and depth for a heat-set insert.
  In a blind hole, leave room for the screw tip when fully tightened.
  A screw that bottoms out can push the insert out.
- For an intended one-time interference fit, consider small crush ribs
  inside a clearance pocket. The ribs deform as the part goes in. For
  repeatable alignment, use fixed locating faces and let the screws clamp
  the parts against them.
- For a cantilever snap catch, run the arm along the layers and round its
  root where the geometry permits it. Give the arm room to spring back as
  the hook engages.
- For a joint that needs regular disassembly, a side-entry nut pocket gives
  access to replace the nut. Keep the nut from rotating and check the tool
  path and the flat seat under the screw head.
- For a built-in zip-tie channel, run an arched passage below the surface
  and leave both ends open. Size it for the tie width and thickness, with
  room to feed the tie around the bend. Orient the part so the print can
  bridge across the channel.

## CAD Lab checks

- In the print view, check bed contact, plate bounds with any brim, and
  the corners and edges across which layers stack. In assembly, check fit
  and access. For parametric parts, also check the parameter limits that
  can change the feature.

## Design choices and CadQuery helpers

| Design choice | Reusable geometry |
| --- | --- |
| Choose the bed face for strength, stability, and surface finish. | Use `foundation_from_face` with the selected face and an in-plane X direction, or use a `cq.Plane` for coplanar pads. Apply `print_location` to place each part at Z=0. |
| Choose a bore profile based on what contacts it. | Use `teardrop_cutter` for a sideways clearance bore with a pointed or flat roof. Use `seam_relief_bore_cutter` to add a shallow tangent point to a round bore where a seam would interfere. |
| Choose how to bridge a head recess that opens toward the bed. | Use `counterbore_cutter` in print coordinates. Choose `stepped` to keep the shank bore open or `membrane` to leave one removable layer. The head seat must be on a layer boundary. |
| Clear a tab's corners while controlling its fit at the flats. | Use `relieved_pocket_cutter`. Give the pocket width and length with their nominal fit clearances. |
| Select hardware and how it enters the part. | Use `zip_tie_channel_cutter` for an arched tie passage and `ribbed_screw_bore_cutter` for a bore in which the screw forms its own thread. Supply the hardware and material dimensions. |
| Choose where to split parts, how to locate them, and how to carry the load. | Model these features in the part. Apply native CadQuery chamfers and fillets to selected edges as the last modeling operations. |

Import the operations you need from `soma.fdm` in the local SOMA fork.
Standalone CadQuery exports include the helpers when the model uses them.
The cutter functions return the volume to subtract. For helpers that take
an entry or surface plane, point its normal into the material.

Open the [FDM example](projects/fdm-example/model.py) in SOMA:

```sh
./cadlab/bin/cadlab run --project cadlab/projects/fdm-example
```

The teardrop block uses its assembly −Y face as its foundation. The mounting
block uses its assembly −Z face. Section the two bores that open toward the
bed to see the difference between the stepped counterbore and the membrane.
In the mounting block, the four corner cuts leave the pocket's locating
flats in place.

Run the geometry checks for this example with
`./cadlab/bin/cadlab python cadlab/projects/fdm-example/checks/validate.py`.

## Sources

- Bed edges, marks, and bridge limits. [Hydra Research FFF design rules](https://www.hydraresearch3d.com/design-rules)
- Orientation, splitting, precision bores, and bridge sag. [Protolabs Network FDM design guide](https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/)
- Seam relief, membrane bridges, crush ribs, and fastening. [Rahix’s design guide](https://blog.rahix.de/design-for-3d-printing/)
- Hole profiles, ribbed bores, tie channels, and vertical edge fillets. [FreeCAD FusedFilamentDesign](https://github.com/Rahix/FusedFilamentDesign#features)
- Teardrop geometry that keeps the round bearing surface. [Cadkit hole cutters](https://github.com/gustebeast/cadkit#layout)
- One-layer bridge sequence. [Maker’s Muse demonstration](https://www.youtube.com/watch?v=KBuWcT8XkhA), [Pantheon’s counterbore guide](https://pantheondesign.atlassian.net/wiki/spaces/docs/pages/676069672)
- Staged bridges for irregular openings. [Nophead’s captured-nut example](https://hydraraptor.blogspot.com/2014/03/buried-nuts-and-hanging-holes.html)
- Corner relief for rectangular fits. [University of Florida fit guide](https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/)
- Walls and load direction. [Stratasys FDM design guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf?v=490918)
- Cantilever snap catches. [UPV desktop FFF toolkit](https://riunet.upv.es/server/api/core/bitstreams/fd6d29e0-7684-40aa-b21a-95523c341561/content)
- Heat-set inserts. [CNC Kitchen’s insert guide](https://www.cnckitchen.com/blog/tips-and-tricks-for-heat-set-inserts)
