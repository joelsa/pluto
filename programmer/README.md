# Pluto programming fixture, revision 2

Program a revision 3 watch **LCD up**, outside the case. Four probes on
the removable PCB reach TEST, RESET, GND and VCC through the original
plastic frame. The Light, Mode and Alarm switches use three flat contacts
in the base because the frame partly covers the button half-holes.
A fourth base contact connects P12 to the fixture's passive piezo sounder.
The watch firmware controls the pitch and duration of the tones.

**Keep the CR2016, its metal clip and the case back out of the fixture.**
Keep the LCD, zebra strip and plastic frame together. Use one external
Spy-Bi-Wire debugger with **3.3 V power and logic only**.

The routed LCD window is 22.6 mm wide and up to 13.4 mm tall. A small
step at the lower left leaves room for the VCC probe. Look straight down
through the window for the clearest view.

| LCD window | Assembled fixture |
| --- | --- |
| ![Fixture CAD view showing the window and three buttons](fixture.png) | ![Complete fixture on its four feet](assembly.png) |
| **Exploded view** | **Lower deck** |
| ![Watch and LCD between the upper PCB and the base](exploded.png) | ![Adjustable stops and lower contact positions](holder/deck.png) |

These CAD views show the bare P12 pad option. The LCD and two plastic bearing surfaces are estimates.
The lower probes are shown compressed. The wiring harness and shunt are
omitted. **Check your frame against the [1:1 alignment sheet](holder/alignment.pdf)**
before ordering or soldering probes. The design has passed digital checks.
Physical fit, programming and sound output have yet to be tested.

## Order and print

- [KiCad 10 project](pluto-jig.kicad_pro), [schematic PDF](production/pluto-jig.pdf)
  and [assembled STEP model](holder/fixture.step)
- [Fixture Gerbers and drills](production/pluto-jig.zip). Order one
  80 × 68 mm, 1.6 mm, two-layer FR-4 board with 1 oz copper, green mask,
  white legend, ENIG and tented vias. This board has a routed display
  window and **no castellations**. The watch has a separate fabrication ZIP.
- [PCB parts list](production/parts.csv) and [component locations](production/placement.pdf).
  For optional top-side SMT, [BOM](production/SMT-BOM.csv) and
  [placement file](production/SMT-CPL.csv) cover eight 0805 passives and D1.
  Hand-fit BZ1, the switches, connectors and probes. Cut a C2337 strip
  into two 4-pin sections for J2 and J3 and a 3-pin section for JP1.
- [Print the complete 15-piece set](holder/print-set.3mf) in millimetres.
  The plate uses about 116 × 100 mm. If using separate STLs instead, print
  one [deck](holder/deck.stl), one [P12 sleeve](holder/sleeve.stl),
  one [temporary gauge](holder/gauge.stl)
  and four each of [jaw](holder/jaw.stl), [foot](holder/foot.stl) and
  [spacer](holder/spacer.stl). Use the supplied orientations, 0.15–0.20 mm
  layers, at least three walls, and PLA or PETG. Check dimensions after
  printing, especially the small bores and the four locator bosses.

### Additional hardware

