#!/usr/bin/env python3
# Adds only the pad display backend to a pristine wlroots 0.20.2 tree (no hybris renderer/allocator).
import os, shutil, sys
T = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
for src, dst in (("pad.c", "backend/pad/pad.c"), ("pad.h", "include/backend/pad.h")):
    os.makedirs(os.path.dirname(os.path.join(T, dst)), exist_ok=True)
    shutil.copy(os.path.join(HERE, src), os.path.join(T, dst))
def edit(path, old, new):
    p = os.path.join(T, path); s = open(p).read()
    if s.count(old) != 1:
        sys.exit("%s: expected one %r" % (path, old))
    open(p, "w").write(s.replace(old, new))
edit("backend/meson.build", "subdir('headless')\n", "subdir('headless')\nwlr_files += files('pad/pad.c') # archpad\n")
edit("backend/backend.c", '#include <wlr/util/log.h>\n', '#include <wlr/util/log.h>\n#include "backend/pad.h"\n')
edit("backend/backend.c", '\tif (strcmp(name, "wayland") == 0) {\n',
     '\tif (strcmp(name, "pad") == 0) {\n\t\tbackend = wlr_pad_backend_create(loop);\n\t} else if (strcmp(name, "wayland") == 0) {\n')
edit("backend/pad/pad.c", '#include "backend/pad.h"\n', '#include "backend/pad.h"\n#include "types/wlr_output.h"\n')
# A tiled buffer would be scanned out as linear; refuse it and say so.
edit("backend/pad/pad.c", "\tuint32_t format = dmabuf.format;\n",
     "\tif (dmabuf.modifier != DRM_FORMAT_MOD_LINEAR && dmabuf.modifier != DRM_FORMAT_MOD_INVALID) {\n"
     "\t\twlr_log(WLR_ERROR, \"pad: non-linear buffer, modifier 0x%llx\", (unsigned long long)dmabuf.modifier);\n"
     "\t\treturn 0;\n\t}\n\tuint32_t format = dmabuf.format;\n")
# wlroots marks a frame pending after every commit. A commit without a buffer causes no flip, so
# without this no frame event ever arrives and the output stops drawing.
edit("backend/pad/pad.c", "\tif (!(state->committed & WLR_OUTPUT_STATE_BUFFER)) {\n\t\treturn true;\n\t}\n",
     "\tif (!(state->committed & WLR_OUTPUT_STATE_BUFFER)) {\n\t\tif (!po->flip_pending) {\n"
     "\t\t\twl_event_source_timer_update(po->frame_timer, 8);\n\t\t}\n\t\treturn true;\n\t}\n")
# The vendor display driver does not wait for the GPU, so a flip can show a half-drawn frame. Wait for the GPU's
# write to the buffer, but without stalling the compositor: if the GPU is still busy, flip from the event loop
# when the dma-buf becomes readable. Create /tmp/pf/nofence to turn the wait off at run time.
edit("backend/pad/pad.c", "#include <assert.h>\n", "#include <assert.h>\n#include <poll.h>\n#include <unistd.h>\n")
edit("backend/pad/pad.c", "\tstruct wl_event_source *frame_timer;\n",
     "\tstruct wl_event_source *frame_timer;\n\tstruct wl_event_source *fence_src;\n\tuint32_t deferred_fb;\n")
edit("backend/pad/pad.c", "static bool output_commit(struct wlr_output *wlr_output, const struct wlr_output_state *state) {\n",
     "static int fence_ready_cb(int fd, uint32_t mask, void *data) {\n"
     "\t(void)fd; (void)mask;\n\tstruct pad_output *po = data;\n\tstruct pad_backend *pb = po->backend;\n"
     "\twl_event_source_remove(po->fence_src);\n\tpo->fence_src = NULL;\n"
     "\tif (drmModePageFlip(pb->fd, po->crtc, po->deferred_fb, DRM_MODE_PAGE_FLIP_EVENT, po) != 0) {\n"
     "\t\twlr_log_errno(WLR_ERROR, \"pad: deferred drmModePageFlip\");\n\t\tpo->flip_pending = false;\n"
     "\t\twl_event_source_timer_update(po->frame_timer, 8);\n\t}\n\treturn 0;\n}\n\n"
     "static bool output_commit(struct wlr_output *wlr_output, const struct wlr_output_state *state) {\n")
edit("backend/pad/pad.c",
     "\tif (drmModePageFlip(pb->fd, po->crtc, fb, DRM_MODE_PAGE_FLIP_EVENT, po) != 0) {\n\t\twlr_log_errno(WLR_ERROR, \"pad: drmModePageFlip\");\n",
     "\t{\n\t\tstruct wlr_dmabuf_attributes d;\n"
     "\t\tif (access(\"/tmp/pf/nofence\", F_OK) != 0 && wlr_buffer_get_dmabuf(state->buffer, &d)) {\n"
     "\t\t\tstruct pollfd p = { .fd = d.fd[0], .events = POLLIN };\n"
     "\t\t\tif (poll(&p, 1, 0) == 0) {\n"
     "\t\t\t\tpo->deferred_fb = fb;\n\t\t\t\tpo->flip_pending = true;\n\t\t\t\tset_queued(po, state->buffer);\n"
     "\t\t\t\tpo->fence_src = wl_event_loop_add_fd(pb->loop, d.fd[0], WL_EVENT_READABLE, fence_ready_cb, po);\n"
     "\t\t\t\tif (po->fence_src) {\n\t\t\t\t\treturn true;\n\t\t\t\t}\n"
     "\t\t\t\tpoll(&p, 1, 200);\n\t\t\t\tpo->flip_pending = false;\n\t\t\t}\n\t\t}\n\t}\n"
     "\tif (drmModePageFlip(pb->fd, po->crtc, fb, DRM_MODE_PAGE_FLIP_EVENT, po) != 0) {\n\t\twlr_log_errno(WLR_ERROR, \"pad: drmModePageFlip\");\n")
edit("backend/pad/pad.c", "\twl_event_source_remove(po->frame_timer);\n",
     "\tif (po->fence_src) {\n\t\twl_event_source_remove(po->fence_src);\n\t}\n\twl_event_source_remove(po->frame_timer);\n")
