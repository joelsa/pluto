# Ordering Pluto revision 3

Use the [single-board Gerber ZIP](../output.zip) for fabrication. For assembly,
upload [BOM.csv](BOM.csv) and [CPL.csv](CPL.csv) separately. The
[parts list](parts.csv) includes BT1, U2 and Y1 for hand assembly.
[Q2 and R5](#optical-receiver-q2-and-r5) are factory fitted.
[L1](#buzzer-coil-l1) is DNP and omitted from all three files. The [assembly
drawing](assembly.pdf) shows both faces and has a 1:1 fit guide. Print on A4
at 100% and measure the 10 mm bar before comparing the frame or donor coil.

The [battery contact drawing](battery-contacts.pdf) compares B.Cu and
B.Mask in the PCB Editor orientation. BT1 has two positive clip pads
and two negative cell pads. A masked GND zone joins the negative pads.
The VCC contact at X 48.68 mm, Y 102.55 mm is BT1 pad 1.

## Board settings

| JLCPCB option | Selection |
| --- | --- |
| Material | Two-layer FR-4, **0.60 mm**, 1 oz copper |
| Outline | 24.41 × 24.38 mm nominal, routed, one internal crystal window |
| Finish | ENIG, green solder mask on both sides, white legend on top |
| Castellated holes | **Yes**. Plate before routing. Leave all four half-holes exposed on both faces. |
| Edge plating | No continuous edge plating |
| Via covering | **Plugged** with solder mask ink. Cover both faces of all 55 plated vias. |
| Markings | Remove the order number. Keep both contact areas free of extra ink. |
| Assembly | Standard PCBA, top side only, one board per set of design files |

Select **Plugged** in the order form and include the drill sizes in the
order remarks. Both Gerber masks cover all 55 vias. The [clearance map](via-clearances.pdf)
shows the distance from each drill edge to the nearest opening on each
face. The minimum is 0.366 mm on the front at U1 and 0.391 mm on the back
at BT1. Both exceed [JLCPCB’s 0.35 mm ink-plugging minimum](https://jlcpcb.com/blog/five-via-finishes).
Ink plugs can have voids. If a solid fill is essential, ask JLCPCB to quote
epoxy filling and copper capping separately for this two-layer board.

Request a CAM proof for the irregular outline, the four half-holes, the
seven non-plated frame holes and the **6.375 × 1.90 mm** crystal window
with 0.50 mm corner radii. Confirm the finished profile before releasing
a batch. Check the [castellation rules](https://jlcpcb.com/help/article/what-is-castellated-holes)
and [board capabilities](https://jlcpcb.com/capabilities/pcb-capabilities/).

The 0.60 mm board falls below the Economic PCBA thickness range. The
individual outline is smaller than the 70 × 70 mm Standard PCBA handling
size. Ask JLCPCB to panelize the single-board data with handling rails and
fiducials. Confirm panelization and depanelization at quotation. Use routed
tabs clear of all four contacts and the LEDs. Keep perforations at least
1 mm from castellated pads. No V-scoring across contacts. See the
[assembly limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities)
and [castellated panel guidance](https://jlcpcb.com/blog/castellated-pcbs-introduction-and-design-requirements).

### Fabrication note for CAM

> Ink-plug all 55 vias (46 × 0.20 mm and 9 × 0.30 mm drill) and cover
> both sides with solder mask. Keep all four castellations open.
> Please plate and route four half-holes on the outline. P5, P6 and P7
> are 1.45 mm button holes. P12 is a 0.90 mm piezo connection at the
> lower left as viewed from the component side. Keep the exposed contact
> finish on both sides. Retain all seven NPTH holes and the internal
> crystal window. Keep breakaway tabs and tooling marks off the contacts.

## Parts and placement

The assembly list has **14 placements** on ten lines. R1–R5 and C1–C4 are
JLCPCB Basic parts at lookup. The [MCU](https://jlcpcb.com/partdetail/C2053563),
[side-view LEDs](https://jlcpcb.com/partdetail/C2899936),
[buzzer transistor](https://jlcpcb.com/partdetail/C51315135) and
[phototransistor](https://jlcpcb.com/partdetail/EverlightElec-ALS_PT19_315C_L177TR8/C146233)
are Extended.
Check pricing, stock and order minimums before paying, particularly for Q1.
The [CBI BC846BT](https://datasheet.lcsc.com/datasheet/pdf/7ddff9a6f18cd59565fc65e876a59184.pdf?productCode=C51315135)
has a 65 V collector-emitter rating and a SOT-523 package. The JLCPCB
listing supports SMT assembly. Overseas sourcing stock does not guarantee
immediate assembly stock. Avoid lower-voltage substitutes without measuring
the inductive kick.

Compare the placement preview with the [top view](assembly.pdf). CPL
coordinates are millimetres from the same origin as the Gerbers and drills.
The angles use KiCad's counterclockwise convention with a 180° correction
for Q1 based on the [supplier library](https://easyeda.com/api/products/C51315135/components?version=6.4.19.5).
JLCPCB's machine library can use a different zero angle, particularly for
the LEDs. Confirm these five orientations visually.

| Designator | Orientation with LCD contacts at the top |
| --- | --- |
| U1 | Pin 1 at the upper right, on the top row. Solder the exposed pad to GND. |
| Q1 | Pin 1 base at lower right, pin 2 emitter at upper right, pin 3 collector at left. |
| Q2 | Green dot on the left at emitter 2, above the white line. Collector 1 on the right. |
| D1 | Left edge, emits right toward the LCD. Cathode at bottom. |
| D2 | Right edge, emits left toward the LCD. Cathode at top. |

The short white lines beside D1 and D2 mark their cathodes. Check the inward-facing windows
in KiCad's 3D Viewer against the [OSRAM package drawing](https://look.ams-osram.com/m/b8aabf0a68aa28/original/LO-Y876.pdf#page=14).

The [TI package drawing](https://www.ti.com/lit/ds/symlink/msp430fr6972.pdf)
specifies RGC0064B for U1. The layout uses a 4.25 mm square exposed pad
with four paste apertures. The ordinary vias sit outside the solder paste.
The LCD strip, test points, case contacts, L1 and Y1 are paste-free.

## Hand assembly and first fit

1. Check the frame bosses and button springs against the print. Revision 3
   restores the 0.85 mm frame hole MH7 next to L1. The three button
   half-holes retain the original inward contact depth. No hand cutting
   of the plated contacts is intended.
2. Dry-fit the [boost coil](#buzzer-coil-l1) at L1. Check clearance to
   Q1, the frame boss at MH7 and the case back before hand soldering.
   Reuse the rear piezo spring at P12 and keep the plated edge free of
   excess solder.
3. Fit the [YXC 32.768 kHz crystal](https://www.lcsc.com/product-detail/C2236.html)
   by hand. Rest the 2 × 6 mm can lengthwise in the window, form the leads
   to the right, and insulate the can from C1 and the battery. The opening
   cradles the can. Check height and lead strain before closing the frame.
4. Keep U2's fingers and BT1's pads clean. Refit the LCD, zebra strip and
   clip. Inspect the mask under the cell and insulate any unintended
   exposed conductor. Keep the two central negative contacts and the outer
   positive clip contacts clear. Check for shorts before fitting a CR2016.
5. On one assembled sample, verify programming access, LCD segments,
   buttons, both backlights, timekeeping and buzzer operation before
   ordering more. Case fit, oscillator accuracy and power draw have not
   been bench tested on this revision.

The salvaged coil, LCD assembly and loose CR2016 have no verified LCSC
numbers in this design. Y1 has LCSC number C2236 and is omitted from SMT
because its leads must be formed around the routed window.

### Buzzer coil L1

The P12 spring pad connects to L1 pad 2 through the plated half-hole
and a separate via at X 52.17, Y 105.55 mm. Both paths use 0.50 mm traces.
The via has a 0.30 mm drill and a 0.60 mm copper diameter. It sits outside
the spring contact area and is marked 53 on the [clearance map](via-clearances.pdf).

Leave L1 unpopulated at JLCPCB. The two pads have no paste apertures.
For the buzzer, hand solder the original F-91W coil or a
[Panasonic ELT-3KN004B](https://industry.panasonic.eu/pd-60651/inductors-coils/power-inductors/voltage-step-up-coils-discontinued-products/chip-3kn-ferrite-core-type/elt3kn004b)
from old stock. Panasonic has discontinued this part.
[Joey Castillo](https://www.crowdsupply.com/oddly-specific-objects/sensor-watch-pro/updates/the-enchanted-inductor-how-we-made-sensor-watch-pros-buzzer-loud)
identified it as a likely match by shape and size. The exact Casio part
number remains unconfirmed.

[Panasonic’s Type A drawing and ratings](https://mediap.industry.panasonic.eu/assets/imported/industrial.panasonic.com/cdbs/www-data/pdf/AGI0000/AGI0000CE1.pdf)
give 14 mH ±40%, 125 Ω ±10% and 1.7 mA maximum DC current. The nominal
body is 3.30 mm across and 1.50 mm high. The terminals span 5.50 mm.

The [watch footprint](../f-91w.pretty/L_Panasonic_ELT-3KN004B_F-91W.kicad_mod)
keeps the **3.00 mm inner gap** measured on the original PCB and the
**6.20 mm outer span** from [Panasonic’s land pattern](https://mediap.industry.panasonic.eu/assets/imported/industrial.panasonic.com/cdbs/www-data/pdf/AGI0000/AGI0000COL11.pdf).
Each pad extends 0.30 mm inward from the recommended 3.60 mm gap. The
resulting pads measure **1.60 × 1.20 mm** on **4.60 mm centres**.

### Optical receiver Q2 and R5

Q2 and R5 have solder paste on both pads and appear in the assembly BOM
and placement file. The [supplier footprint](https://easyeda.com/api/products/C146233/components?version=6.4.19.5)
puts collector 1 on the left at 0°, so the CPL uses 180° for Q2.
The [placement preview](receiver.html) projects the footprints onto the
[frame scan](../mech/frame.png) and the [LCD photo](../photos/frame.jpg).
Open it locally with the repository's image folders in place.

| Part | Centre in KiCad, mm | Factory-fitted part |
| --- | --- | --- |
| Q2 | X 50.34, Y 100.20 | [Everlight ALS-PT19-315C/L177/TR8, C146233](https://jlcpcb.com/partdetail/EverlightElec-ALS_PT19_315C_L177TR8/C146233), 1.7 × 0.8 × 0.6 mm nominal |
| R5 | X 50.10, Y 101.62 | [47 kΩ 0402, C25792](https://jlcpcb.com/partdetail/C25792), the same resistor as R2 |

With the LCD contacts at the top, point Q2's clear face toward the glass.
The green dot marks **emitter 2 on the left**, next to the short white
line. Collector 1 is on the right. See the [Everlight package drawing,
page 2](https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/ALS-PT19-315C-L177-TR8_V8.pdf#page=2).
The optical surface needs to stay clean. Dry-fit the frame and LCD before
closing the watch. The photos establish approximate lateral clearance only.

The [3D close-up](receiver-3d.png) shows Q2 and R5 fitted beside D1.
The [receiver](../f-91w.3dshapes/Q_Everlight_ALS-PT19-315C.step) and
[backlight](../f-91w.3dshapes/LED_OSRAM_Y876.step) STEP models use nominal
package dimensions. The internal features are illustrative. To regenerate
both models, run `python3 mech/optical_models.py` from the project root
with build123d 0.10 installed.

For a first test, disable both backlights, blank the LCD segments above
Q2 and set P1.3 (U1 pin 41, `OPT_RX`) to analog input A3 without pulls.
Drive PJ.3 (U1 pin 24, `OPT_EN`) high to supply the collector. R5 converts
emitter current to a voltage that rises with illumination. Allow the ADC
input to settle and compare readings with dark and bright phone screens
through the closed watch. Drive PJ.3 low between readings. Check the
signal again as the cell discharges. Everlight specifies operation from
2.5 V. Light transmission, timing and signal margin remain unverified.

## Rebuilding the files

Use the **Pluto sourcing** preset in KiCad’s symbol fields table to review
part numbers and assembly methods.

Run `python3 fabrication/export.py` from the repository root with KiCad 10
and the standard symbol and footprint libraries installed. The exporter
runs ERC, refills zones for DRC, checks schematic parity, verifies the
plugging clearance against both mask plots and the plated drill file, and
compares the SMT references with both the paste Gerber and placement data. It
creates the ZIP in an empty staging directory, refreshes the individual
Gerbers and drills in `output/`, and updates the schematic PDF, Kitspace
list and three CSVs. Review the assembly drawing, battery contact drawing
and clearance map separately after any layout change.

### Optional Fabrication Toolkit fix for KiCad 10

Fabrication Toolkit 5.2.0 can fail with `FOOTPRINT.Duplicate() missing 1
required positional argument: 'addToParentGroup'` when it reaches C2 and C3
at 135°. The [fix](fix_toolkit.py) uses a temporary footprint copy to
calculate placement. For a standard Linux installation, close KiCad and
run this from the repository root.

```sh
python3 fabrication/fix_toolkit.py "$HOME/.local/share/kicad/10.0/3rdparty/plugins/com_github_bennymeg_JLC-Plugin-for-KiCad/process.py"
```

The fix only changes the installed plugin. For ordering, use the project
exporter above. It applies the Q1 rotation correction and checks via
clearance. Toolkit 5.2.0 can also change the project's solder mask to
copper clearance from 0.09 mm to 0.005 mm.
