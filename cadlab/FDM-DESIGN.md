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
  the upper edge of the chamfer. Use `rounded_bed_edge` on the outer
  wire of a planar bed face for a continuous blend. Apply it after the
  other features are complete.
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
- Use `snap_clip_pair` for a pinch-release clip and its matching socket.
  The tapered noses guide the arms through the throat. The shoulders
  catch in the wider recess. Leave access to both arms after assembly
  and size the arms for the required travel and material.
- Use `dovetail_pair` for a sliding rail and a matching groove. Taper
  the rail along the slide direction when it must seat tightly at the
  end. Give a socket in the middle of a face an entry slot long enough
  to start the rail. Keep the seating plane as the datum.
- When a body is too large for the plate, `split_with_dovetail_keys`
  cuts two halves with matching through keys. Slide them together
  along the axis through the thickness. Leave space for insertion and
  choose how to retain the halves along that axis.
- For a joint that needs regular disassembly, a side-entry nut pocket gives
  access to replace the nut. Keep the nut from rotating and check the tool
  path and the flat seat under the screw head.
- For a built-in zip-tie channel, run an arched passage below the surface
  and leave both ends open. Size it for the tie width and thickness, with
  room to feed the tie around the bend. Orient the part so the print can
  bridge across the channel.

## Boxes, lids, and hinges

Choose how the lid locates on the box and how it stays closed as separate
design decisions. Model the box and lid from the same opening profile.
Round the outside corners before shelling, and derive the locating lip
from the finished opening. Give the box, lid, and any separate latch
their own print foundations. Check the closed fit in a section view,
including at a rounded corner. The video rounds a 60 × 40 × 30 mm
bin with 6 mm corner radii before shelling it to 2 mm walls.

### Locate the lid

| Lid seat | When to use it |
| --- | --- |
| Inner lip | A push-in lid where the lip can occupy part of the opening. |
| Outer rim | A cap over a thin-walled bin that keeps the full opening clear. |
| Inner lip and outer rim | A groove captures the box wall and limits sideways movement. Allow clearance at both sides of the wall. |
| Flat plate | A cover that rests on the top edge, a lid for gluing in place, or a hinged lid with no lip to clear the rear wall. |
| Sliding lid | For a long, shallow box. Use grooves on three sides and lower the fourth wall so the lid can enter. Add a catch at the entry if the lid must stay shut in transit. |

### Set the lid clearance

- Keep the lid gap as a parameter per side. The video uses 0.10, 0.20,
  and 0.30 mm for tight, normal, and loose fits. For example, 0.20 mm
  per side gives 0.40 mm total across opposite walls.
- The video uses a 5 mm pin and seven labelled holes with radial
  clearances from 0.05 to 0.40 mm. Try the holes from smallest to largest
  and use the first one in which the pin turns freely as a starting point.
  A breakaway base steadies the upright pin on a moving bed. Record the
  result for the printer, filament, and print profile. Repeat the test
  when the filament or profile changes. Keep existing fit parameters
  explicit until you choose to update them.
- For a long lid or a locating groove, check a short section of the
  mating rim in the intended print orientation. If the fit binds
  everywhere, increase the gap in a small step, as in the video's change
  from 0.20 to 0.25 mm. If it binds only at the bed-facing edge, check
  first-layer spread before changing the rest of the fit.

### Close and open the lid

- **Detent.** Put a rounded bump on the lip and a dimple in the wall.
  Tune the bump projection separately from the lid gap. The video uses
  a 0.20 to 0.80 mm range. Add a pull tab to the lid or a finger notch
  in the front wall below the lid.
- **Magnets.** Put matching pockets in the lid and rim. Add a corner post
  where a wall is too thin, and thicken the lid locally if needed. The
  video uses 6 × 2 mm magnets and mentions 8 × 3 mm and 10 × 3 mm.
  Measure the magnets and fit one pocket first. The video gives about
  0.10 mm of room as a press-fit starting point. Use a looser pocket
  for glue. Stack each pair and mark the faces that attract before
  installation.
- **Pinned hinge.** Alternate lid and box knuckles on one axis. Set the
  pin-to-bore clearance and the gaps between knuckle ends independently.
  The video uses a piece of 1.75 mm filament as a pin and suggests about
  3 mm for its printed pin. When a bore prints sideways, use
  `teardrop_cutter` with the part's print-up direction. Keep the round
  bearing surface and leave access to insert the pin.
- **Hinge placement.** An external axis makes room for a wider swing.
  A flush hinge sits in the rear wall. An inset lid can turn on two end
  pivots. The examples open about 140° and 95°, respectively. Start with
  a flat or push-in lid for a rear hinge. An outer rim can hit the back
  wall during opening. Check the full swing and give recessed hinges,
  pivots, and corner magnets separate space.
- **Locking latch.** For a box that will be carried, use a clip that
  pivots on the lid and snaps over a pin on the box. The pin keeps
  the lid shut until the user pulls the release tab. Check engagement
  at the fully seated position and leave space for the clip to move
  past the pin. Print the clip on its side with its own print foundation.
  Reserve the front edge for both the latch travel and finger access if
  the design also has a handle.
- **Round cap.** Use an outer screw cap or an inner threaded plug. Check
  the dimensions and thread against the actual container. Check measured
  bottle or jar presets with a cap before using them on the full model.
  For a bayonet lock, put the lugs on the jar and the slots in the cap.
  Give each slot an axial entry, a circumferential path, and an end stop.
  The retaining face above the lug holds the cap down after the turn.
