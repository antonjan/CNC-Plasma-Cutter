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

The 400 × 400 × 200 mm cabinet sits on the rear face (+Y) at the machine's
left corner, 350 mm above the floor. It appears on the right when viewed
from behind. The 2 mm sheet metal layout includes a rear-facing door with
two simplified hinges and a latch. The hardware projects beyond the 200 mm
depth. Rotate the door, latch and moving hinge leaves together about the
vertical axis at X = −401, Y = 1209 mm to inspect the swing.

Two vertical [flat bars](Parts/Cabinet_Mount_Bar.stp) measure 482 × 40 × 6 mm
each and contact the rear cross member and diagonal brace for welding.
Four M8 × 20 bolts pass through Ø9 mm holes on 300 × 340 mm centres.
Hole centres are 30 and 370 mm from the bottom of each bar. Welds and
internal latch details are omitted. Verify load capacity before fabrication.

![Cabinet viewed from the table with both mounting bars visible](Cabinet_Mount.png)

## Gantry bearing plates

Each truck has two [horizontal plates](Parts/Bearing_Plate.stp) measuring
240 × 72 × 3 mm and two [side plates](Parts/Side_Bearing_Plate.stp)
measuring 240 × 70 × 3 mm. Both designs retain two 26 × 12 mm windows.
The side plates sit on 5 × 16 × 240 mm backing strips. The nearest edges
of the horizontal and vertical plates are 4 mm apart.

All plates have four rounded 9 × 12 mm slots with matching openings
through the 16 mm tubes and any backing strips. The horizontal plates
have transverse slots on 200 × 54 mm centres for the vertical M8 × 90
screws. Side plates have vertical slots on 160 × 54 mm centres. The
three millimetres between slot arc centres give a nominal ±1.5 mm
setting range. The rollers already touch the rail at the modelled
setting. Inward travel depends on actual rail and bearing dimensions.

Two horizontal M8 × 100 bolts per truck pass through the occupied diagonal
pair of slots, one upper and one lower. The other pair remains open.
Each bolt has a 20 mm modelled thread at 1.25 mm pitch, two washers, two
15.5 mm bearing spacers and a hex nut with a simplified bore. Vertical
fastener threads are omitted. Check bearing inner race support, slot edge
distances, tube clamping and weld access before fabrication.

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
