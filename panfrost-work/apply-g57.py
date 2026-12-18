# G57 (MT6835) support on top of the 5.15.189 panfrost copy. Each replacement must match exactly once.
import re, sys
def sub(path, old, new, count=1):
    s = open(path).read()
    if s.count(old) != count:
        sys.exit("%s: expected %d of %r, found %d" % (path, count, old[:60], s.count(old)))
    open(path, "w").write(s.replace(old, new))

f = "panfrost_regs.h"
sub(f, "#define   GPU_CMD_SOFT_RESET\t\t0x01\n", "#define   GPU_CMD_SOFT_RESET\t\t0x01\n#define   GPU_CMD_HARD_RESET\t\t0x02\n")
sub(f, "/* End SHADER_CONFIG register */", "#define SC_VAR_ALGORITHM\t\tBIT(29)\n/* End SHADER_CONFIG register */")
sub(f, "#define JM_MAX_IDVS_GROUP_SIZE", "#define JM_DEFAULT_IDVS_GROUP_SIZE\t0xF\n#define JM_MAX_IDVS_GROUP_SIZE")

f = "panfrost_features.h"
sub(f, "\tHW_FEATURE_3BIT_EXT_RW_L2_MMU_CONFIG,\n};", "\tHW_FEATURE_3BIT_EXT_RW_L2_MMU_CONFIG,\n\tHW_FEATURE_IDVS_GROUP_SIZE,\n};")
sub(f, "#define hw_features_g31 (", "#define hw_features_g57 (\\\n\tBIT_ULL(HW_FEATURE_IDVS_GROUP_SIZE))\n\n#define hw_features_g31 (")

f = "panfrost_issues.h"
sub(f, "\tHW_ISSUE_END\n", "\tHW_ISSUE_TTRX_2968_TTRX_3162,\n\tHW_ISSUE_TTRX_3076,\n\tHW_ISSUE_TTRX_3485,\n\n\tHW_ISSUE_END\n")
sub(f, "#define hw_issues_g76 0\n", "#define hw_issues_g76 0\n\n#define hw_issues_g57 (\\\n\tBIT_ULL(HW_ISSUE_TTRX_2968_TTRX_3162) | \\\n\tBIT_ULL(HW_ISSUE_TTRX_3076))\n\n#define hw_issues_g57_r0p0 (\\\n\tBIT_ULL(HW_ISSUE_TTRX_3485))\n")

f = "panfrost_gpu.c"
sub(f, "\tu32 state = gpu_read(pfdev, GPU_INT_STAT);\n\tu32 fault_status = gpu_read(pfdev, GPU_FAULT_STATUS);\n",
       "\tu32 state, fault_status;\n\n\t/* No register access while the MFG block is off */\n\tif (!READ_ONCE(pfdev->mtk.powered))\n\t\treturn IRQ_NONE;\n\n\tstate = gpu_read(pfdev, GPU_INT_STAT);\n\tfault_status = gpu_read(pfdev, GPU_FAULT_STATUS);\n")
sub(f, '\tif (ret) {\n\t\tdev_err(pfdev->dev, "gpu soft reset timed out\\n");\n\t\treturn ret;\n\t}\n',
       '\tif (ret) {\n\t\tdev_err(pfdev->dev, "gpu soft reset timed out, attempting hard reset\\n");\n\t\tgpu_write(pfdev, GPU_CMD, GPU_CMD_HARD_RESET);\n\t\tret = readl_relaxed_poll_timeout(pfdev->iomem + GPU_INT_RAWSTAT, val,\n\t\t\tval & GPU_IRQ_RESET_COMPLETED, 100, 10000);\n\t\tif (ret) {\n\t\t\tdev_err(pfdev->dev, "gpu hard reset timed out\\n");\n\t\t\treturn ret;\n\t\t}\n\t}\n')
sub(f, "\tgpu_write(pfdev, GPU_INT_MASK, GPU_IRQ_MASK_ALL);\n", "\tgpu_write(pfdev, GPU_INT_MASK, GPU_IRQ_MASK_ERROR |\n\t\t  GPU_IRQ_PERFCNT_SAMPLE_COMPLETED | GPU_IRQ_CLEAN_CACHES_COMPLETED);\n")
sub(f, "\tif (quirks)\n\t\tgpu_write(pfdev, GPU_SHADER_CONFIG, quirks);", "\tif (panfrost_has_hw_issue(pfdev, HW_ISSUE_TTRX_2968_TTRX_3162))\n\t\tquirks |= SC_VAR_ALGORITHM;\n\n\tif (quirks)\n\t\tgpu_write(pfdev, GPU_SHADER_CONFIG, quirks);")
# upstream 6.x leaves L2_MMU_CONFIG alone on this generation
s = open(f).read()
a = s.index("\tquirks = gpu_read(pfdev, GPU_L2_MMU_CONFIG);")
b = s.index("\tquirks = 0;", a)
open(f, "w").write(s[:a] + "\tif (!panfrost_model_eq(pfdev, 0x9001) && !panfrost_model_eq(pfdev, 0x9003)) {\n" +
    "".join("\t" + l if l.strip() else l for l in s[a:b].rstrip().splitlines(True)) + "\n\t}\n\n" + s[b:])
