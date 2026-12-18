cmd_$HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.o := clang -Wp,-MMD,$HOME/vegas-arch-linux/src/sleep/btif-delay/.vegas_btif_delay.o.d -nostdinc -isystem $HOME/vegas-arch-linux/kernel/clang/lib64/clang/14.0.7/include -I$HOME/vegas-arch-linux/kernel/src/arch/arm64/include -I./arch/arm64/include/generated -I$HOME/vegas-arch-linux/kernel/src/include -I./include -I$HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi -I./arch/arm64/include/generated/uapi -I$HOME/vegas-arch-linux/kernel/src/include/uapi -I./include/generated/uapi -include $HOME/vegas-arch-linux/kernel/src/include/linux/compiler-version.h -include $HOME/vegas-arch-linux/kernel/src/include/linux/kconfig.h -include $HOME/vegas-arch-linux/kernel/src/include/linux/compiler_types.h -D__KERNEL__ --target=aarch64-linux-gnu -fintegrated-as -Werror=unknown-warning-option -Werror=ignored-optimization-argument -mlittle-endian -DKASAN_SHADOW_SCALE_SHIFT= -Qunused-arguments -fmacro-prefix-map=$HOME/vegas-arch-linux/kernel/src/= -Wall -Wundef -Werror=strict-prototypes -Wno-trigraphs -fno-strict-aliasing -fno-common -fshort-wchar -fno-PIE -Werror=implicit-function-declaration -Werror=implicit-int -Werror=return-type -Wno-format-security -std=gnu89 -mgeneral-regs-only -DCONFIG_CC_HAS_K_CONSTRAINT=1 -Wno-psabi -fno-asynchronous-unwind-tables -fno-unwind-tables -mbranch-protection=pac-ret+leaf+bti -Wa,-march=armv8.5-a -DARM64_ASM_ARCH='"armv8.5-a"' -ffixed-x18 -DKASAN_SHADOW_SCALE_SHIFT= -fno-delete-null-pointer-checks -Wno-frame-address -Wno-address-of-packed-member -O2 -Wframe-larger-than=2048 -fstack-protector-strong -Werror -Wno-gnu -mno-global-merge -Wno-unused-but-set-variable -Wno-unused-const-variable -fno-omit-frame-pointer -fno-optimize-sibling-calls -ftrivial-auto-var-init=zero -enable-trivial-auto-var-init-zero-knowing-it-will-be-removed-from-clang -fno-stack-clash-protection -g -gdwarf-4 -fsanitize=shadow-call-stack -fno-lto -flto=thin -fsplit-lto-unit -fvisibility=default -fsanitize=cfi -fsanitize-cfi-cross-dso -fno-sanitize-cfi-canonical-jump-tables -fno-sanitize-trap=cfi -fno-sanitize-blacklist -Wdeclaration-after-statement -Wvla -Wno-pointer-sign -Wno-array-bounds -fno-strict-overflow -fno-stack-check -Werror=date-time -Werror=incompatible-pointer-types -fno-builtin-wcslen -Wno-initializer-overrides -Wno-format -Wno-sign-compare -Wno-format-zero-length -Wno-pointer-to-enum-cast -Wno-tautological-constant-out-of-range-compare -Wno-unaligned-access -Wno-enum-compare-conditional -mstack-protector-guard=sysreg -mstack-protector-guard-reg=sp_el0 -mstack-protector-guard-offset=1504  -fsanitize=array-bounds -fsanitize=local-bounds -fsanitize-undefined-trap-on-error  -DMODULE  -DKBUILD_BASENAME='"vegas_btif_delay"' -DKBUILD_MODNAME='"vegas_btif_delay"' -D__KBUILD_MODNAME=kmod_vegas_btif_delay -c -o $HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.o $HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.c

source_$HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.o := $HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.c

