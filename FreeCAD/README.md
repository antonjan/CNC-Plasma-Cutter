# CNC plasma cutter reconstruction

Open **CNC_Machine.FCStd** in FreeCAD. Press **0** for isometric view,
then **V, F** to fit. Expand the groups and use Space to hide components.
The preview uses illustrative colours. The STEP file contains the same solids
without the FreeCAD groups.

![Machine preview](Preview.png)

## Removable slat bed

[Open the bed assembly](Parts/Slat_Bed.FCStd). The sheet rests on 39
replaceable mild steel slats at 740 mm above the floor. The 1,500 mm span
and 1,900 mm distance between the first and last slat centres describe
sheet support. Cutting travel depends on the machine stops and torch offset.

Each slat has 50 complete triangular teeth on a 30 mm pitch. Both flanks
are 45° so the included tip angle is 90°. The 15 mm rise leaves 35 mm
of steel below the valleys. The [full-size DXF](Parts/Bed_Slat.dxf) is a
closed contour in millimetres with no kerf compensation. Actual corner
radii depend on the cutting process.

![Sawtooth slat bed and front view of a slat end](Slat_Bed.png)

| Part | Quantity | Dimensions in mm |
| --- | ---: | --- |
| [Slat](Parts/Bed_Slat.stp) | 39 | 1,500 × 50 × 3 on edge, 50 pitch, 47 clear |
| [Notched support rail](Parts/Bed_Comb.stp) | 3 | 1,920 × 60 × 6 with 39 slots, 4 wide × 20 deep |
| Side stop | 2 | 1,920 × 70 × 4, 2 clearance per end of each slat |
| Cross tube | 3 | 1,536 long, 40 × 40 × 2 |
| Hanger plate | 6 | 222 × 60 × 6 |

Hangers meet the inside faces of the long frame tubes. Cross tubes support
the rails at Y = −900, 0 and 900 mm. The welds are not modelled. Leave the
slats loose for individual replacement. Check frame loads, welds, deflection
and actual slot fit before fabrication. No load rating is established.

**Z clearance**. The holder base now drops the jaw 24 mm below the existing
bolt line. The nominal torch tip is 34 mm above the empty slats in the saved
pose. The fixed rods and screw have only 20 mm clearance over the slats.
Sheet thickness, distortion and fixtures reduce that gap. The old low
position (plate centre at 910 mm) puts the centred tip 4 mm below the slat
tops. Recheck travel limits against the actual work and torch before use.
No controller settings have been changed.

### Hanger joint

![Hanger and tube contact faces viewed from the end](Bed_Hanger.png)

The proposed welded connection uses six flat plates, three per side at
Y = −900, 0 and 900. Fit each 60 mm wide face to the inside of the long
tube with both tops at Z = 832. The upper overlap is 60 × 32. Centre the
open end of the 40 mm cross tube on the opposite face, flush at Z = 610.
This leaves 10 mm of plate each side of the tube. Weld specifications and
load rating remain open, especially at the 2 mm frame wall.

## Overhead cable and hose boom

[Open the lead assembly](Parts/Cable_Boom.FCStd). The orange Ø24 fabric
sleeve runs from the cutter socket through the rear guide, over the
suspended wheel, through the carriage guide and into the handheld torch
boot. The saved centreline is 5,000 mm, including the final bend. The
ribbed cuff represents the factory strain relief. No internal hoses,
electrical connections or modifications to the factory fittings are modelled.

**Right rail interference.** At the saved Z position the last bend projects
306 mm to the right of the torch axis including the sleeve. It reaches the
inside rail face at X = +468 mm from table centre. Moving the bend to
X = +469 mm torch position produced solid overlap. This is a collision
boundary, not a commanded limit. The truck and hose movement can reduce
clearance further. Do not assume full-width travel. Resolve the torch
orientation or restrict travel after checking the actual machine.
No controller settings have changed.

![Lead routing and guide details](Torch_Lead.png)

### Two-section boom

Open [Boom_Articulation.FCStd](Parts/Boom_Articulation.FCStd) to move the
boom. Select **Shoulder**, then change **Data → Motion → Swing**. Expand
Shoulder and select **Elbow** to adjust the second joint the same way.
Try +10° at the shoulder and −15° at the elbow. Return both to 0° for
the saved pose. These angles are offsets from the illustrated position.
The teal arm carries the elbow. The amber arm carries the spring balancer.

![Three boom positions in plan view](Boom_Positions.png)

