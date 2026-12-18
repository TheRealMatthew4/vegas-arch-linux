#!/bin/bash
# Builds panfrost.ko and gpu-sched.ko against the running phone kernel. Changes nothing outside this folder.
set -euo pipefail
BASE=$HOME/vegas-arch-linux; W=$BASE/panfrost-work
export PATH="$BASE/kernel/clang/bin:$BASE/build-tools/bin:$PATH" LD_LIBRARY_PATH="$BASE/build-tools/lib64"
# CRCs of the clock functions come from the stock module that exports them
for s in bringup power_ctrl_enable power_control set_ocl_timestamp commit get_cur_freq get_opp_num get_freq_by_idx; do
  crc=$(llvm-nm $BASE/stock/vendor_dlkm_a.d/lib/modules/mtk_gpufreq_wrapper.ko | awk -v n="__crc_gpufreq_$s" '$3==n{print $1}')
  printf '0x%s\tgpufreq_%s\tmtk_gpufreq_wrapper\tEXPORT_SYMBOL_GPL\t\n' "${crc: -8}" "$s"
done > $W/gpufreq.symvers
make -C $BASE/kernel/src O=$BASE/kernel/out ARCH=arm64 LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu- \
  KBUILD_EXTRA_SYMBOLS=$W/gpufreq.symvers M=$W/module -j"$(nproc)" modules
