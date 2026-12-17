# CNC plasma cutter reconstruction

Open **CNC_Machine.FCStd** in FreeCAD. Press **0** for isometric view,
then **V, F** to fit. Expand the groups and use Space to hide components.
The preview uses illustrative colours. The STEP file contains the same solids
without the FreeCAD groups.

![Machine preview](Preview.png)

## Rear-right plasma cutter shelf

The [mount assembly](Parts/Plasma_Mount.FCStd) sits outside the rear
frame on the machine’s right. It appears on the left in the rear view.
Hide **CUT40CT** to inspect **PlasmaMount**. The controls face the rear
and the shelf surface is 350 mm above the floor.

| Part | Quantity | Provisional dimensions in mm |
| --- | ---: | --- |
| [Steel base plate](Parts/Plasma_Base_Plate.stp) | 1 | 360 wide × 520 deep × 4 |
| Uprights | 2 | 32 × 32 × 2 square tube, 702 long |
| Arms | 2 | 32 × 32 × 2 square tube, 520 long |
| Triangular gussets | 2 | 420 horizontal × 170 vertical × 6 |

The [editable plate](Parts/Plasma_Base_Plate.FCStd) has four 10 × 50 mm
rounded strap slots. Their centres are 58 mm from the sides and 100 mm
from the ends. The shelf extends 552 mm beyond the rear frame. The
uprights contact the rear frame and brace. Welds and restraints are omitted.

The MAC AFRIC CUT 40CT is a photo-based fit model. The assumed case is
200 mm wide × 420 mm deep × 280 mm high, before feet, controls and handle.
Confirm the case, feet, weight, hose and cable space, cooling clearances,
retention and support strength before fabrication. The slots are for
restraints and do not represent a factory mounting pattern.

## X carriage and Z torch slide

Open [Carriage_Bearings.FCStd](Parts/Carriage_Bearings.FCStd) to inspect
the X carriage from the rear. In the full machine, hide **ZFixed** and
**ZMoving** to see the **Carriage** group. Hide **CNC_Cutter_Plate** to
expose the four 240 × 16 × 16 mm square tubes. The assembly has four
horizontal and four vertical rollers, M8 studs with threaded ends, washers,
hex nuts and bearing spacers. The four horizontal studs also secure the
Z back plate. The separate carriage file retains the 5 mm space for it.

Open [Z_Torch_Slide.FCStd](Parts/Z_Torch_Slide.FCStd) to inspect the
photo-based layout. Hide **ZTorchPlate** for a view of the four linear
bearing blocks and central drive nut. The two groups separate stationary
parts from the parts that move together. The model has no motion constraints.

| Component | Dimensions in mm |
| --- | --- |
| Fixed back plate | 260 wide × 600 high × 5 thick |
| Moving torch plate | 230 wide × 240 high × 5 thick |
| Two guide rods | Ø8 × 400 on 180 centres |
| Four fixed guide supports | 40 wide × 35 high × 42 deep |
| Four linear bearings | Ø8 bore, Ø19 outside, 36 long |
| Z screw | Ø8 × 400, single start, 2 pitch |
| Stepper envelope | 42 × 42 × 48 |

The rods and screw retain the assumed 40 mm projection below the back
plate. Their upper ends sit 160 mm below the top edge. The motor bracket
fits entirely on the back plate. Plate thickness, guide spacing, support
depth, bearing outside dimensions, screw pitch and motor size remain
provisional.

The screw thread is illustrative. Nut bores are simplified. The clearance
check covers a 140 mm range of motion with the moving plate centre 910 to
1050 mm above the floor. This is a checked range, not the maximum stroke.
Verify actual dimensions, thread fit, motor and support
fastenings, torch clamp, end stops and full travel before fabrication.
The preview simplifies thread detail and hides the front plate and screws
in the Z detail.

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

## Left cable drag chain

The fixed end feeds from the rear (+Y). The lower run follows the outside
of the left rail toward the front. The upper run returns to the left
gantry truck. Four brackets carry the 2000 mm channel. The moving bracket
passes above the lead screw. Hide the LeftDragChain group for access.

The [link](Parts/Drag_Chain_Link.stp) has a 25 mm high × 50 mm wide clear
opening. Each link measures 60 mm wide × 60 mm long × 35 mm high overall.
The 5 mm sides overlap at the pivots. The model uses 58 links at an assumed
36 mm pin-to-pin pitch, giving 2088 mm along the chain. Eight links turn through
180°. The 92.3 mm pivot radius gives 149.5 mm between the facing surfaces
of the straight runs, matching the approximate 150 mm measurement.

The [fixed shoe](Parts/Chain_Fixed_Shoe.stp) and
[moving shoe](Parts/Chain_Moving_Shoe.stp) each have two vertical mounting
holes on 35 mm centres across the chain. Matching holes pass through the
rear channel floor and moving bracket. The model assumes Ø5.5 mm clearance
for M5 fasteners and places the row 21 mm from the pivot axis.

![Mounting hole layout](Chain_Mount.svg)

The model shows one static position. Pitch, overall height and attachment
details are assumptions. Check the purchased chain, unsupported span, cable
bend limits and travel before fabrication. Cables, mounting screws and
strain relief are omitted.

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
240 × 72 × 3 mm and one [inner side plate](Parts/Side_Bearing_Plate.stp)
measuring 240 × 70 × 3 mm. The outer plates incorporate the
[right stepper mount](Parts/Stepper_Side_Plate.stp) and
[left screw bearing mount](Parts/Bearing_Support_Side_Plate.stp).
These are single 3 mm parts. Each retains the two roller windows and
the original mounting pattern above the rail. The plastic bearing holder
remains separate. The long-axis motor and bearing mounts are unchanged.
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

## Cross rail joints

Both 32 mm square cross rails are 1656 mm long. Their centres are 1002 and
894 mm above the floor. The ends clear the outer plates by 2 mm. The lead
screw spans 1660 mm. The carriage uses Ø22 mm rollers at 108 mm rail spacing.

The upper rail is welded to the upper horizontal plate on each truck.
The lower rail is welded to the underside of each lower plate. Each rail
is centred along the 240 mm plate length, with a 32 × 72 mm contact area.
There are no rail bolts or rail fixing holes in the plates, arms or rails.
The model keeps the components separate for inspection and omits weld beads.

The bearing axles still pass through the original adjustment slots in the
plates and 16 mm roller arms. Confirm that the slotted tube walls can carry
the bearing loads. Check weld details, rail parallelism and carriage travel
after welding.

![Plate dimensions and tube positions](Bearing_Plate.svg)

## Assumptions to check

The model is static. The table has a 1612 × 2000 mm footprint. Y runs along
the 2 m rails. The bridge and carriage positions are illustrative. Verify
brace cuts, 2 mm tube walls, rail spacing, mounting offsets, bearing sizes,
motor envelopes and the reconstructed brackets against the original assembly.
The X and Y lead screws are smooth cylinders. Some fasteners are simplified
or omitted. The torch, clamp, cutting bed, wiring and controller are omitted.

Use this for layout review. Check dimensions, connections and full travel
before making parts. A STEP export of the complete SOLIDWORKS assembly
would allow direct comparison with the reconstructed geometry.

## Regeneration

Run `build.py` with FreeCAD's Python environment. It rewrites the generated
CAD files, so save manual edits separately. The script reopens the FreeCAD
documents and verifies the STEP solid count and shape validity.
