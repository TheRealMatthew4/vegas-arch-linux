// SPDX-License-Identifier: GPL-2.0
/*
 * Suspend fix for the Moto G Power 2026 running Linux: the radio driver sends a "screen off"
 * message over the chip link (btif) from its display notifier just before btif is suspended,
 * and btif then refuses ("there are data need to be send or recev"). Put a sleeping wait in
 * front of btif's suspend so the message can finish. A PM domain on the btif device does that:
 * it runs the platform bus callbacks as before, with the wait ahead of .suspend.
 */
#include <linux/delay.h>
#include <linux/device.h>
#include <linux/module.h>
#include <linux/platform_device.h>
#include <linux/pm_domain.h>

static unsigned int ms = 150;
module_param(ms, uint, 0644);

static struct device *btif;
static struct dev_pm_domain domain;

static int wait_then_suspend(struct device *dev)
{
	msleep(min(ms, 1000U));
	return platform_bus_type.pm->suspend(dev);
}

static int __init vegas_btif_delay_init(void)
{
	btif = bus_find_device_by_name(&platform_bus_type, NULL, "1100c000.btif");
	if (!btif)
		return -ENODEV;
	if (btif->pm_domain || !platform_bus_type.pm || !platform_bus_type.pm->suspend) {
		put_device(btif);
		return -EBUSY;
	}
	domain.ops = *platform_bus_type.pm;
	domain.ops.suspend = wait_then_suspend;
	device_lock(btif);
	btif->pm_domain = &domain;
	device_unlock(btif);
	return 0;
}

static void __exit vegas_btif_delay_exit(void)
{
	device_lock(btif);
	btif->pm_domain = NULL;
	device_unlock(btif);
	put_device(btif);
}

module_init(vegas_btif_delay_init);
module_exit(vegas_btif_delay_exit);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("let the chip link drain before it is suspended");
