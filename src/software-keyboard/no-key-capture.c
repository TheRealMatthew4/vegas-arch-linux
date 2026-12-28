/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 TheRealMatthew4
 * GNOME Software keeps its hidden search box listening for keys on every page ("type to search"), which makes
 * the on-screen keyboard open everywhere. Preloaded into Software only: switch that off as soon as a window's
 * layout is loaded. Tapping search still opens the keyboard. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>

typedef void *(*get_fn)(void *);
static void *sym(const char *name) { return dlsym(RTLD_NEXT, name); }

static void quiet(void *w)
{
	static get_fn first, next;
	static const char *(*type_name)(void *);
	static void (*bar)(void *, void *), (*entry)(void *, void *);
	if (!first) {
		next = (get_fn)sym("gtk_widget_get_next_sibling");
		type_name = (const char *(*)(void *))sym("g_type_name_from_instance");
		bar = (void (*)(void *, void *))sym("gtk_search_bar_set_key_capture_widget");
		entry = (void (*)(void *, void *))sym("gtk_search_entry_set_key_capture_widget");
		first = (get_fn)sym("gtk_widget_get_first_child");
	}
	if (!first || !next || !type_name || !bar || !entry)
		return;
	const char *type = type_name(w);
	if (!strcmp(type, "GtkSearchBar"))
		bar(w, NULL);
	else if (!strcmp(type, "GtkSearchEntry"))
		entry(w, NULL);
	for (void *c = first(w); c; c = next(c))
		quiet(c);
}

void gtk_widget_init_template(void *widget)
{
	static void (*real)(void *);
	if (!real)
		real = (void (*)(void *))sym("gtk_widget_init_template");
	real(widget);
	quiet(widget);
}

__attribute__((constructor)) static void once(void) { unsetenv("LD_PRELOAD"); }	/* not for programs it starts */