deps_$HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.o := \
  $HOME/vegas-arch-linux/kernel/src/include/linux/compiler-version.h \
    $(wildcard include/config/CC_VERSION_TEXT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kconfig.h \
    $(wildcard include/config/CPU_BIG_ENDIAN) \
    $(wildcard include/config/BOOGER) \
    $(wildcard include/config/FOO) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/compiler_types.h \
    $(wildcard include/config/HAVE_ARCH_COMPILER_H) \
    $(wildcard include/config/CC_HAS_ASM_INLINE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/compiler_attributes.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/compiler-clang.h \
    $(wildcard include/config/ARCH_USE_BUILTIN_BSWAP) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/compiler.h \
    $(wildcard include/config/CFI_CLANG) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/delay.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kernel.h \
    $(wildcard include/config/PREEMPT_VOLUNTARY) \
    $(wildcard include/config/PREEMPT_DYNAMIC) \
    $(wildcard include/config/PREEMPT_) \
    $(wildcard include/config/DEBUG_ATOMIC_SLEEP) \
    $(wildcard include/config/SMP) \
    $(wildcard include/config/MMU) \
    $(wildcard include/config/PROVE_LOCKING) \
    $(wildcard include/config/TRACING) \
    $(wildcard include/config/FTRACE_MCOUNT_RECORD) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/stdarg.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/align.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/const.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/const.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/const.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/limits.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/limits.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/types.h \
    $(wildcard include/config/HAVE_UID16) \
    $(wildcard include/config/UID16) \
    $(wildcard include/config/ARCH_DMA_ADDR_T_64BIT) \
    $(wildcard include/config/PHYS_ADDR_T_64BIT) \
    $(wildcard include/config/64BIT) \
    $(wildcard include/config/ARCH_32BIT_USTAT_F_TINODE) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/types.h \
  arch/arm64/include/generated/uapi/asm/types.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/types.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/int-ll64.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/int-ll64.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/bitsperlong.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitsperlong.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/bitsperlong.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/posix_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/stddef.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/stddef.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/posix_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/posix_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/limits.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/linkage.h \
    $(wildcard include/config/FUNCTION_ALIGNMENT) \
    $(wildcard include/config/ARCH_USE_SYM_ANNOTATIONS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/stringify.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/export.h \
    $(wildcard include/config/MODVERSIONS) \
    $(wildcard include/config/MODULE_REL_CRCS) \
    $(wildcard include/config/HAVE_ARCH_PREL32_RELOCATIONS) \
    $(wildcard include/config/MODULES) \
    $(wildcard include/config/TRIM_UNUSED_KSYMS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/compiler.h \
    $(wildcard include/config/TRACE_BRANCH_PROFILING) \
    $(wildcard include/config/PROFILE_ALL_BRANCHES) \
    $(wildcard include/config/STACK_VALIDATION) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/rwonce.h \
    $(wildcard include/config/LTO) \
    $(wildcard include/config/AS_HAS_LDAPR) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/alternative-macros.h \
  arch/arm64/include/generated/asm/cpucaps.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/insn-def.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/brk-imm.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/rwonce.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kasan-checks.h \
    $(wildcard include/config/KASAN_GENERIC) \
    $(wildcard include/config/KASAN_SW_TAGS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kcsan-checks.h \
    $(wildcard include/config/KCSAN) \
    $(wildcard include/config/KCSAN_IGNORE_ATOMICS) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/linkage.h \
    $(wildcard include/config/ARM64_BTI_KERNEL) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/bitops.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/bits.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/bits.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/build_bug.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/typecheck.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/kernel.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/sysinfo.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/bitops.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/builtin-__ffs.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/builtin-ffs.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/builtin-__fls.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/builtin-fls.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/ffz.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/fls64.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/find.h \
    $(wildcard include/config/GENERIC_FIND_FIRST_BIT) \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/sched.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/hweight.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/arch_hweight.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/const_hweight.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/atomic.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/atomic.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/atomic.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/barrier.h \
    $(wildcard include/config/ARM64_PSEUDO_NMI) \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/barrier.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/cmpxchg.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/lse.h \
    $(wildcard include/config/ARM64_LSE_ATOMICS) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/atomic_ll_sc.h \
    $(wildcard include/config/CC_HAS_K_CONSTRAINT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/jump_label.h \
    $(wildcard include/config/JUMP_LABEL) \
    $(wildcard include/config/HAVE_ARCH_JUMP_LABEL_RELATIVE) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/jump_label.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/insn.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/alternative.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/init.h \
    $(wildcard include/config/STRICT_KERNEL_RWX) \
    $(wildcard include/config/STRICT_MODULE_RWX) \
    $(wildcard include/config/LTO_CLANG) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/atomic_lse.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/atomic/atomic-arch-fallback.h \
    $(wildcard include/config/GENERIC_ATOMIC64) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/atomic/atomic-long.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/atomic/atomic-instrumented.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/instrumented.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/instrumented-atomic.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/lock.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/instrumented-lock.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/non-atomic.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/le.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/byteorder.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/byteorder/little_endian.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/byteorder/little_endian.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/swab.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/swab.h \
  arch/arm64/include/generated/uapi/asm/swab.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/swab.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/byteorder/generic.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bitops/ext2-atomic-setbit.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kstrtox.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/log2.h \
    $(wildcard include/config/ARCH_HAS_ILOG2_U32) \
    $(wildcard include/config/ARCH_HAS_ILOG2_U64) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/math.h \
  arch/arm64/include/generated/asm/div64.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/div64.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/minmax.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/panic.h \
    $(wildcard include/config/PANIC_TIMEOUT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/printk.h \
    $(wildcard include/config/MESSAGE_LOGLEVEL_DEFAULT) \
    $(wildcard include/config/CONSOLE_LOGLEVEL_DEFAULT) \
    $(wildcard include/config/CONSOLE_LOGLEVEL_QUIET) \
    $(wildcard include/config/EARLY_PRINTK) \
    $(wildcard include/config/PRINTK) \
    $(wildcard include/config/PRINTK_INDEX) \
    $(wildcard include/config/DYNAMIC_DEBUG) \
    $(wildcard include/config/DYNAMIC_DEBUG_CORE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kern_levels.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/ratelimit_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/param.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/param.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/param.h \
    $(wildcard include/config/HZ) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/param.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/spinlock_types.h \
    $(wildcard include/config/PREEMPT_RT) \
    $(wildcard include/config/DEBUG_LOCK_ALLOC) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/spinlock_types_raw.h \
    $(wildcard include/config/DEBUG_SPINLOCK) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/spinlock_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/qspinlock_types.h \
    $(wildcard include/config/NR_CPUS) \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/qrwlock_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/lockdep_types.h \
    $(wildcard include/config/PROVE_RAW_LOCK_NESTING) \
    $(wildcard include/config/PREEMPT_LOCK) \
    $(wildcard include/config/LOCKDEP) \
    $(wildcard include/config/LOCK_STAT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rwlock_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/once_lite.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/static_call_types.h \
    $(wildcard include/config/HAVE_STATIC_CALL) \
    $(wildcard include/config/HAVE_STATIC_CALL_INLINE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched.h \
    $(wildcard include/config/VIRT_CPU_ACCOUNTING_NATIVE) \
    $(wildcard include/config/SCHED_INFO) \
    $(wildcard include/config/SCHEDSTATS) \
    $(wildcard include/config/FAIR_GROUP_SCHED) \
    $(wildcard include/config/RT_GROUP_SCHED) \
    $(wildcard include/config/RT_MUTEXES) \
    $(wildcard include/config/UCLAMP_TASK) \
    $(wildcard include/config/UCLAMP_BUCKETS_COUNT) \
    $(wildcard include/config/KMAP_LOCAL) \
    $(wildcard include/config/THREAD_INFO_IN_TASK) \
    $(wildcard include/config/SCHED_CORE) \
    $(wildcard include/config/CGROUP_SCHED) \
    $(wildcard include/config/PREEMPT_NOTIFIERS) \
    $(wildcard include/config/BLK_DEV_IO_TRACE) \
    $(wildcard include/config/PREEMPT_RCU) \
    $(wildcard include/config/TASKS_RCU) \
    $(wildcard include/config/TASKS_TRACE_RCU) \
    $(wildcard include/config/PSI) \
    $(wildcard include/config/MEMCG) \
    $(wildcard include/config/LRU_GEN) \
    $(wildcard include/config/COMPAT_BRK) \
    $(wildcard include/config/CGROUPS) \
    $(wildcard include/config/BLK_CGROUP) \
    $(wildcard include/config/PAGE_OWNER) \
    $(wildcard include/config/EVENTFD) \
    $(wildcard include/config/STACKPROTECTOR) \
    $(wildcard include/config/ARCH_HAS_SCALED_CPUTIME) \
    $(wildcard include/config/CPU_FREQ_TIMES) \
    $(wildcard include/config/VIRT_CPU_ACCOUNTING_GEN) \
    $(wildcard include/config/NO_HZ_FULL) \
    $(wildcard include/config/POSIX_CPUTIMERS) \
    $(wildcard include/config/POSIX_CPU_TIMERS_TASK_WORK) \
    $(wildcard include/config/KEYS) \
    $(wildcard include/config/SYSVIPC) \
    $(wildcard include/config/DETECT_HUNG_TASK) \
    $(wildcard include/config/IO_URING) \
    $(wildcard include/config/AUDIT) \
    $(wildcard include/config/AUDITSYSCALL) \
    $(wildcard include/config/DEBUG_MUTEXES) \
    $(wildcard include/config/TRACE_IRQFLAGS) \
    $(wildcard include/config/UBSAN) \
    $(wildcard include/config/UBSAN_TRAP) \
    $(wildcard include/config/BLOCK) \
    $(wildcard include/config/COMPACTION) \
    $(wildcard include/config/TASK_XACCT) \
    $(wildcard include/config/CPUSETS) \
    $(wildcard include/config/X86_CPU_RESCTRL) \
    $(wildcard include/config/FUTEX) \
    $(wildcard include/config/COMPAT) \
    $(wildcard include/config/PERF_EVENTS) \
    $(wildcard include/config/DEBUG_PREEMPT) \
    $(wildcard include/config/NUMA) \
    $(wildcard include/config/NUMA_BALANCING) \
    $(wildcard include/config/RSEQ) \
    $(wildcard include/config/TASK_DELAY_ACCT) \
    $(wildcard include/config/FAULT_INJECTION) \
    $(wildcard include/config/LATENCYTOP) \
    $(wildcard include/config/FUNCTION_GRAPH_TRACER) \
    $(wildcard include/config/KCOV) \
    $(wildcard include/config/UPROBES) \
    $(wildcard include/config/BCACHE) \
    $(wildcard include/config/VMAP_STACK) \
    $(wildcard include/config/LIVEPATCH) \
    $(wildcard include/config/SECURITY) \
    $(wildcard include/config/BPF_SYSCALL) \
    $(wildcard include/config/GCC_PLUGIN_STACKLEAK) \
    $(wildcard include/config/X86_MCE) \
    $(wildcard include/config/KRETPROBES) \
    $(wildcard include/config/ARCH_HAS_PARANOID_L1D_FLUSH) \
    $(wildcard include/config/RT_SOFTINT_OPTIMIZATION) \
    $(wildcard include/config/ARCH_TASK_STRUCT_ON_STACK) \
    $(wildcard include/config/PREEMPTION) \
    $(wildcard include/config/DEBUG_RSEQ) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/sched.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/current.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/pid.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rculist.h \
    $(wildcard include/config/PROVE_RCU_LIST) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/list.h \
    $(wildcard include/config/DEBUG_LIST) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/poison.h \
    $(wildcard include/config/ILLEGAL_POINTER_VALUE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rcupdate.h \
    $(wildcard include/config/TINY_RCU) \
    $(wildcard include/config/RCU_LAZY) \
    $(wildcard include/config/TASKS_RCU_GENERIC) \
    $(wildcard include/config/RCU_STALL_COMMON) \
    $(wildcard include/config/RCU_NOCB_CPU) \
    $(wildcard include/config/TASKS_RUDE_RCU) \
    $(wildcard include/config/TREE_RCU) \
    $(wildcard include/config/DEBUG_OBJECTS_RCU_HEAD) \
    $(wildcard include/config/HOTPLUG_CPU) \
    $(wildcard include/config/PROVE_RCU) \
    $(wildcard include/config/ARCH_WEAK_RELEASE_ACQUIRE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/irqflags.h \
    $(wildcard include/config/IRQSOFF_TRACER) \
    $(wildcard include/config/PREEMPT_TRACER) \
    $(wildcard include/config/DEBUG_IRQFLAGS) \
    $(wildcard include/config/TRACE_IRQFLAGS_SUPPORT) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/irqflags.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/ptrace.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/cpufeature.h \
    $(wildcard include/config/ARM64_PAN) \
    $(wildcard include/config/ARM64_SW_TTBR0_PAN) \
    $(wildcard include/config/ARM64_SVE) \
    $(wildcard include/config/ARM64_CNP) \
    $(wildcard include/config/ARM64_PTR_AUTH) \
    $(wildcard include/config/ARM64_MTE) \
    $(wildcard include/config/ARM64_DEBUG_PRIORITY_MASKING) \
    $(wildcard include/config/ARM64_BTI) \
    $(wildcard include/config/ARM64_TLB_RANGE) \
    $(wildcard include/config/ARM64_PA_BITS) \
    $(wildcard include/config/ARM64_HW_AFDBM) \
    $(wildcard include/config/ARM64_AMU_EXTN) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/cputype.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/sysreg.h \
    $(wildcard include/config/BROKEN_GAS_INST) \
    $(wildcard include/config/ARM64_PA_BITS_52) \
    $(wildcard include/config/ARM64_4K_PAGES) \
    $(wildcard include/config/ARM64_16K_PAGES) \
    $(wildcard include/config/ARM64_64K_PAGES) \
    $(wildcard include/config/KASAN_HW_TAGS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kasan-tags.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/hwcap.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/hwcap.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/bug.h \
    $(wildcard include/config/GENERIC_BUG) \
    $(wildcard include/config/BUG_ON_DATA_CORRUPTION) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/bug.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/asm-bug.h \
    $(wildcard include/config/DEBUG_BUGVERBOSE) \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/bug.h \
    $(wildcard include/config/BUG) \
    $(wildcard include/config/GENERIC_BUG_RELATIVE_POINTERS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/instrumentation.h \
    $(wildcard include/config/DEBUG_ENTRY) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/ptrace.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/sve_context.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/percpu.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/preempt.h \
    $(wildcard include/config/PREEMPT_COUNT) \
    $(wildcard include/config/TRACE_PREEMPT_TOGGLE) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/preempt.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/thread_info.h \
    $(wildcard include/config/GENERIC_ENTRY) \
    $(wildcard include/config/HAVE_ARCH_WITHIN_STACK_FRAMES) \
    $(wildcard include/config/HARDENED_USERCOPY) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/restart_block.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/time64.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/math64.h \
    $(wildcard include/config/ARCH_SUPPORTS_INT128) \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/math64.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/time64.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/time.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/time_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/errno.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/errno.h \
  arch/arm64/include/generated/uapi/asm/errno.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/errno.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/errno-base.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/thread_info.h \
    $(wildcard include/config/SHADOW_CALL_STACK) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/memory.h \
    $(wildcard include/config/ARM64_VA_BITS) \
    $(wildcard include/config/KASAN_SHADOW_OFFSET) \
    $(wildcard include/config/KASAN) \
    $(wildcard include/config/DEBUG_VIRTUAL) \
    $(wildcard include/config/EFI) \
    $(wildcard include/config/ARM_GIC_V3_ITS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sizes.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/page-def.h \
    $(wildcard include/config/ARM64_PAGE_SHIFT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mmdebug.h \
    $(wildcard include/config/DEBUG_VM) \
    $(wildcard include/config/DEBUG_VM_PGFLAGS) \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/memory_model.h \
    $(wildcard include/config/FLATMEM) \
    $(wildcard include/config/SPARSEMEM_VMEMMAP) \
    $(wildcard include/config/SPARSEMEM) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/pfn.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/stack_pointer.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/percpu.h \
    $(wildcard include/config/HAVE_SETUP_PER_CPU_AREA) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/threads.h \
    $(wildcard include/config/BASE_SMALL) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/percpu-defs.h \
    $(wildcard include/config/DEBUG_FORCE_WEAK_PER_CPU) \
    $(wildcard include/config/AMD_MEM_ENCRYPT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/bottom_half.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/lockdep.h \
    $(wildcard include/config/DEBUG_LOCKING_API_SELFTESTS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/smp.h \
    $(wildcard include/config/UP_LATE_INIT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/cpumask.h \
    $(wildcard include/config/CPUMASK_OFFSTACK) \
    $(wildcard include/config/DEBUG_PER_CPU_MAPS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/bitmap.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/string.h \
    $(wildcard include/config/BINARY_PRINTF) \
    $(wildcard include/config/FORTIFY_SOURCE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/err.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/overflow.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/string.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/string.h \
    $(wildcard include/config/ARCH_HAS_UACCESS_FLUSHCACHE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/smp_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/llist.h \
    $(wildcard include/config/ARCH_HAVE_NMI_SAFE_CMPXCHG) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/smp.h \
    $(wildcard include/config/ARM64_ACPI_PARKING_PROTOCOL) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/processor.h \
    $(wildcard include/config/KUSER_HELPERS) \
    $(wildcard include/config/ARM64_FORCE_52BIT) \
    $(wildcard include/config/HAVE_HW_BREAKPOINT) \
    $(wildcard include/config/ARM64_PTR_AUTH_KERNEL) \
    $(wildcard include/config/ARM64_TAGGED_ADDR_ABI) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/cache.h \
    $(wildcard include/config/ARCH_HAS_CACHE_LINE_SIZE) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/cache.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/mte-def.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kasan-enabled.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/static_key.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/android_vendor.h \
    $(wildcard include/config/ANDROID_VENDOR_OEM_DATA) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/android_kabi.h \
    $(wildcard include/config/ANDROID_KABI_RESERVE) \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/processor.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/vdso/processor.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/hw_breakpoint.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/virt.h \
    $(wildcard include/config/KVM) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/sections.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/sections.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/kasan.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/mte-kasan.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/pgtable-types.h \
    $(wildcard include/config/PGTABLE_LEVELS) \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/pgtable-nopud.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/pgtable-nop4d.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/pgtable-hwdef.h \
    $(wildcard include/config/ARM64_CONT_PTE_SHIFT) \
    $(wildcard include/config/ARM64_CONT_PMD_SHIFT) \
    $(wildcard include/config/ARM64_VA_BITS_52) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/pointer_auth.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/prctl.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/random.h \
    $(wildcard include/config/ARCH_RANDOM) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/once.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/random.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/ioctl.h \
  arch/arm64/include/generated/uapi/asm/ioctl.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/ioctl.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/ioctl.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/irqnr.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/irqnr.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/prandom.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/percpu.h \
    $(wildcard include/config/NEED_PER_CPU_EMBED_FIRST_CHUNK) \
    $(wildcard include/config/NEED_PER_CPU_PAGE_FIRST_CHUNK) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/siphash.h \
    $(wildcard include/config/HAVE_EFFICIENT_UNALIGNED_ACCESS) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/archrandom.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/arm-smccc.h \
    $(wildcard include/config/ARM64) \
    $(wildcard include/config/HAVE_ARM_SMCCC) \
    $(wildcard include/config/ARM) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/spectre.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/fpsimd.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/sigcontext.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rcutree.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/wait.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/spinlock.h \
  arch/arm64/include/generated/asm/mmiowb.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/mmiowb.h \
    $(wildcard include/config/MMIOWB) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/spinlock.h \
  arch/arm64/include/generated/asm/qspinlock.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/qspinlock.h \
  arch/arm64/include/generated/asm/qrwlock.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/qrwlock.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rwlock.h \
    $(wildcard include/config/PREEMPT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/spinlock_api_smp.h \
    $(wildcard include/config/INLINE_SPIN_LOCK) \
    $(wildcard include/config/INLINE_SPIN_LOCK_BH) \
    $(wildcard include/config/INLINE_SPIN_LOCK_IRQ) \
    $(wildcard include/config/INLINE_SPIN_LOCK_IRQSAVE) \
    $(wildcard include/config/INLINE_SPIN_TRYLOCK) \
    $(wildcard include/config/INLINE_SPIN_TRYLOCK_BH) \
    $(wildcard include/config/UNINLINE_SPIN_UNLOCK) \
    $(wildcard include/config/INLINE_SPIN_UNLOCK_BH) \
    $(wildcard include/config/INLINE_SPIN_UNLOCK_IRQ) \
    $(wildcard include/config/INLINE_SPIN_UNLOCK_IRQRESTORE) \
    $(wildcard include/config/GENERIC_LOCKBREAK) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rwlock_api_smp.h \
    $(wildcard include/config/INLINE_READ_LOCK) \
    $(wildcard include/config/INLINE_WRITE_LOCK) \
    $(wildcard include/config/INLINE_READ_LOCK_BH) \
    $(wildcard include/config/INLINE_WRITE_LOCK_BH) \
    $(wildcard include/config/INLINE_READ_LOCK_IRQ) \
    $(wildcard include/config/INLINE_WRITE_LOCK_IRQ) \
    $(wildcard include/config/INLINE_READ_LOCK_IRQSAVE) \
    $(wildcard include/config/INLINE_WRITE_LOCK_IRQSAVE) \
    $(wildcard include/config/INLINE_READ_TRYLOCK) \
    $(wildcard include/config/INLINE_WRITE_TRYLOCK) \
    $(wildcard include/config/INLINE_READ_UNLOCK) \
    $(wildcard include/config/INLINE_WRITE_UNLOCK) \
    $(wildcard include/config/INLINE_READ_UNLOCK_BH) \
    $(wildcard include/config/INLINE_WRITE_UNLOCK_BH) \
    $(wildcard include/config/INLINE_READ_UNLOCK_IRQ) \
    $(wildcard include/config/INLINE_WRITE_UNLOCK_IRQ) \
    $(wildcard include/config/INLINE_READ_UNLOCK_IRQRESTORE) \
    $(wildcard include/config/INLINE_WRITE_UNLOCK_IRQRESTORE) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/wait.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/refcount.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sem.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/sem.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/ipc.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/uidgid.h \
    $(wildcard include/config/MULTIUSER) \
    $(wildcard include/config/USER_NS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/highuid.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rhashtable-types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mutex.h \
    $(wildcard include/config/MUTEX_SPIN_ON_OWNER) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/osq_lock.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/debug_locks.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/workqueue.h \
    $(wildcard include/config/DEBUG_OBJECTS_WORK) \
    $(wildcard include/config/FREEZER) \
    $(wildcard include/config/SYSFS) \
    $(wildcard include/config/WQ_WATCHDOG) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/timer.h \
    $(wildcard include/config/DEBUG_OBJECTS_TIMERS) \
    $(wildcard include/config/NO_HZ_COMMON) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/ktime.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/time.h \
    $(wildcard include/config/POSIX_TIMERS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/time32.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/timex.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/timex.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/timex.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/arch_timer.h \
    $(wildcard include/config/ARM_ARCH_TIMER_OOL_WORKAROUND) \
  $HOME/vegas-arch-linux/kernel/src/include/clocksource/arm_arch_timer.h \
    $(wildcard include/config/ARM_ARCH_TIMER) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/timecounter.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/timex.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/time32.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/time.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/jiffies.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/jiffies.h \
  include/generated/timeconst.h \
  $HOME/vegas-arch-linux/kernel/src/include/vdso/ktime.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/timekeeping.h \
    $(wildcard include/config/GENERIC_CMOS_UPDATE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/clocksource_ids.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/debugobjects.h \
    $(wildcard include/config/DEBUG_OBJECTS) \
    $(wildcard include/config/DEBUG_OBJECTS_FREE) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/ipc.h \
  arch/arm64/include/generated/uapi/asm/ipcbuf.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/ipcbuf.h \
  arch/arm64/include/generated/uapi/asm/sembuf.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/sembuf.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/shm.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/page.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/personality.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/personality.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/getorder.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/shm.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/hugetlb_encode.h \
  arch/arm64/include/generated/uapi/asm/shmbuf.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/shmbuf.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/shmparam.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/shmparam.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/plist.h \
    $(wildcard include/config/DEBUG_PLIST) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/hrtimer.h \
    $(wildcard include/config/HIGH_RES_TIMERS) \
    $(wildcard include/config/TIME_LOW_RES) \
    $(wildcard include/config/TIMERFD) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/hrtimer_defs.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rbtree.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rbtree_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/seqlock.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/ww_mutex.h \
    $(wildcard include/config/DEBUG_RT_MUTEXES) \
    $(wildcard include/config/DEBUG_WW_MUTEX_SLOWPATH) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rtmutex.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/timerqueue.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/seccomp.h \
    $(wildcard include/config/SECCOMP) \
    $(wildcard include/config/HAVE_ARCH_SECCOMP_FILTER) \
    $(wildcard include/config/SECCOMP_FILTER) \
    $(wildcard include/config/CHECKPOINT_RESTORE) \
    $(wildcard include/config/SECCOMP_CACHE_DEBUG) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/seccomp.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/seccomp.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/unistd.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/unistd.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/unistd.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/seccomp.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/unistd.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/nodemask.h \
    $(wildcard include/config/HIGHMEM) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/numa.h \
    $(wildcard include/config/NODES_SHIFT) \
    $(wildcard include/config/NUMA_KEEP_MEMINFO) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/resource.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/resource.h \
  arch/arm64/include/generated/uapi/asm/resource.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/resource.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/resource.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/latencytop.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/prio.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/signal_types.h \
    $(wildcard include/config/OLD_SIGACTION) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/signal.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/signal.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/signal.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/signal.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/signal.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/signal-defs.h \
  arch/arm64/include/generated/uapi/asm/siginfo.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/siginfo.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/syscall_user_dispatch.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mm_types_task.h \
    $(wildcard include/config/ARCH_WANT_BATCHED_UNMAP_TLB_FLUSH) \
    $(wildcard include/config/SPLIT_PTLOCK_CPUS) \
    $(wildcard include/config/ARCH_ENABLE_SPLIT_PMD_PTLOCK) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/task_io_accounting.h \
    $(wildcard include/config/TASK_IO_ACCOUNTING) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/posix-timers.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/alarmtimer.h \
    $(wildcard include/config/RTC_CLASS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/task_work.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/rseq.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kcsan.h \
  arch/arm64/include/generated/asm/kmap_size.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/kmap_size.h \
    $(wildcard include/config/DEBUG_KMAP_LOCAL) \
  arch/arm64/include/generated/asm/delay.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/delay.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/device.h \
    $(wildcard include/config/ENERGY_MODEL) \
    $(wildcard include/config/GENERIC_MSI_IRQ_DOMAIN) \
    $(wildcard include/config/PINCTRL) \
    $(wildcard include/config/GENERIC_MSI_IRQ) \
    $(wildcard include/config/DMA_OPS) \
    $(wildcard include/config/DMA_DECLARE_COHERENT) \
    $(wildcard include/config/DMA_CMA) \
    $(wildcard include/config/SWIOTLB) \
    $(wildcard include/config/ARCH_HAS_SYNC_DMA_FOR_DEVICE) \
    $(wildcard include/config/ARCH_HAS_SYNC_DMA_FOR_CPU) \
    $(wildcard include/config/ARCH_HAS_SYNC_DMA_FOR_CPU_ALL) \
    $(wildcard include/config/DMA_OPS_BYPASS) \
    $(wildcard include/config/PM_SLEEP) \
    $(wildcard include/config/OF) \
    $(wildcard include/config/DEVTMPFS) \
    $(wildcard include/config/SYSFS_DEPRECATED) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/dev_printk.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/ratelimit.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/energy_model.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kobject.h \
    $(wildcard include/config/UEVENT_HELPER) \
    $(wildcard include/config/DEBUG_KOBJECT_RELEASE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sysfs.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kernfs.h \
    $(wildcard include/config/KERNFS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/idr.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/radix-tree.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/xarray.h \
    $(wildcard include/config/XARRAY_MULTI) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/gfp.h \
    $(wildcard include/config/CMA) \
    $(wildcard include/config/ZONE_DMA) \
    $(wildcard include/config/ZONE_DMA32) \
    $(wildcard include/config/ZONE_DEVICE) \
    $(wildcard include/config/CONTIG_ALLOC) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mmzone.h \
    $(wildcard include/config/FORCE_MAX_ZONEORDER) \
    $(wildcard include/config/MEMORY_ISOLATION) \
    $(wildcard include/config/SWAP) \
    $(wildcard include/config/TRANSPARENT_HUGEPAGE) \
    $(wildcard include/config/LRU_GEN_STATS) \
    $(wildcard include/config/MEMORY_HOTPLUG) \
    $(wildcard include/config/PAGE_EXTENSION) \
    $(wildcard include/config/DEFERRED_STRUCT_PAGE_INIT) \
    $(wildcard include/config/HAVE_MEMORYLESS_NODES) \
    $(wildcard include/config/SPARSEMEM_EXTREME) \
    $(wildcard include/config/HAVE_ARCH_PFN_VALID) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/pageblock-flags.h \
    $(wildcard include/config/HUGETLB_PAGE) \
    $(wildcard include/config/HUGETLB_PAGE_SIZE_VARIABLE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/page-flags-layout.h \
  include/generated/bounds.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/sparsemem.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mm_types.h \
    $(wildcard include/config/HAVE_ALIGNED_STRUCT_PAGE) \
    $(wildcard include/config/USERFAULTFD) \
    $(wildcard include/config/SPECULATIVE_PAGE_FAULT) \
    $(wildcard include/config/HAVE_ARCH_COMPAT_MMAP_BASES) \
    $(wildcard include/config/MEMBARRIER) \
    $(wildcard include/config/AIO) \
    $(wildcard include/config/MMU_NOTIFIER) \
    $(wildcard include/config/IOMMU_SUPPORT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/auxvec.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/auxvec.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/auxvec.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kref.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rwsem.h \
    $(wildcard include/config/RWSEM_SPIN_ON_OWNER) \
    $(wildcard include/config/DEBUG_RWSEMS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/completion.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/swait.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/uprobes.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/uprobes.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/debug-monitors.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/esr.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/probes.h \
    $(wildcard include/config/KPROBES) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/mmu.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/page-flags.h \
    $(wildcard include/config/ARCH_USES_PG_UNCACHED) \
    $(wildcard include/config/MEMORY_FAILURE) \
    $(wildcard include/config/PAGE_IDLE_FLAG) \
    $(wildcard include/config/THP_SWAP) \
    $(wildcard include/config/KSM) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/local_lock.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/local_lock_internal.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/memory_hotplug.h \
    $(wildcard include/config/ARCH_HAS_ADD_PAGES) \
    $(wildcard include/config/HAVE_ARCH_NODEDATA_EXTENSION) \
    $(wildcard include/config/MEMORY_HOTREMOVE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/notifier.h \
    $(wildcard include/config/TREE_SRCU) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/srcu.h \
    $(wildcard include/config/TINY_SRCU) \
    $(wildcard include/config/SRCU) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rcu_segcblist.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/srcutree.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rcu_node_tree.h \
    $(wildcard include/config/RCU_FANOUT) \
    $(wildcard include/config/RCU_FANOUT_LEAF) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/topology.h \
    $(wildcard include/config/USE_PERCPU_NUMA_NODE_ID) \
    $(wildcard include/config/SCHED_SMT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/arch_topology.h \
    $(wildcard include/config/GENERIC_ARCH_TOPOLOGY) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/topology.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/topology.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kobject_ns.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/stat.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/stat.h \
  arch/arm64/include/generated/uapi/asm/stat.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/stat.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/compat.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/compat.h \
    $(wildcard include/config/COMPAT_FOR_U64_ALIGNMENT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/task_stack.h \
    $(wildcard include/config/STACK_GROWSUP) \
    $(wildcard include/config/DEBUG_STACK_USAGE) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/magic.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kasan.h \
    $(wildcard include/config/KASAN_STACK) \
    $(wildcard include/config/KASAN_VMALLOC) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/stat.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/cpufreq.h \
    $(wildcard include/config/CPU_FREQ) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/topology.h \
    $(wildcard include/config/SCHED_DEBUG) \
    $(wildcard include/config/SCHED_MC) \
    $(wildcard include/config/CPU_FREQ_GOV_SCHEDUTIL) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/idle.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/sd_flags.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/ioport.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/klist.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/pm.h \
    $(wildcard include/config/VT_CONSOLE_SLEEP) \
    $(wildcard include/config/PM) \
    $(wildcard include/config/PM_CLK) \
    $(wildcard include/config/PM_GENERIC_DOMAINS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/device/bus.h \
    $(wildcard include/config/ACPI) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/device/class.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/device/driver.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/device.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/pm_wakeup.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/module.h \
    $(wildcard include/config/MODULES_TREE_LOOKUP) \
    $(wildcard include/config/STACKTRACE_BUILD_ID) \
    $(wildcard include/config/KALLSYMS) \
    $(wildcard include/config/TRACEPOINTS) \
    $(wildcard include/config/BPF_EVENTS) \
    $(wildcard include/config/DEBUG_INFO_BTF_MODULES) \
    $(wildcard include/config/EVENT_TRACING) \
    $(wildcard include/config/MODULE_UNLOAD) \
    $(wildcard include/config/MITIGATION_ITS) \
    $(wildcard include/config/CONSTRUCTORS) \
    $(wildcard include/config/FUNCTION_ERROR_INJECTION) \
    $(wildcard include/config/RETPOLINE) \
    $(wildcard include/config/MODULE_SIG) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/buildid.h \
    $(wildcard include/config/CRASH_CORE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kmod.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/umh.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sysctl.h \
    $(wildcard include/config/SYSCTL) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/sysctl.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/elf.h \
    $(wildcard include/config/ARCH_USE_GNU_PROPERTY) \
    $(wildcard include/config/ARCH_HAVE_ELF_PROT) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/elf.h \
    $(wildcard include/config/COMPAT_VDSO) \
  arch/arm64/include/generated/asm/user.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/user.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/elf.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/elf-em.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/fs.h \
    $(wildcard include/config/READ_ONLY_THP_FOR_FS) \
    $(wildcard include/config/FS_POSIX_ACL) \
    $(wildcard include/config/CGROUP_WRITEBACK) \
    $(wildcard include/config/IMA) \
    $(wildcard include/config/FILE_LOCKING) \
    $(wildcard include/config/FSNOTIFY) \
    $(wildcard include/config/FS_ENCRYPTION) \
    $(wildcard include/config/FS_VERITY) \
    $(wildcard include/config/EPOLL) \
    $(wildcard include/config/UNICODE) \
    $(wildcard include/config/QUOTA) \
    $(wildcard include/config/FS_DAX) \
    $(wildcard include/config/MIGRATION) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/wait_bit.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/kdev_t.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/kdev_t.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/dcache.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rculist_bl.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/list_bl.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/bit_spinlock.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/lockref.h \
    $(wildcard include/config/ARCH_USE_CMPXCHG_LOCKREF) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/stringhash.h \
    $(wildcard include/config/DCACHE_WORD_ACCESS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/hash.h \
    $(wildcard include/config/HAVE_ARCH_HASH) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/path.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/list_lru.h \
    $(wildcard include/config/MEMCG_KMEM) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/shrinker.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/capability.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/capability.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/semaphore.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/fcntl.h \
    $(wildcard include/config/ARCH_32BIT_OFF_T) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/fcntl.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/uapi/asm/fcntl.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/asm-generic/fcntl.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/openat2.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/migrate_mode.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/percpu-rwsem.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rcuwait.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/signal.h \
    $(wildcard include/config/SCHED_AUTOGROUP) \
    $(wildcard include/config/BSD_PROCESS_ACCT) \
    $(wildcard include/config/TASKSTATS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/signal.h \
    $(wildcard include/config/PROC_FS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/jobctl.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/task.h \
    $(wildcard include/config/HAVE_EXIT_THREAD) \
    $(wildcard include/config/ARCH_WANTS_DYNAMIC_TASK_STRUCT) \
    $(wildcard include/config/HAVE_ARCH_THREAD_STRUCT_WHITELIST) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/uaccess.h \
    $(wildcard include/config/SET_FS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/fault-inject-usercopy.h \
    $(wildcard include/config/FAULT_INJECTION_USERCOPY) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/uaccess.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/kernel-pgtable.h \
    $(wildcard include/config/RANDOMIZE_BASE) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/mte.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/bitfield.h \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/extable.h \
    $(wildcard include/config/BPF_JIT) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/cred.h \
    $(wildcard include/config/DEBUG_CREDENTIALS) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/key.h \
    $(wildcard include/config/KEY_NOTIFICATIONS) \
    $(wildcard include/config/NET) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/assoc_array.h \
    $(wildcard include/config/ASSOCIATIVE_ARRAY) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/user.h \
    $(wildcard include/config/WATCH_QUEUE) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/percpu_counter.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rcu_sync.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/delayed_call.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/uuid.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/uuid.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/errseq.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/ioprio.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/sched/rt.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/iocontext.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/ioprio.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/fs_types.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mount.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mnt_idmapping.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/fs.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/quota.h \
    $(wildcard include/config/QUOTA_NETLINK_INTERFACE) \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/dqblk_xfs.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/dqblk_v1.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/dqblk_v2.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/dqblk_qtree.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/projid.h \
  $HOME/vegas-arch-linux/kernel/src/include/uapi/linux/quota.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/nfs_fs_i.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/moduleparam.h \
    $(wildcard include/config/ALPHA) \
    $(wildcard include/config/IA64) \
    $(wildcard include/config/PPC64) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/rbtree_latch.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/error-injection.h \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/error-injection.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/tracepoint-defs.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/cfi.h \
    $(wildcard include/config/CFI_CLANG_SHADOW) \
  $HOME/vegas-arch-linux/kernel/src/arch/arm64/include/asm/module.h \
    $(wildcard include/config/ARM64_MODULE_PLTS) \
    $(wildcard include/config/DYNAMIC_FTRACE) \
    $(wildcard include/config/ARM64_ERRATUM_843419) \
  $HOME/vegas-arch-linux/kernel/src/include/asm-generic/module.h \
    $(wildcard include/config/HAVE_MOD_ARCH_SPECIFIC) \
    $(wildcard include/config/MODULES_USE_ELF_REL) \
    $(wildcard include/config/MODULES_USE_ELF_RELA) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/platform_device.h \
    $(wildcard include/config/SUSPEND) \
    $(wildcard include/config/HIBERNATE_CALLBACKS) \
    $(wildcard include/config/SUPERH) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/pm_domain.h \
    $(wildcard include/config/CPU_IDLE) \
    $(wildcard include/config/PM_GENERIC_DOMAINS_SLEEP) \
    $(wildcard include/config/PM_GENERIC_DOMAINS_OF) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/of.h \
    $(wildcard include/config/OF_DYNAMIC) \
    $(wildcard include/config/SPARC) \
    $(wildcard include/config/OF_PROMTREE) \
    $(wildcard include/config/OF_KOBJ) \
    $(wildcard include/config/OF_NUMA) \
    $(wildcard include/config/OF_OVERLAY) \
  $HOME/vegas-arch-linux/kernel/src/include/linux/mod_devicetable.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/property.h \
  $HOME/vegas-arch-linux/kernel/src/include/linux/fwnode.h \

$HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.o: $(deps_$HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.o)

$(deps_$HOME/vegas-arch-linux/src/sleep/btif-delay/vegas_btif_delay.o):