| Qty | Item | Use |
| --- | --- | --- |
| 4 | P50-B1, pointed, 0.68 mm barrel, nominal 16.35 mm long | TP1–TP4, also listed in the PCB parts list |
| 3 or 4 | P50-G2, **0.90 mm flat head**, nominal 16.55 mm long | Three buttons plus one for bare P12 |
| 3 or 4 | R50-1W7 wired receptacles, nominal 0.86 mm body | One per lower probe |
| 1 set | Flat-ended M3 × 12 brass screw, two M3 nuts and a small wire lug | Alternative for P12 with the donor spring attached |
| 1 | Four-position 2.54 mm female housing and contacts, or four female jumper leads | Removable J3 cable |
| 1 | 2.54 mm shunt, e.g. [C100114](https://www.lcsc.com/product-detail/C100114.html) | JP1 |
| 4 each | M3 × 45 socket-head bolts, M3 nuts, 9 mm OD insulating washers, open M3 thumb nuts | Feet and lift-off PCB |
| 4 each | M3 × 10 socket-head screws and M3 nuts | Sliding jaws |
| 2 + 4 | M3 × 12 flat-ended nylon set screws and four nylon nuts | Adjustable upper stops |

The P50 variants differ between vendors. Match the [probe and socket
drawing](https://www.pinconnector.com/wp-content/uploads/2026/05/P50.pdf)
and [G2 head dimensions](https://shop.cpu.com.tw/product/47473/info/).
Prefer low spring force. Check that the selected parts allow at least
1.25 mm working travel. No LCSC number has been verified for these exact
probe variants. Buy by geometry and measure free projection after assembly.

## Assemble the fixture

1. **Orient the deck.** Put the offset mounting hole at the upper left and
   the P12 bore and crystal recess at the bottom. Clear the small pilot
   bores straight through. Fit the M3 nuts in the four hex pockets underneath.
   Set each jaw in its channel with the small end toward the centre and
   start its M3 × 10 screw loosely. Each jaw slides independently. The
   geometric width and height adjustment is roughly 23–29 mm. The assembled
   model starts at 26.0 × 25.6 mm.
2. **Fit the feet.** Pass each M3 × 45 bolt up through the recessed base
   of a foot and through the deck. Tighten a plain nut on top of the deck.
   Drop a spacer over each stud with the recess over the nut. The small
   4.8 mm boss points up into the 5.1 mm PCB hole. Check the four shoulders
   are level, 10.60 mm above the deck. Use washers and thumb nuts above
   the PCB. The top must lift straight off without the studs turning.
3. **Wire the button contacts.** Fit a wired socket into each button counterbore
   from the top, routing the leads down. Start with a small drill and
   finish to the fit of your actual sockets, nominally 0.90 mm. Insert
   the flat probes and set each free face **1.10 mm above the deck**.
   Secure the stationary receptacles from below after checking alignment.
   Keep adhesive off the moving parts. Leave a service loop and route
   the leads around the lower edge to J3, clear of the jaws and feet.
   Fit the fourth wire using the [P12 instructions](#piezo-contact-at-p12).
4. **Install the upper probes before the other through-hole parts.** Place
   the gauge on a flat hard surface with its clipped corner at the upper
   left. Align H5/H6 and the four probe holes with the bare PCB, silkscreen
   up. The gauge is 11.25 mm tall. Clear the four guide bores to 0.95 mm
   and check that all barrels slide freely. Drop the probes tip first through
   the 0.80 mm PCB holes onto the surface below the gauge. Keep them square
   and unloaded. Tack only the stationary barrels from the top with brief
   heat. Lift off the gauge and verify free travel and **11.25 mm projection
   below the PCB**. That gives 1.25 mm nominal compression against the
   0.60 mm watch PCB. Fit the remaining parts. **Trim both BZ1 leads to
   1.5 mm below the PCB** so the deck clears them. Leave the sound port open.
5. **Set the hold-downs.** Fit the two nylon screws at H5 and H6 with one
   nut above and one below the PCB. Start with the screws backed off.
   The nominal distance from the PCB underside to a screw tip is
   10.60 mm minus the measured height of the bearing surface above the
   deck. Adjust each independently to just touch rigid plastic. If a tip
   would bear on glass, a component or a void, stop and adapt the support.
   The screws must never press on the display.

### Piezo contact at P12

The 3.30 mm bore beside the crystal recess takes one of two contacts.
Connect the selected contact to **B**, the rightmost pin of J3.

- **Bare P12 pad.** Push the printed sleeve up from underneath the deck.
  Seat the flange against the underside with its flat edge toward Alarm.
  The offset hole points the probe at the wide spring pad. Fit the fourth
  R50 socket through the sleeve from above. Set the flat P50 tip 1.10 mm
  above the deck at rest. Secure the sleeve and socket after checking fit.
- **Spring already soldered to P12.** Leave out the sleeve and fourth pogo.
  Centre and bond an M3 nut to the underside around the bore. Keep the
  threads clear. Thread a brass screw up through the nut with a second
  nut and wire lug on the outside. Its flat end replaces the contact on
  the case back. Start with the screw recessed beyond the free length of
  the spring. Adjust it with power disconnected until the spring just makes
  reliable contact. Lock the second nut against the lug and fixed nut.
  Check that the spring enters the bore freely and the watch lies flat.
  Never let the screw press directly against the watch PCB.

Use the [TDK PS1240P02BT](https://product.tdk.com/en/search/sw_piezo/sw_piezo/piezo-buzzer/info?part_no=PS1240P02BT)
at BZ1 ([LCSC C76871](https://www.lcsc.com/product-detail/C76871.html)).
This externally driven piezo has a 4 kHz sound pressure rating. An active
buzzer would generate its own pitch. D1 clamps the watch coil's flyback.
Its **cathode stripe faces BZ1**, to the right in the top view. R4 pulls
P12 high between pulses even if the donor coil is absent. C3 blocks DC and
R5 discharges the piezo. The sound level and waveform will differ from the
original case back. Use this setup to check firmware tones. Check the coil's
peak voltage separately with the original piezo connected.

### Contact map

| Fixture | Watch contact | Function |
| --- | --- | --- |
| TP1 | P3 | TEST / SBWTCK |
| TP2 | P4 | RESET / SBWTDIO |
| TP3 | P13 | GND |
| TP4 | P14 | Target supply |
| J3 pin 1, one dot | P5, upper left | Light, PJ.0 |
| J3 pin 2, two dots | P6, lower left | Mode, PJ.2 |
| J3 pin 3, three dots | P7, lower right | Alarm, P9.4 |
| J3 pin 4, B | P12, beside the crystal | Watch buzzer drive, Q1 collector |

J3 reads **L M A B** from left to right with the ribbon connector at the
top. Each normally open switch connects the matching rear probe to
V_TARGET through 1 kΩ. The firmware configures the watch inputs with
pull-downs. The button contacts are active high.

## Seat a watch and program it

1. With **all power disconnected**, set the module on the deck. The PCB
   rear face must lie flat. Check the frame bosses, spring and crystal
   clear the reliefs. Slide the jaws to touch the frame lightly and tighten.
   Centre the four access holes under the probes. Bring the top straight
   down and watch for binding. Verify that both nylon tips touch plastic
   and the board seats on all four spacers. Tighten the four corners evenly.
   Avoid using the nuts to force a misaligned probe through the frame.
2. Before inserting JP1, check each probe path for continuity, and check
   that V_TARGET and GND are free of shorts. Confirm the three button probes
   are clear of the adjacent battery pads and that pressing each button
   gives about 1 kΩ to the supply on the unloaded fixture. Test one
   connection at a time. Check continuity between B and P12 with the watch
   seated. If the jaw alignment changes, recheck all contacts.
3. **Connect one debugger only.** The data and clock lines are shared.
   The POWER shunt selects the supply only. Use regulated **3.3 V power
   and logic only**. There is no regulator or level translator on this board.

| Programmer | JP1 position | Wiring |
| --- | --- | --- |
| MSP-FET | 2–3, centre to FET | J1 pin 1 DATA, 2 VCC TOOL, 7 TEST, 9 GND. Pin 4 VCC TARGET is open. |
| LaunchPad or jumper leads | 1–2, J2 to centre | J2 pins 1–4 are D / SBWTDIO, T / SBWTCK, − / GND, + / regulated supply. Isolate the LaunchPad's onboard target first. |

4. Select **two-wire Spy-Bi-Wire** and the MSP430FR6972 in your tool.
   Start by reading the device ID. After programming, check the LCD,
   all three switches and a short melody with sound enabled. If silent,
   disconnect power and check P12 contact, cable order and D1 polarity.
   Disconnect power before changing the shunt, lifting
   the top or refitting the cell. The 14-pin wiring follows
   [TI SLAU278AH, Figure 2-3](https://www.ti.com/lit/ug/slau278ah/slau278ah.pdf#page=23).

## Rebuild and verify

With the standard KiCad 10 libraries installed, run these from the repository root.

```sh
python3 programmer/export.py
python3 programmer/holder/build.py
python3 programmer/holder/check_fit.py
```

The first command checks ERC, DRC and schematic parity and exports the PCB.
The second uses Python 3.12 and build123d 0.10 to regenerate the STLs, 3MF and
STEP and check component interference. The third also needs Shapely and
trimesh. It compares both Gerber ZIPs with the modeled hole positions, checks
the watch mask openings, header nets and probe locations, and verifies the
STL volumes and 3MF print layout. The preview images and paper template are revision-specific.
Recheck them whenever the contact geometry changes.
