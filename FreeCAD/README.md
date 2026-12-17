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

## Rear-left cabinet

The cabinet sits against the outside of the left rear leg, flush with the
rear edge (+Y). Its 400 mm wide × 400 mm high face opens toward the left
(−X). Overall depth is 200 mm including the door. The layout assumes 2 mm
sheet metal and 350 mm floor clearance. Hinges, latch and mounting hardware
are omitted.

## Gantry bearing plates

Both long-rail trucks use the same [steel plate](Parts/Bearing_Plate.stp).
Each truck has one continuous upper and one lower plate, four in total.
Each 240 × 80 × 3 mm plate covers both square tubes along their full length.
Two 26 × 12 mm openings clear the rollers. The four Ø9 mm holes align with
the M8 × 90 screws, 20 mm from each end and 13 mm from each long edge.

Each truck also has two [side plates](Parts/Side_Bearing_Plate.stp), four
in total. Each 240 × 70 × 3 mm plate has two 26 × 12 mm windows centred
20 mm from either end at mid-height. Four Ø9 mm holes on 160 × 54 mm
centres align with the roller pin positions. The side plates replace the
old outer connector. The nut mount reaches the new outer face.

The 32 mm cross rails seat directly above and below the trucks at heights
of 1002 and 894 mm on centre. The posts have been removed. The upper tube
and screw span 1666 mm to clear the plates at the end mounts. The lower
tube spans 1650 mm. The carriage uses Ø22 mm running rollers in place of
Ø26 mm to retain the cutter plate hole spacing with the new 108 mm rail
spacing. The drive nut support is longer to match.

Check spacers, screw grip length, weld details and full travel before fabrication.

![Plate dimensions and tube positions](Bearing_Plate.svg)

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
