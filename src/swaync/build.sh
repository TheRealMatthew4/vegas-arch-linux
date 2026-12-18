#!/bin/sh
# Cross-build the patched swaync on the PC.  data/*.c and protocols/*.c come from the phone's meson build.
set -eu
cd "$(dirname "$0")"; D=$PWD; H=$D/hostvala; SR=$HOME/vegas-arch-linux/panfrost-work/panvk-build/sysroot
export LD_LIBRARY_PATH=$H/usr/lib64:$H/usr/lib64/vala-0.56
S=$D/swaync/src; rm -rf obj; mkdir -p obj/c
FILES=$(python3 -c '
import json
for c in json.load(open("swaync/build/compile_commands.json")):
    cmd = c["command"]
    if cmd.startswith("valac") and "src/swaync.p " in cmd:
        print(" ".join(w for w in cmd.split() if w.startswith("../src/") and w.endswith(".vala")))
')
PKGS="--pkg libpulse-mainloop-glib --pkg libpulse --pkg wayland-client --pkg gee-0.8 --pkg posix --pkg libadwaita-1 --pkg json-glib-1.0 --pkg gtk4-wayland --pkg gtk4 --pkg gio-unix-2.0 --pkg gio-2.0 --pkg gtk4-layer-shell-0"
"$H/usr/bin/valac" -C --vapidir="$D/vala/vapi" --vapidir="$H/usr/share/vala-0.56/vapi" --directory="$D/obj/c" \
    --basedir="$S" -D WANT_SCRIPTING -D HAVE_PULSE_AUDIO $PKGS --gresources=swaync/data/sway_notification_center.gresource.xml \
    --gresourcesdir=swaync/build/data/style --gresourcesdir=swaync/build/data --gresourcesdir=swaync/data \
    --target-glib=2.82 swaync/protocols/xdg-activation-v1.vapi $(for f in $FILES; do echo "swaync/${f#../}"; done) swaync/build/src/constants.vala
export PKG_CONFIG_LIBDIR=$SR/usr/lib/pkgconfig:$SR/usr/share/pkgconfig PKG_CONFIG_SYSROOT_DIR=$SR
P="libpulse-mainloop-glib libpulse wayland-client gee-0.8 libadwaita-1 json-glib-1.0 gtk4-wayland gtk4 gio-unix-2.0 gio-2.0 gtk4-layer-shell-0"
CC="clang --target=aarch64-unknown-linux-gnu --sysroot=$SR --gcc-toolchain=$SR/usr"
i=0
for c in $(find obj/c -name '*.c') swaync/build/data/sway_notification_center-resources.c swaync/build/protocols/xdg-activation-protocol.c; do
    i=$((i+1)); $CC -O2 -w -Wno-int-conversion -Wno-incompatible-function-pointer-types -Iswaync/build/protocols -Iswaync/build/data -isystem $D/extra/usr/lib/graphene-1.0/include -isystem $D/extra/usr/lib/glib-2.0/include $(pkg-config --cflags $P) -c "$c" -o obj/$i.o &
done
wait
$CC -fuse-ld=lld obj/*.o -o obj/swaync $(pkg-config --libs $P) -lm
llvm-strip obj/swaync
