# Build guide

[Back to the project](../README.md) · [Print settings](printing.md) · [Flash the firmware](firmware.md)

This is a prototype assembly guide. The full hardware setup has not yet been validated. Confirm fit and module dimensions before printing the complete set.

## Hardware

The firmware is intended for a compatible ESP32 board connected to:

- a **3.7-inch GDEY037T03 black-and-white e-paper display**;
- an I²S audio amplifier and speaker;
- one or more NFC tags for the phone drop-off and morning checkpoints.

[Wiring diagram](design/clockinator-wiring.svg) · [PNG version](design/clockinator-wiring.svg)

Pins defined by the firmware:

| Function | ESP32 GPIO |
| --- | ---: |
| E-paper CS | 5 |
| E-paper DC | 16 |
| E-paper RST | 17 |
| E-paper BUSY | 4 |
| I²S BCLK | 26 |
| I²S LRC / WS | 25 |
| I²S data to amplifier | 27 |

Check the power requirements and exact pinout of your modules before wiring. The repository does not prescribe a specific ESP32 board or amplifier model.

The bill of materials models a 30-pin ESP32 WROOM board with USB-C, a MAX98357A amplifier
and three Gateron KS-33 switches. Its mounting assumptions must be checked
against the parts you actually buy.

The current shell places the supplied ESP32 PCB 0.9 mm clear of the rear
wall. Its supports were moved 1.5 mm inward to remove the former PCB-edge
relief and keep all four bearing faces level. Check that your actual USB cable reaches the
connector through the opening before completing assembly.

### Buttons and light

| Function | Firmware wiring |
| --- | --- |
| Stop | GPIO32 to GND; internal pull-up enabled |
| Snooze | GPIO33 to GND; internal pull-up enabled |
| Light button | GPIO21 to GND; internal pull-up enabled |
| RGB LED | Red GPIO13, green GPIO12, blue GPIO14; one series resistor per colour as listed in the BOM |

The default firmware uses `LIGHT_COMMON_ANODE = false`. Match the LED's common
connection and this constant to your actual LED. The physical light switch toggles the RGB light. The bill of materials's
light-sensor module is not integrated into the
enclosure or needed for the current light control.

## Assembly sequence

1. Check the [BOM](../case-v3/BOM.md), measure the actual display, board and speaker, and print fit-test parts using the [print guide](printing.md).
2. Build and [flash the firmware](firmware.md) before enclosing the electronics. Confirm the board starts and advertises over BLE.
3. With power disconnected, fit the ESP32, amplifier and speaker to their supports. Fit the board nuts from below. Screw lengths are model estimates; check engagement and clearance against the boards.
4. Wire the display, amplifier, switches and LED from the tables above and the module manufacturers' pinouts. Keep wires clear of the switch travel, screw columns and lid posts. The plate no longer has cable notches; route wires through the remaining enclosure volume.
5. Slide the display into its guides, prepare the switch plate and keys, and check that every key moves freely. The lid retains the display from above.
6. Turn the detached lid over. Slide each closure nut and its keeper in from the side. Insert the M3 x 12 keeper screw from the open face of the lid, with the head recessed in the foot. Hold the keeper nut from the side with slim pliers or a slim 5.5 mm open-ended wrench and tighten the screw.
7. Position the switch plate on its four pins and lower the lid. Fit the four M3 x 12 closure screws from below and check key travel.
8. Power the device, [pair the Android app](android.md), create a test routine and verify sound, Stop and Snooze. Check reconnect and power-cycle behaviour before relying on the clock for a morning alarm.

This sequence has not yet been validated on a complete physical assembly.

### Enclosure and phone dock prototypes

The current **v3 enclosure** has a removable lid, three low-profile keys, an e-paper window and an open LED visor. The [v3 bill of materials](../case-v3/BOM.md) lists electronics, fasteners and printable parts. [STL and CAD files](../case-v3/output/) include the shell, lid, switch plate, keys and four nut keepers. Fit, screw lengths, wiring and lighting still need validation on an assembled prototype.

These are **CAD renders of the enclosure**, not photographs of an assembled device.

| Front-left | Front-right |
| --- | --- |
| ![Clockinator enclosure, front-left CAD render](../case-v3/renders/front-left.png) | ![Clockinator enclosure, front-right CAD render](../case-v3/renders/front-right.png) |

| Top and controls | Rear | Side |
| --- | --- | --- |
| ![Clockinator top and three keys](../case-v3/renders/top.png) | ![Clockinator rear CAD render](../case-v3/renders/rear.png) | ![Clockinator side CAD render](../case-v3/renders/side.png) |

The [earlier design files](../case-v2/output/) remain available for reference.

The horizontal L-shaped dock combines a phone platform with space for a Qi driver and an NFC tag. These black renders show the dock without a phone; the underside has four recessed seats for adhesive rubber feet. The [dock guide](../case-dock/README.md) covers the latest scripts, STL files and measurements that still need checking.

![Black L-shaped phone dock without a phone, front view](../assets/renders/dock-L-black-front.png)

![Black L-shaped phone dock without a phone, rear and USB-side view](../assets/renders/dock-L-black-rear.png)