The study moves rigid parts only. It leaves the wheel at a fixed payout
and omits the flexible sleeve. The full machine and lead assembly show
one pose with the complete route. The two arm spans are 900 and 850,
giving 1,750 maximum geometric reach from the rear-right mast to the
reel axis. The boom supports the lead, so its tip need not follow the
torch position exactly. The elbow can sweep outside the table footprint.
No mechanical stops or automatic tracking are modelled.

| Part | Qty | Proposed dimensions in mm |
| --- | ---: | --- |
| [Inner tube](Parts/InnerBoom.stp) | 1 | 40 × 40 × 2, cope to Ø60 barrel, elbow 900 from mast axis |
| [Outer tube](Parts/OuterBoom.stp) | 1 | 40 × 40 × 2, cope to Ø60 barrel, reel 850 from elbow axis |
| Elbow riser | 1 | 40 × 40 × 2, length 48 |
| [Pivot pad](Parts/PivotPad.stp) | 2 | Ø90 × 10 |
| [Pivot shaft](Parts/PivotShaft.stp) | 2 | Ø28 × 10 shoulder, Ø20 × 96 journal, M20 × 22 end shown plain |
| [Rotating housing](Parts/PivotHousing.stp) | 2 | Ø60 × 96, Ø36 through, Ø42 × 12 bearing pockets at both ends |
| Sealed bearing envelopes | 4 | 20 bore × 42 outside × 12, centres 84 apart |
| [Inner race spacer](Parts/RaceSpacer.stp) | 2 | Ø28 × 72, Ø20.2 bore |
| [Retainer washer](Parts/PivotWasher.stp) | 2 | Ø28 × 4, Ø20.4 bore, M20 retaining nut |

The mast spindle points up and the elbow spindle points down. The
shoulder, journal and threaded end are sections of one turned part.
Check bearing selection, retaining method, fits, welds, bending loads,
overhead clearance and the required swing stops before fabrication.
The CAD files do not establish a load rating.

### Workshop parts

All dimensions are in mm. The STEP links contain individual solids.
Reel hole locations depend on the purchased unit. Confirm sleeve bend
limits, fits, axial retention, fastener locking and suspension loads before
making parts. The dimensions below are nominal, without machining tolerances.

| Part | Qty | Material or stock and operations |
| --- | ---: | --- |
| [Split guide half](Parts/SplitFairlead.stp) | 4 | Steel 72 × 24 × 22. Match pairs, bore Ø32 on the split, radius both entrances R5 and polish. Two Ø6.6 through holes on 54 centres for M6 × 55 bolts and nuts per pair. |
| [Sheave](Parts/LeadSheave.stp) | 1 | Proposed acetal wheel Ø260 × 39, Ø20.2 bore. Centre groove 28 wide with R14 bottom and Ø216 root. Six Ø48 holes on Ø136 pitch circle. |
| [Fixed sleeve](Parts/SheaveBush.stp) | 1 | Ø20 OD, Ø16.2 ID × 40. The wheel has 1 mm total axial play. |
| [Lower spacer](Parts/SheaveSpacer.stp) | 2 | Ø26 OD, Ø16.4 ID × 8, one per side of the sleeve. |
| [Side plate](Parts/SheaveCheek.stp) | 2 | 194 × 40 × 6, R8 corners. Ø16.4 bottom and Ø10.6 top holes on centreline, each 20 from its end. |
| [Upper spacer](Parts/EyeSpacer.stp) | 2 | Ø18 OD, Ø10.6 ID × 22 around a 12 wide cable eye. |
| [Reel mounting plate](Parts/ReelPlate.stp) | 1 | 160 × 110 × 10. Four Ø9 holes on 124 × 76 centres about a point 80 from the short end and 55 from the long edge. |

The lower stack uses an M16 × 85 axle bolt and nut. The upper eye uses
M10 × 80 and a nut. The spacers bear on the fixed sleeve so tightening
the lower stack leaves the sheave free to turn. Check the actual bearing
fit and free rotation. The reel, cord, eye and boot are purchased-part
references. The four M8 × 25 foot bolts use a provisional pattern.

### Mounting layout

- The rear-right mast is 40 × 40 × 2 tube, 2,818 long, with two 160 long
  32 × 32 × 2 ties to the shelf upright. The reel plate sits under the
  outer arm. Overall height is 3,306 including the mast pivot retainer.
- Weld the 706 long 25 × 25 × 2 feed rail to the mast at Z = 1,200.
  A 20 × 19.5 × 20 solid tab bridges the rail to the fixed rear guide half.
