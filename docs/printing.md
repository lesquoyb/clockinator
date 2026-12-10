# Printing the enclosure

[Back to the project](../README.md) · [Build guide](build-guide.md) · [Parts list](../case-v3/BOM.md)

The STL files in [`case-v3/output/`](../case-v3/output/) use **millimetres**.
Print at **100% scale**. These are starting settings for prototype trials,
not a validated print profile. Printer tolerances and the actual switches,
display and electronics still need a fit check.

## Parts and orientation

| Part | File | Placement / checks |
| --- | --- | --- |
| Shell | `shell.stl` | Floor on the bed; inspect the rear openings and nut pockets in layer preview |
| Lid | `lid.stl` | Inspect the visor, LED chamber and diffuser slot; choose support placement locally without filling functional slots |
| Switch plate | `switch-plate.stl` | Prefer the broad flat skin on the bed, with the reinforcing ribs facing up; flip the supplied STL in the slicer if needed to avoid bridging the skin between ribs |
| Keys | `key-light.stl`, `key-stop.stl`, `key-snooze.stl` | The export flips the keys onto their top faces; check the recessed symbols and stem cavities in preview |
| Nut keepers | Four corner-specific `keeper-*.stl` files | Use opaque filament and check the nut seat and screw bore in the slicer |

## Starting settings

| Setting | Suggested first trial |
| --- | --- |
| Nozzle | 0.4 mm |
| Layer height | 0.20 mm for shell/lid; 0.16–0.20 mm for keys and plate |
| Walls | 3 perimeters |
| Infill | 15–20% for shell and lid; inspect thin regions rather than relying on infill alone |
| Supports | Determine from layer preview for each orientation; avoid supports inside switch clips, nut pockets and the keeper bores |
| Temperature / cooling | Use the filament manufacturer's range and a calibrated printer profile |
| Material | Opaque filament for shell/lid. PLA is a reasonable fit-test material; final material choice depends on measured operating temperature |

Do not apply a global scale correction to make one pocket fit: this also
changes screw spacing and the display opening. Calibrate extrusion and
dimensional compensation first, then adjust an individual CAD clearance if
measurements establish that it is necessary.

## Before printing the full enclosure

1. Print the plate and one key. Check the real KS33 switch clips, stem fit and free travel.
2. Inspect the shell/lid layer preview: no unexpected recesses, isolated islands or support material trapped in channels.
3. Check screw/nut pockets with the actual fasteners, and verify the display and board dimensions against the BOM.
4. Record material, printer, slicer version, profile and measured fit. Update this guide when a complete assembly has been tested.