sub(f, "\tif (quirks)\n\t\tgpu_write(pfdev, GPU_JM_CONFIG, quirks);", "\tif (panfrost_has_hw_feature(pfdev, HW_FEATURE_IDVS_GROUP_SIZE))\n\t\tquirks |= JM_DEFAULT_IDVS_GROUP_SIZE << JM_IDVS_GROUP_SIZE_SHIFT;\n\n\tif (quirks)\n\t\tgpu_write(pfdev, GPU_JM_CONFIG, quirks);")
sub(f, "\tGPU_MODEL(g31, 0x7003,", "\tGPU_MODEL(g57, 0x9001,\n\t\tGPU_REV(g57, 0, 0)),\n\t/* non-standard ID used by MediaTek G57 */\n\tGPU_MODEL(g57, 0x9003,\n\t\tGPU_REV(g57, 0, 0)),\n\tGPU_MODEL(g31, 0x7003,")
# orderly power-down: wait for each block before cutting the next
s = open(f).read()
a = s.index("void panfrost_gpu_power_off(")
b = s.index("\n}\n", a) + 3
theirs = open("../theirs/drivers/gpu/drm/panfrost/panfrost/panfrost_gpu.c").read()
x = theirs.index("void panfrost_gpu_power_off(")
y = theirs.index("\n}\n", x) + 3
open(f, "w").write(s[:a] + theirs[x:y] + s[b:])
sub(f, "platform_get_irq_byname(", "pf_irq(")

f = "panfrost_job.c"
sub(f, "\tu32 status = job_read(pfdev, JOB_INT_STAT);\n\n\tif (!status)", "\tu32 status;\n\n\tif (!READ_ONCE(pfdev->mtk.powered))\n\t\treturn IRQ_NONE;\n\n\tstatus = job_read(pfdev, JOB_INT_STAT);\n\tif (!status)")
sub(f, "platform_get_irq_byname(", "pf_irq(")

f = "panfrost_mmu.c"
sub(f, "\tif (!mmu_read(pfdev, MMU_INT_STAT))", "\tif (!READ_ONCE(pfdev->mtk.powered))\n\t\treturn IRQ_NONE;\n\n\tif (!mmu_read(pfdev, MMU_INT_STAT))")
s = open(f).read()
a = s.index("static void lock_region(")
b = s.index("\n}\n", a) + 3
x = theirs = open("../theirs/drivers/gpu/drm/panfrost/panfrost/panfrost_mmu.c").read()
i = x.index("static void lock_region(")
j = x.index("\n}\n", i) + 3
open(f, "w").write(s[:a] + x[i:j] + s[b:])
sub(f, "platform_get_irq_byname(", "pf_irq(")

f = "panfrost_device.h"
sub(f, "\tstruct panfrost_devfreq pfdevfreq;\n};", "\tstruct panfrost_devfreq pfdevfreq;\n\n\t/* MediaTek: power and frequency go through gpufreq (panfrost_mtk.c) */\n\tstruct {\n\t\tstruct mutex lock;\n\t\tbool powered;\n\t\tint opp;\n\t} mtk;\n};\n\n/* The vendor device tree names the interrupts in capitals */\nstatic inline int pf_irq(struct platform_device *pdev, const char *name)\n{\n\tchar up[8];\n\tint i;\n\n\tfor (i = 0; name[i] && i < sizeof(up) - 1; i++)\n\t\tup[i] = name[i] - 'a' + 'A';\n\tup[i] = 0;\n\treturn platform_get_irq_byname(pdev, up);\n}")
sub(f, "#include <linux/atomic.h>\n", "#include <linux/atomic.h>\n#include <linux/platform_device.h>\n")

f = "panfrost_devfreq.h"
sub(f, "\tbool opp_of_table_added;\n", "\tbool opp_of_table_added;\n\tunsigned long cur_freq;\n")
f = "panfrost_devfreq.c"
sub(f, "static struct devfreq_dev_profile panfrost_devfreq_profile = {\n", "static struct devfreq_dev_profile panfrost_devfreq_profile = {\n\t.timer = DEVFREQ_TIMER_DELAYED,\n")
sub(f, "MT6833", "MediaTek", open(f).read().count("MT6833"))

f = "panfrost_drv.c"
sub(f, '\t{ .compatible = "mediatek,mt8183-mali", .data = &mediatek_mt8183_data },\n', '\t{ .compatible = "mediatek,mt8183-mali", .data = &mediatek_mt8183_data },\n\t/* stock MT6835 device tree, normally claimed by mali_kbase */\n\t{ .compatible = "arm,mali-valhall", .data = &default_data, },\n')

f = "sched/gpu_scheduler_trace.h"
sub(f, "#define TRACE_INCLUDE_PATH ../../drivers/gpu/drm/scheduler", "#define TRACE_INCLUDE_PATH .")
