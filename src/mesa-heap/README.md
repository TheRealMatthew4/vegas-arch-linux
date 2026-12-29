# More geometry memory for the Mali graphics driver

Mesa's Panfrost driver gives each program a fixed 128 MB for the geometry of a scene on Mali chips without CSF, such as this phone's G57. A scene that needs more fails on every frame: parts of the picture are missing, the kernel log fills with `js fault, js=1, status=OOM`, and the whole desktop crawls.

`vegas-mesa-heap` raises the limit to 512 MB. The memory is only taken when a program needs it; ordinary apps still use about 11 to 14 MB.

| FurMark 2.11, OpenGL | 128 MB | 512 MB |
|---|---|---|
| 320 × 180 | errors on every frame | no errors, 8 fps |
| about 1280 × 692 | not measured | no errors, 4 fps |
| "knot" test | errors on every frame | still errors; not enough at 1 GB either |

A program this heavy still makes the phone slow, because everything shares one graphics chip. [`src/force-close`](../force-close) closes it.

## How
Mesa has no setting for this, so the tool changes one number in the installed library. It does so only if exactly one place in the file is that call, and leaves the file alone otherwise.

- The phone's own Mesa is changed in `/usr/lib`, with the original in `/var/lib/vegas-mesa-heap`. A pacman hook does it again after updates.
- Flatpak's files are not touched. Changed copies are used through `FLATPAK_GL_DRIVERS=host:default`, and made again after updates.

`install.sh` installs it, `vegas-mesa-heap status` shows the state, and `vegas-mesa-heap undo` goes back. Tried with Mesa 26.3.1 (Arch) and 26.2.8 (Flatpak) on one phone.

If you build Mesa yourself, change the size of the "Tiler heap" in `src/gallium/drivers/panfrost/pan_device.c` instead.