- Weld a 226 long 20 × 20 × 2 arm to the front of the fixed Z backplate at
  Z = 1,365 with 52 overlap. A 55 long return of the same tube reaches
  the fixed guide half. Keep both removable halves accessible. The sleeve
  slides vertically through the guide as Z moves.
- The nominal bend radius is 120 at the centreline. With the boom in the saved pose the length calculation
  samples the four table outline corners and the point under the roller at
  two Z heights. It predicts axis heights of 1,786 to 2,708, about 922 of
  payout. This does not check physical access to those points. Verify
  headroom, spring force, reel stroke, sag, side pull, guide wear and
  retention under motion. The model shows one static pose.

## Rear-right plasma cutter shelf

The [mount assembly](Parts/Plasma_Mount.FCStd) sits outside the rear
frame on the machine’s right. It appears on the left in the rear view.
Hide **CUT40CT** to inspect **PlasmaMount**. The controls face left (−X) toward
the rear enclosure. The plate sits 350 mm above the floor with its 520 mm
edge parallel to the rear frame.

| Part | Quantity | Provisional dimensions in mm |
| --- | ---: | --- |
| [Steel base plate](Parts/Plasma_Base_Plate.stp) | 1 | 520 wide × 360 deep × 4 |
| Uprights | 2 | 32 × 32 × 2 square tube, 702 long |
| Arms | 2 | 32 × 32 × 2 square tube, 360 long |
| Triangular gussets | 2 | 260 horizontal × 170 vertical × 6 |

The [editable plate](Parts/Plasma_Base_Plate.FCStd) has four 10 × 50 mm
rounded strap slots. The original plate rotates with the cutter. Slot
centres are now 100 mm from the left and right edges and 58 mm from the
front and rear edges. The shelf extends 392 mm beyond the rear frame. The
uprights contact the rear frame and brace. Welds and restraints are omitted.

The MAC AFRIC CUT 40CT is a photo-based fit model. The assumed case is
200 mm wide × 420 mm deep × 280 mm high, before feet, controls and handle.
Confirm the case, feet, weight, hose and cable space, cooling clearances,
retention and support strength before fabrication. The slots are for
restraints and do not represent a factory mounting pattern.

## Handheld torch mount

[Open the holder](Parts/Torch_Mount.FCStd) or [inspect it on the Z slide](Parts/Z_Torch_Slide.FCStd).
Hide **TorchReference** to inspect the split clamp.

![Z plate and exploded torch clamp](Torch_Mount.png)

The clamp fits the measured Ø21 mm straight grip. The [base](Parts/Torch_Mount_Base.stp)
and [removable cap](Parts/Torch_Mount_Cap.stp) form a Ø25 mm bore with two
2 mm liner halves. Each jaw is 18 mm wide along the handle. The split gap
is 2 mm. Two M5 × 35 socket screws on 46 mm centres retain the cap.
Base threads are represented at nominal diameter, not tap drill diameter.

The [230 × 240 × 5 mm moving plate](Parts/Z_Torch_Plate.stp) has two new
Ø6.6 mm holes. Facing the torch side with the handle extending right, their
centres are 144 and 178 mm from the left edge and 30 mm above the bottom.
Two M6 × 25 bolts with washers and rear nuts secure the 56 × 84 × 10 mm
flange. Its 7.6 × 23.6 mm slots allow ±8 mm vertical adjustment when level.
Tilting the clamp uses some of that travel. The nominal nozzle axis is
centred across the plate and 48 mm in front of it.

The reference torch assumes a right-angle head and a 46 mm distance from
the nozzle axis to the clamp centre. Check the actual angle, available
straight grip length, trigger clearance, lead routing, liner compression
and tip height relative to the cutting bed before machining. The main assembly includes the lead to the boot. A breakaway is omitted.

## X carriage and Z torch slide

Open [Carriage_Bearings.FCStd](Parts/Carriage_Bearings.FCStd) to inspect
the X carriage from the rear. In the full machine, hide **ZFixed**, **TorchMount**, **TorchReference** and
**ZMoving** to see the **Carriage** group. Hide **CNC_Cutter_Plate** to
expose the four 240 × 16 × 16 mm square tubes. The assembly has four
horizontal and four vertical rollers, M8 studs with threaded ends, washers,
hex nuts and bearing spacers. The four horizontal studs also secure the
Z back plate. The separate carriage file retains the 5 mm space for it.

![Carriage with upper connector hardware](Carriage.png)

