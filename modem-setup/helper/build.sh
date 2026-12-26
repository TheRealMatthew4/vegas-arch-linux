#!/bin/sh
# SPDX-License-Identifier: MIT
# Only needed if you do not want the prebuilt file. NDK=/path/to/android-ndk ./build.sh
set -e
: "${NDK:?set NDK to an unpacked Android NDK}"
cd "$(dirname "$0")"
"$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android34-clang" -shared -fPIC -O2 -o ../prebuilt/libmodemprops.so modemprops.c
