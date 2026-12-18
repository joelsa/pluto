# Ordering Pluto revision 3

Use the [single-board Gerber ZIP](../output.zip) for fabrication. For assembly,
upload [BOM.csv](BOM.csv) and [CPL.csv](CPL.csv) separately. The [full
parts list](parts.csv) includes the four hand-fitted items. The [assembly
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
| Via covering | **Plugged** with solder mask ink. Cover both faces of all 51 plated vias. |
| Markings | Remove the order number. Keep both contact areas free of extra ink. |
| Assembly | Standard PCBA, top side only, one board per set of design files |

Select **Plugged** in the order form and include the drill sizes in the
order remarks. Both Gerber masks cover all 51 vias. The [clearance map](via-clearances.pdf)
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

> Ink-plug all 51 vias (43 × 0.20 mm and 8 × 0.30 mm drill) and cover
> both sides with solder mask. Keep all four castellations open.
> Please plate and route four half-holes on the outline. P5, P6 and P7
> are 1.45 mm button holes. P12 is a 0.90 mm piezo connection at the
> lower left as viewed from the component side. Keep the exposed contact
> finish on both sides. Retain all seven NPTH holes and the internal
> crystal window. Keep breakaway tabs and tooling marks off the contacts.

## Parts and placement

The assembly list has **12 placements** on nine lines. R1–R4 and C1–C4 are
JLCPCB Basic parts at lookup. The [MCU](https://jlcpcb.com/partdetail/C2053563),
[side-view LEDs](https://jlcpcb.com/partdetail/C2899936) and
[transistor](https://jlcpcb.com/partdetail/C51315135) are Extended.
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
the LEDs. Confirm these four orientations visually.

| Designator | Orientation with LCD contacts at the top |
| --- | --- |
| U1 | Pin 1 at the upper right, on the top row. Solder the exposed pad to GND. |
| Q1 | Pin 1 base at lower right, pin 2 emitter at upper right, pin 3 collector at left. |
| D1 | Left edge, emits left. Cathode at top. |
| D2 | Right edge, emits right. Cathode at bottom. |

The [TI package drawing](https://www.ti.com/lit/ds/symlink/msp430fr6972.pdf)
specifies RGC0064B for U1. The layout uses a 4.25 mm square exposed pad
with four paste apertures. The ordinary vias sit outside the solder paste.
The LCD strip, test points, case contacts, L1 and Y1 are paste-free.

## Hand assembly and first fit

1. Check the frame bosses and button springs against the print. Revision 3
   restores the 0.85 mm frame hole MH7 next to L1. The three button
   half-holes retain the original inward contact depth. No hand cutting
   of the plated contacts is intended.
2. Transfer the approximately **10 mH** L1 from the F-91W. The two
   1.20 × 1.50 mm lands have a **3.00 mm inner gap**, a **4.20 mm**
   centre spacing and a 5.40 mm outside span. Dry-fit before soldering. Reuse
   the rear piezo spring at P12 and keep the plated edge free of excess solder.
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

### Replacement coil search

No stocked 10 mH substitute at JLCPCB, DigiKey or Mouser could be verified
for this frame. The closest miniature piezo candidate was Panasonic
ELT-3KN101C. Its nominal body is 3.3 × 3.3 × 2.0 mm with a 5.5 mm overall
lead span. Its 285 Ω winding and 1.4 mA maximum DC rating would need
electrical verification even if it cleared the frame. Both [DigiKey](https://www.digikey.com/en/products/detail/panasonic-industry/ELT-3KN101C/19244147)
and [Mouser](https://au.mouser.com/ProductDetail/Panasonic/ELT-3KN101C?qs=nho8PGNfA6o6bDr%2FbxxdTg%3D%3D)
list it as obsolete. Check the [Panasonic catalog](https://industrial.panasonic.com/cdbs/www-data/pdf/AGI0000/AGI0000CE1.pdf)
for winding specifications and the [discontinuation notice](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5545/PDN.PG13207.09.07.2023.pdf)
before considering old stock. The [Bourns SDR0503-103JL](https://www.digikey.com/en/products/detail/bourns-inc/SDR0503-103JL/2563373)
is 10 mH but its 5 × 4.8 × 3 mm package exceeds the available space.
Neither is qualified for this footprint.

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