The upper connector uses four M6 × 16 socket screws and Ø16 × 1.6
washers. The upper arm top walls have Ø6.6 holes at ±50 from the carriage
centre. Fit four [tapped inserts](Parts/ArmInsert.stp), 22 × 11.5 × 11.5,
inside the upper tubes before installing the axles. Check the tube seam,
actual inside corner radii and insert fit. The tapped holes are shown at
nominal thread diameter. No fastener projects into the 3 mm rail gap.

Open [Z_Torch_Slide.FCStd](Parts/Z_Torch_Slide.FCStd) to inspect the
photo-based layout. Hide **ZTorchPlate** for a view of the four linear
bearing blocks and central drive nut. Move ZMoving, TorchMount and TorchReference together relative to ZFixed. The model has no motion constraints.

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

The screw thread is illustrative. Nut bores are simplified. The empty-bed clearance
check covers plate centre heights of 924 to 1050 mm with the clamp level
and ±8 mm adjustment. At the lowest setting the modelled tip clears the
empty slats by 2 mm. This check excludes material and fixtures.
Verify actual dimensions, thread fit, motor and support
fastenings, torch clamp, end stops and full travel before fabrication.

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

The 400 mm high × 300 mm wide × 200 mm deep cabinet sits on the rear face (+Y) at the machine's
left corner, 350 mm above the floor. It appears on the right when viewed
from behind. The 2 mm sheet metal layout includes a rear-facing door with
two simplified hinges and a latch. The hardware projects beyond the 200 mm
depth. Rotate the door, latch and moving hinge leaves together about the
vertical axis at X = −501, Y = 1209 mm to inspect the swing.

Two vertical [flat bars](Parts/Cabinet_Mount_Bar.stp) measure 482 × 40 × 6 mm
each and contact the rear cross member and diagonal brace for welding.
Four M8 × 20 bolts pass through Ø9 mm holes on 220 × 340 mm centres.
Hole centres are 30 and 370 mm from the bottom of each bar. Welds and
internal latch details are omitted. Verify load capacity before fabrication.

![Cabinet viewed from the table with both mounting bars visible](Cabinet_Mount.png)

[Open the cabinet separately](Parts/Control_Cabinet.FCStd) to inspect the
interior with the door hidden. In the full model hide CabinetDoor, DoorLatch,
LatchLever and both DoorHinge leaves. The bottom opening (200 × 60 mm) and
removable panel (260 × 360 × 2 mm) are estimates from the photograph.

![Rear view of the cabinet with the door hidden](Cabinet_Interior.png)

The project [controller notes](../README.md) and the photograph suggest
the following layout. Dimensions are width × height × depth in mm viewed
through the open rear door.

| Location | Modelled component | Basis |
| --- | --- | --- |
| Top | Four TB6600 drivers, 36 × 96 × 71 each | [Reference housing drawing, p. 4](https://www.handsontec.com/dataspecs/motor_fan/57BYGH56-Stepper%20Motor-Kit-A.pdf#page=4), mounted edge-on |
| Middle | Three 36 × 170 × 98 supplies and one 42 × 170 × 98 supply | Estimated cases and vent patterns, unknown ratings |
| Inside left wall | Two 12-way connector strips, 20 × 120 × 22 each | Estimated 10 mm pitch and 6 mm gap |
| Bottom | Arduino Uno G-code controller with CNC Shield V3.0 and A4988 carriers | [Uno board footprint](https://docs.arduino.cc/retired/boards/arduino-uno-rev3-with-long-pins/) of 68.6 × 53.4, estimated stack |

The red board is the CNC Shield V3.0 on the Arduino Uno. The model shows
four populated sockets as a layout assumption. The [A4988 carrier reference](https://www.pololu.com/product/2980/specs)
gives a 15.24 × 20.32 mm footprint. Carrier colour and component placement
are illustrative. The four external TB6600 units are separate parts.
The layout does not specify which drivers control each axis.

![G-code controller detail with four assumed carriers](Controller_Detail.png)

Power supply models remain unidentified. Wiring, connectors,
internal fastenings and drill patterns are omitted or simplified. Verify
dimensions against the hardware before drilling the panel.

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
or omitted. Wiring is omitted. The torch and controller are approximate.

Use this for layout review. Check dimensions, connections and full travel
before making parts. A STEP export of the complete SOLIDWORKS assembly
would allow direct comparison with the reconstructed geometry.

## Regeneration

Run `build.py` with FreeCAD's Python environment. It rewrites the generated
CAD files, so save manual edits separately. The script reopens the FreeCAD
documents and verifies the STEP solid count and shape validity.
