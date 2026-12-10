# Clockinator V3 enclosure

Open [the Fusion assembly](clockinator-v3-assembly.f3d) to inspect the enclosure, controls, display and four lid fasteners in the component browser. [Preview](../renders/front-right.png) · [Switch plate supports](../renders/switch-plate-supports.png).

- [Assembly STEP](clockinator-v3-assembly.step) includes the display and closure hardware.
- [Printable parts STEP](clockinator-v3-parts.step) contains the ten printed solids.
- [Print files](clockinator-v3-print-files.zip) contains all ten STL files in millimetres. Each STL is also available individually in this directory.

The lower shell has four locating pins and four curved supports under the switch plate. Each corner of the lid has a removable nut keeper. Four M3 screws close the enclosure from below. See the [bill of materials](../BOM.md) and [assembly guide](../../docs/build-guide.md).

## Regenerate the exports

Run `case-v3/fusion-work/export_v3.py` with FreeCAD 1.1's bundled Python. The generator reads the STEP blanks from `case-v3/design-inputs/`, the amplifier STEP from `case-v3/`, and the local supplier files `case/esp32_Wroom_30pins_C-Type.STEP` and `case/WeAct-EpaperModule-3.7 Board 3D.step`. The supplier files must be provided separately for regeneration. Run `export_native_v3.py` inside Fusion to create the named F3D and `render_v3.py` with NumPy, trimesh and Pillow for the previews.
