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
  [UltiMaker FDM design guide](https://ultimaker.com/learn/design-for-fff-3d-printing-maximize-your-success/)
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
  [Prusa modeling guide](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135),
  [Forerunner 3DP FDM guide, sectioning and joints](https://forerunner3d.com/fdm-part-design-guide/)

## Holes and recesses

- **Teardrop hole.** For a round clearance hole with an axis parallel to the
  bed, keep the center and required circular opening. Add two tangent slopes
  that meet above the hole in print +Z. Start with slopes at 45° from vertical
  and adjust for the print profile. Check how much material remains above the
  point. Use the round profile for bushings, pin seats, and other features
  that need full circular contact.
  [Rahix's illustrated guide, horizontal holes](https://blog.rahix.de/design-for-3d-printing/#horizontal-holes)
- **Short roof bridge.** To remove the sharp point or lower the teardrop
  roof, end the slopes at a short flat. Keep the full clearance circle
  below the flat and leave room for sag. Use a flat width within the bridge
  limit for the print profile. The example uses a 1 mm flat.
  [Rahix's illustrated guide, horizontal holes](https://blog.rahix.de/design-for-3d-printing/#horizontal-holes)
- **Sloped pocket roof.** For a long rectangular recess, consider a peaked
  cross-section that runs along the recess. The sides support each
  new layer as the roof closes. Keep the peaks and slopes outside the
  workpiece and tool clearance.
  [print-bench support-free bracket](https://github.com/shaiss/print-bench#designing-around-supports)
- **Printed pilot for a precision bore.** If a bore needs finishing to size,
  model an undersized bore on its final axis. Reserve enough material around
  it to keep solid perimeters after drilling or reaming.
  [UPV desktop FFF toolkit, §§7.5.2 and 10.6.2](https://riunet.upv.es/server/api/core/bitstreams/fd6d29e0-7684-40aa-b21a-95523c341561/content)
- **Seam relief.** For a printed bore with an axis normal to the bed, use a
  round profile by default. Where the intended contact allows it, a shallow
  point outside the working diameter can give the seam a place to form.
  Connect both sides tangent to the bore so the tip is the only corner.
  Size the relief for the perimeter width. Seam placement depends on how
  the slicer generates the perimeter.
  [Rahix's illustrated guide, seam placement](https://blog.rahix.de/design-for-3d-printing/#seemingly-seamless)

## One-layer bridges

- **Stepped counterbore.** When the head recess opens toward the bed, end
  the round recess at the head seat. In the next layer, leave a slot as wide
  as the shank clearance. In the layer above, leave a centered square of
  the same width. The first pair of bridges gives the perpendicular pair
  an anchor. Start the round through-hole above the square. Keep the square
  inside the recess outline and check that the screw head bears on both
  remaining flats at the seat. Align the seat with a layer boundary
  measured from the foundation.
  [Maker's Muse demonstration](https://www.youtube.com/watch?v=KBuWcT8XkhA),
  [Vector 3D demonstration](https://www.youtube.com/watch?v=IVtqAn4oDDE),
  [Pantheon's layer-by-layer example](https://pantheondesign.atlassian.net/wiki/spaces/docs/pages/676069672)
- **Sacrificial membrane.** If the opening is accessible after printing,
  bridge across it with one full layer before starting the hole above.
  The membrane supports the new perimeter. Remove the membrane after
  printing. Check that the full span is suitable for the profile.
  [Rahix's illustrated membrane](https://blog.rahix.de/design-for-3d-printing/#sacrificial-layers)
- **Irregular opening.** Bridge first between the nearest solid supports.
  Use those bridges as anchors for later spans. Keep each span within the
  profile's allowance and keep the new material clear of the required
  opening. Thicken a lower bridge if it needs to carry a larger span.
  [Nophead's hexagonal example](https://hydraraptor.blogspot.com/2014/03/buried-nuts-and-hanging-holes.html),
  [OpenFlexure microscope design](https://www.np.phy.cam.ac.uk/wp-content/uploads/sites/50/2024/06/BioMedOptExpt20_OpenFlexureMicroscope.pdf)

## Corners and mating edges

- Use a 45° chamfer on exposed bed-facing edges where the first layer can
  spread. Hydra Research uses the first-layer height plus the normal layer
  height as a starting size. Use a separate lead-in where a part slides
  into a seat. Preserve the working flat beyond the chamfer.
  [Hydra Research base chamfers](https://www.hydraresearch3d.com/design-rules),
  [Prusa first-layer compensation guide](https://help.prusa3d.com/article/elephant-foot-compensation_114487)
- Check the outline in print orientation. Break exposed 90° corners that
  run through the layers. Use continuous edge breaks around free corners.
  Preserve the working flats and specified clearance of mating features.
  Round broad footprint corners where this can reduce lifting. If a bottom
  edge needs a rounded appearance, keep a chamfer at the bed and blend
  the upper edge of the chamfer.
  [Hydra Research base corners](https://www.hydraresearch3d.com/design-rules),
  [Pantheon's chamfer and fillet sequence](https://pantheondesign.atlassian.net/wiki/spaces/docs/pages/676037016/Fillets+and+Chamfers+On+the+Bottom+Face+of+Parts)
- Round accessible outline corners in the plane of the layers. Use a fillet
  at loaded internal transitions where it preserves wall thickness and can
  print without support. Check that radii leave the locating faces, stops,
  contact pads, and tool clearances intact. [Stratasys FDM design guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf?v=490918), [Prusa modeling guide](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135)
- If a square tab stops short at the rounded inside corners of its pocket,
  cut a small circular or triangular recess at each interfering corner.
  Keep the straight locating faces at their specified clearance and check
  the material left around each relief.
  [University of Florida guide to printed fits](https://makerspace.uflib.ufl.edu/services/3dprocess/recommended-software-for-3d-printing/designing-for-3d-printing-tolerances-on-the-mk4-and-xl/)

## Walls, marks, and fits

- Size walls for the intended number of extrusion lines. The line width is
  profile-specific. Add material or a fillet where clamps, screws, or inserts
  transfer load. Keep broad walls reasonably uniform to reduce uneven
  shrinkage. [Prusa layers and perimeters guide](https://help.prusa3d.com/article/layers-and-perimeters_1748), [Stratasys FDM design guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf?v=490918)
- Brace a loaded screw boss with ribs or gussets that connect it to the main
  body. Use a rounded transition where the orientation permits it. For a wall
  that turns a corner, concentric inner and outer fillets keep its thickness
  uniform.
  [Forge Labs FDM guide, part geometry](https://forgelabs.com/design-guides/fdm)
- Give recessed marks enough width for the selected nozzle and enough depth
  for several layers when engraved on a flat top face. On a vertical wall,
  taper the recess with build height so each layer closes it a little. Keep
  marks clear of surfaces that guide or locate other parts.
  [Hydra Research engraving examples](https://www.hydraresearch3d.com/design-rules)
- A V-groove opens toward the marked surface and removes less material than
  a rectangular groove of the same width and depth. The narrow bottom can
  print shallower than the CAD section. Check the mark in its intended build
  orientation. [Stratasys scribe-line study, pp. 25–26](https://www.stratasys.com/siteassets/industries-and-applications/tooling/composite-tooling/design_guide_large-fdm_for_composite_tooling_2.0.pdf#page=25)
- Dimension fits from working faces. Give moving parts and holes clearance
  based on the mating hardware, print orientation, and material. State
  whether a clearance is per side or across the full diameter.
  [Oakland University FDM fit guidance](https://www.secs.oakland.edu/~latcha/ME4999/3Dprinting.html),
  [Stratasys FDM design guide](https://www.stratasys.com/siteassets/sdm/content---website-storage/design-guides/dg_sdm_fdm_0725a.pdf?v=490918)
- Use the insert maker's bore diameter and depth for a heat-set insert.
  In a blind hole, leave room for the screw tip when fully tightened.
  A screw that bottoms out can push the insert out.
  [SPIROL insert hole design, p. 1](https://www.spirol.com/assets/files/ins-wp-how-to-design-the-proper-hole-for-heat-ultrasonic-inserts-us.pdf#page=1),
  [CNC Kitchen's insert design guide](https://www.cnckitchen.com/blog/tips-and-tricks-for-heat-set-inserts)
- For an intended one-time interference fit, consider small crush ribs
  inside a clearance pocket. The ribs deform as the part goes in. For
  repeatable alignment, use fixed locating faces and let the screws clamp
  the parts against them.
  [Rahix's guide to crush ribs](https://blog.rahix.de/design-for-3d-printing/#crush-ribs)
- For a cantilever snap catch, run the arm along the layers and round its
  root where the geometry permits it. Give the arm room to spring back as
  the hook engages.
  [Klahn et al., §1.1 and Fig. 6](https://publikationen.bibliothek.kit.edu/1000142464/142615492),
  [UPV desktop FFF toolkit, Fig. 10.29](https://riunet.upv.es/server/api/core/bitstreams/fd6d29e0-7684-40aa-b21a-95523c341561/content)
- For a joint that needs regular disassembly, a side-entry nut pocket gives
  access to replace the nut. Keep the nut from rotating and check the tool
  path and the flat seat under the screw head.
  [Berkeley Lab part interfaces](https://3dprinting.lbl.gov/3d-printing-knowledge-base/part-interfaces)

## CAD Lab checks

- Use bridge span and overhang angle as profile inputs. Protolabs warns of
  visible sag beyond 5 mm. Hydra Research gives 10 mm as a starting point
  to avoid defects or failure. Use the clearance or surface quality the
  feature needs to decide whether a bridge is suitable. Material, cooling,
  and layer settings affect the result.
  [Protolabs Network FDM guide](https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/),
  [Hydra Research bridging guide](https://www.hydraresearch3d.com/design-rules)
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

Copy [the helper module](projects/fdm-example/parts/fdm.py) to the new
project's `parts/fdm.py` and import the operations it needs. CadQuery is
its only dependency. The module travels with the project in a standalone
CadQuery export. The cutter functions return the volume to subtract. For helpers
that take an entry or surface plane, point its normal into the material.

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

The counterbore helper takes round head and shank clearances. Measure the
seat height from the part's foundation and use the layer height to align
it. Keep the layer height constant through the
bridge transitions. Check the screw-head seat and the span of each bridge.
For screw-forming ribs, set the tip diameter for the intended screw and
keep the bore along the print direction where possible. The helper uses
40% of the clearance bore diameter as a starting rib diameter. Supply
`rib_diameter` to override it for the hardware.

### FreeCAD FusedFilamentDesign reference

- **Hole Wizard** groups teardrops, flat roof bridges, stepped counterbores,
  and thread-forming ribs. The CAD Lab example shows a flat-topped teardrop
  and stepped counterbore. FreeCAD's Roof Bridge asks for the gap above the
  clearance circle to allow for sag. It can add a roof to the counterbore
  of a horizontal hole or add roofs on opposite sides for a part designed
  to print either way up. Use the part's foundation to set the roof
  direction for its intended print orientation.
  [Hole Wizard](https://github.com/Rahix/FusedFilamentDesign/blob/main/Documentation/ffDesign_HoleWizard.md),
  [Roof Bridge](https://github.com/Rahix/FusedFilamentDesign/blob/main/Documentation/ffDesign_RoofBridge.md)
- **Thread-forming ribs** run along the bore and taper in from the entrance.
  The screw forms its thread when first installed. Size the ribs for the
  actual screw and use them for joints that rarely come apart.
  [Thread Forming Ribs](https://github.com/Rahix/FusedFilamentDesign/blob/main/Documentation/ffDesign_RibThreads.md),
  [Rahix's design guide](https://blog.rahix.de/design-for-3d-printing/#rib-thread-forming)
- **Zip-tie channels** guide a tie through a built-in passage. Allow room to
  feed the tie, and orient the part so the layer lines span the small
  bridge under which the tie passes.
  [Zip Tie Channels](https://github.com/Rahix/FusedFilamentDesign/blob/main/Documentation/ffDesign_ZipTieChannels.md)
- **Auto Fillet** rounds edges that run in the print direction. In CAD Lab,
  select the edges to finish after the base geometry is complete. Check
  that the working contact surfaces still meet as designed.
  [Auto Fillet](https://github.com/Rahix/FusedFilamentDesign/blob/main/Documentation/ffDesign_AutoFillet.md)

### Cadkit reference

- `teardrop_hole` and `house_hole` take a bore axis and a print-up direction.
  Their optional flat roof makes a short bridge. The house profile adds
  clearance at the sides and floor. The fit adjustment uses an offset from
  the author's 0.8 mm nozzle and PETG-GF setup. Use explicit project
  dimensions for the clearance instead.
  [Cadkit hole cutters](https://github.com/gustebeast/cadkit/blob/5807e39b2d60360bba7c025b9e8f05f3cb57640f/holes.py)
- `printable_bore` shows how to select a shape by the axis angle.
  `PrintOrientation` records build direction, and `Printed` rounds selected
  profiles using profile-specific empirical rules. For this workflow, start
  with an explicit bed plane and native edge finishing.
  [Cadkit bore selection](https://github.com/gustebeast/cadkit/blob/5807e39b2d60360bba7c025b9e8f05f3cb57640f/supports.py),
  [orientation](https://github.com/gustebeast/cadkit/blob/5807e39b2d60360bba7c025b9e8f05f3cb57640f/orientation.py),
  [corners](https://github.com/gustebeast/cadkit/blob/5807e39b2d60360bba7c025b9e8f05f3cb57640f/print_corners.py)
- The inspected revision has vendoring instructions. It has no explicit
  license in its files. Use the published FDM design guides for independent
  implementations until the author confirms reuse terms.
  [Cadkit README at the inspected revision](https://github.com/gustebeast/cadkit/blob/5807e39b2d60360bba7c025b9e8f05f3cb57640f/README.md#vendoring-into-a-project)
