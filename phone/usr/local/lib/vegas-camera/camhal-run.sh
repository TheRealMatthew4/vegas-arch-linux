#!/bin/sh
# Run as root on the phone, inside a private mount namespace (unshare -m): an Android camera program with a
# generated linker config. Nothing under /opt/android-full is changed; the mounts die with the process.
A=/opt/android-full
E="/system/bin/env LD_PRELOAD=/data/local/libpropshim-cam.so"
# /apex with the module list that Android's apexd would normally write
T=/run/vegas-cam-apex; mkdir -p $T; mount -t tmpfs tmpfs $T
L=$T/apex-info-list.xml
echo '<?xml version="1.0" encoding="utf-8"?><apex-info-list>' > $L
for d in $A/apex/*/; do
    n=$(basename $d)
    [ $n = com.google.android.media.swcodec_compressed ] && n=com.android.media.swcodec
    mkdir $T/$n; mount --rbind $d $T/$n
    echo "<apex-info moduleName=\"$n\" modulePath=\"/system/apex/$n.apex\" preinstalledModulePath=\"/system/apex/$n.apex\" versionCode=\"1\" versionName=\"\" isFactory=\"true\" isActive=\"true\"/>" >> $L
done
echo '</apex-info-list>' >> $L
mount --rbind $T $A/apex
mount -t tmpfs tmpfs $A/linkerconfig
chroot $A $E /apex/com.android.runtime/bin/linkerconfig --target /linkerconfig >/dev/null 2>&1
# let the settings shim load from /data/local
sed -i 's|^namespace\.default\.search\.paths .*|&\nnamespace.default.search.paths += /data/local|' $A/linkerconfig/ld.config.txt
sed -i 's|^\(namespace\.default\.permitted\.paths = \).*|&\nnamespace.default.permitted.paths += /data/local|' $A/linkerconfig/ld.config.txt
cp $A/linkerconfig/ld.config.txt /run/vegas-cam-ld.config.txt
# Programs shipped inside a module (software codecs) use the plain system linker instead
case "$1" in /apex/*) umount $A/linkerconfig; exec chroot $A $E LD_LIBRARY_PATH=/system/lib64:/system_ext/lib64:/apex/com.android.i18n/lib64:$(dirname $(dirname $1))/lib64 "$1" ;; esac
[ $# -eq 0 ] && E="$E:/data/local/libnosensor.so"   # the camera HAL only
exec chroot $A $E "${@:-/vendor/bin/hw/camerahalserver}"