- **Flexible flap or tether.** A thin strip can act as a living hinge
  for a small flap in a cap. Leave fingernail access to lift it. The
  video recommends PETG for the strip and notes that PLA can break after a
  few bends. For a removable tether, print two rings with a connecting
  strap flat in PETG or TPU. Clip one ring to the cap and one to the
  jar. Check that the cap ring can turn without winding up the strap.
- **Fold-flat panel.** Cut a V-shaped groove with `living_hinge_cutter`
  to leave a web under the fold, initially two layers thick. A snap
  can hold the panel after folding. Select the web thickness and
  material for the required angle and number of bends.

### Print-in-place boxes and hinges

Use interlocking conical hinges for boxes that print fully assembled.

Design the box closed so the lid seats on the rim. For a lid that
prints 180° open, put the horizontal hinge axis halfway between the
base's bed plane and the lid's closed outer face, measured in Z.
For a base at Z=0 and a closed lid face at Z=34 mm, the axis is at
Z=17 mm. Rotate the lid about that axis to put its outside face on
the bed behind the base. This also works for a deep base and a shallow
lid. Move the axis outward from the rear wall as needed and check the
rim and the hinge supports through the full swing.

- **Interlocking cones.** Place two base knuckles on either side of a
  lid knuckle. Model an inward-facing cone on each base knuckle and a
  matching socket at each end of the lid knuckle. Keep all four features
  on one axis so the lid rotates while the opposing cones hold it in
  place along the axis. Start with 45° slopes for the cones and for the
  ramps joining the knuckles to the shells. Check the actual overhangs
  in print orientation. The `conical_hinge` helper supplies the three
  knuckles. Attach each to its own shell in the shared print pose.
- **Hinge fit.** Measure the clearance perpendicular to the conical
  surfaces. Set the gap between the flat knuckle ends separately. Check
  in section that both cones have tip clearance and enough engagement
  to retain the lid at both limits of its axial movement.
- **Locking closure.** Locate the lid with a rigid tongue and recess.
  Shape the lead-in so the tongue clears the lid throughout closure.
  For a simple snap latch, print a flat spring tab as part of the lid
  and put a fixed keeper on the base. A ramp guides the hook into place.
  Square retaining faces carry the opening load without driving the tab
  toward release. Leave room to pull the tab outward and lift the lid.

Keep the hinge and latch gaps separate from the lid fit. Use a short
sample of the actual joint in its print orientation to set the gaps.
Keep moving interfaces above the first layer where possible. Chamfer
bed-facing edges where first-layer spread can close a gap, and keep
supports out of captive spaces.

Keep the bodies separate in CAD. Check for positive clearances in the
print pose, capture along the axis, and interference through the lid
swing. Check that the full open layout fits the bed. For a single SOMA
3MF export, register a CadQuery compound of the bodies in their shared
print placement. A compound groups the solids and preserves their
relative positions.

The [box latch catalog](BOX-LATCHES.md) describes printed examples and
the details to use from each one. The [hinged box example](projects/hinged-box/model.py)
has a continuous locating rim and a choice of snap catch or slide lock.
Set the lid to 0° for print export and 180° to inspect the closed fit in SOMA.

## CAD Lab checks

- In the print view, check bed contact, plate bounds with any brim, and
  the corners and edges across which layers stack. In assembly, check fit
  and access. For parametric parts, also check the parameter limits that
  can change the feature.
- Before exporting a box, check wall thickness against the line width,
  look for features that start in midair, and check the overhangs at the
  lid and hinge. Use each part's print placement for export.

## Design choices and CadQuery helpers

| Design choice | Reusable geometry |
| --- | --- |
| Choose the bed face for strength, stability, and surface finish. | Use `foundation_from_face` with the selected face and an in-plane X direction, or use a `cq.Plane` for coplanar pads. Apply `print_location` to place each part at Z=0. |
| Choose a bore profile based on what contacts it. | Use `teardrop_cutter` for a sideways clearance bore with a pointed or flat roof. Use `seam_relief_bore_cutter` to add a shallow tangent point to a round bore where a seam would interfere. |
| Choose how to bridge a head recess that opens toward the bed. | Use `counterbore_cutter` in print coordinates. Choose `stepped` to keep the shank bore open or `membrane` to leave one removable layer. The head seat must be on a layer boundary. |
| Clear a tab's corners while controlling its fit at the flats. | Use `relieved_pocket_cutter`. Give the pocket width and length with their nominal fit clearances. |
| Select hardware and how it enters the part. | Use `zip_tie_channel_cutter` for an arched tie passage and `ribbed_screw_bore_cutter` for a bore in which the screw forms its own thread. Supply the hardware and material dimensions. |
| Fit a lid and choose its closure. | Use the [box and hinge guidance](#boxes-lids-and-hinges). For a single print, use the [print-in-place layout and hinge geometry](#print-in-place-boxes-and-hinges). |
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
- Box fit tests, lid seats, hinges, latches, and caps. [Every Kind of Lid for 3D Printed Boxes](https://www.youtube.com/watch?v=CsmECflPWLI)
- Conical and living hinges, snap clips, tapered dovetails, keyed splits, and rounded chamfers. [BOSL2 documentation](https://github.com/BelfrySCAD/BOSL2/wiki/TOC)
- Conical journals, knuckle support ramps, and a captive latch. [Rig CAD box design](https://rigcad.com/p12/Ultimate%20box%20generator)
