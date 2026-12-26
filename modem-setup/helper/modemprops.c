// SPDX-License-Identifier: MIT
// Copyright (c) 2026 TheRealMatthew4
/* Android system properties shared between the modem helpers: one file per property.
 * LD_PRELOADed; the start script seeds the directory from the stock build.prop files. */
#include <fcntl.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define DIR_ "/data/local/modem/props/"
#define VMAX 92
typedef struct prop_info { struct prop_info *next; char name[1]; } prop_info;
static prop_info *list;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

static int path_of(const char *name, char *out, size_t n) {
    if (!name || !*name || strchr(name, '/')) return -1;
    return snprintf(out, n, DIR_ "%s", name) < (int)n ? 0 : -1;
}
static int load(const char *name, char *value) {
    char p[256];
    value[0] = 0;
    if (path_of(name, p, sizeof p)) return 0;
    int fd = open(p, O_RDONLY | O_CLOEXEC);
    if (fd < 0) return 0;
    ssize_t r = read(fd, value, VMAX - 1);
    close(fd);
    value[r > 0 ? r : 0] = 0;
    return (int)strlen(value);
}
int __system_property_get(const char *name, char *value) { return load(name, value); }
int __system_property_set(const char *name, const char *value) {
    char p[256], t[280];
    if (path_of(name, p, sizeof p)) return -1;
    snprintf(t, sizeof t, "%s.tmp%d.%d", p, getpid(), gettid());
    int fd = open(t, O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0666);
    if (fd < 0) return -1;
    fchmod(fd, 0666);
    ssize_t len = value ? (ssize_t)strnlen(value, VMAX - 1) : 0;
    int ok = write(fd, value, len) == len;
    close(fd);
    fprintf(stderr, "prop %s=%s\n", name, strstr(name, "imei") || strstr(name, "imsi") || strstr(name, "iccid") ? "(hidden)" : value);
    return ok && !rename(t, p) ? 0 : -1;
}
const prop_info *__system_property_find(const char *name) {
    char p[256];
    if (path_of(name, p, sizeof p) || access(p, R_OK)) return NULL;
    pthread_mutex_lock(&lock);
    prop_info *i;
    for (i = list; i && strcmp(i->name, name); i = i->next) {}
    if (!i && (i = malloc(sizeof *i + strlen(name)))) { strcpy(i->name, name); i->next = list; list = i; }
    pthread_mutex_unlock(&lock);
    return i;
}
static uint32_t serial_of(const char *name) {
    char p[256];
    struct stat st;
    if (path_of(name, p, sizeof p) || stat(p, &st)) return 0;
    return (uint32_t)(st.st_mtim.tv_sec * 1000 + st.st_mtim.tv_nsec / 1000000);
}
uint32_t __system_property_serial(const prop_info *pi) { return serial_of(pi->name); }
int __system_property_read(const prop_info *pi, char *name, char *value) {
    if (name) strcpy(name, pi->name);
    return load(pi->name, value);
}
void __system_property_read_callback(const prop_info *pi,
        void (*cb)(void *, const char *, const char *, uint32_t), void *cookie) {
    char v[VMAX];
    load(pi->name, v);
    cb(cookie, pi->name, v, serial_of(pi->name));
}
int __system_property_wait(const prop_info *pi, uint32_t old, uint32_t *now, const struct timespec *to) {
    long left = to ? to->tv_sec * 10 + to->tv_nsec / 100000000 : -1;
    for (;;) {
        uint32_t s = pi ? serial_of(pi->name) : old + 1;
        if (s != old) { if (now) *now = s; if (!pi) usleep(200000); return 1; }
        if (left == 0) return 0;
        usleep(100000);
        if (left > 0) left--;
    }
}

/* libhardware_legacy's wake locks go through Android's servicemanager, which does not run here:
 * ccci_mdinit's file service blocked in the first one and never answered the modem. Not needed:
 * the Linux side does not suspend while the modem boots. */
int acquire_wake_lock(int lock, const char *id) { (void)lock; (void)id; return 0; }
int release_wake_lock(const char *id) { (void)id; return 0; }
