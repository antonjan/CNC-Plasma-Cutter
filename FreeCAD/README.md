# CNC plasma cutter reconstruction

Open **CNC_Machine.FCStd** in FreeCAD. Press **0** for isometric view,
then **V, F** to fit. Expand the groups and use Space to hide components.
The preview uses illustrative colours. The STEP file contains the same solids
without the FreeCAD groups.

![Machine preview](Preview.png)

## What comes from the design

- Six unique STEP parts were imported as solids. The three files under
  `Plate_stp_Files/` duplicate files under `CNC Plate Step Files/`.
- `Parts/` includes these six parts and two standalone STL meshes. Neither
  spacer has a confirmed installation position.
- Select a component and inspect **Data → Design → Source** for its origin.
  The SOLIDWORKS feature trees, assembly mates and placements were not imported.
- The table parts list gives 932 mm legs and 1548 and 1936 mm frame members.
  The weldment detail puts the frame top 100 mm below the leg tops.
  The overall layout follows `PDF's and Dimensions/CNC_Full_Assembly.pdf`.

## Assumptions to check

The model is static. The table has a 1612 × 2000 mm footprint. Y runs along
the 2 m rails. The bridge and carriage positions are illustrative. Verify
brace cuts, 2 mm tube walls, rail spacing, mounting offsets, bearing sizes,
motor envelopes and the reconstructed brackets against the original assembly.
Lead screws are smooth cylinders. Fasteners are simplified or omitted.
The drawing ends at the cutter plate. No torch, powered Z slide, cutting bed,
wiring or controller is modelled.

Use this for layout review. Check dimensions, connections and full travel
before making parts. A STEP export of the complete SOLIDWORKS assembly
would allow direct comparison with the reconstructed geometry.

## Regeneration

Run `build.py` with FreeCAD's Python environment. It rewrites the generated
CAD files, so save manual edits separately. The script reopens the FreeCAD
documents and verifies the STEP solid count and shape validity.
