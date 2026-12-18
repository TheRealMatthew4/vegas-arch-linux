# RESUME: Panfrost / PanVK on the Moto G Power "vegas"

Receipts for 2026-12-15. Private patches only; nothing is for upstream.

## Platform
- Phone: Moto G Power "vegas", MT6835, Mali-G57 MC2 (Bifrost/Valhall arch 9, Job Manager).
- OS: Arch Linux ARM. Kernel 5.15.189-archvegas (uname: 5.15.189-archvegas-g9c82b71884fd).
- Kernel GPU driver: `panfrost` (DRM render node renderD128, card1). Implicit sync: every job
  attaches an exclusive fence to each BO in its list, so a BO shared between submits serializes them.
- Display/scanout driver: `mediatek-drm` (card0, connector DSI-1, plus two Writeback connectors).
  The compositor uses the custom "pad" wlroots backend; direct scanout is disabled
  (`WLR_SCENE_DISABLE_DIRECT_SCANOUT=1`).
- Vulkan driver: PanVK from Mesa 26.3.2 + Brunux v9 patch, cross-built on the PC in
  `panfrost-work/panvk-build/`. HDOS stays on Panfrost GL.

## Installed driver
- `/usr/local/panvk/lib/libvulkan_panfrost.so`, md5 `678a3c0f0fa3aa3cf3d6ae5da5d40f25`
  (Fix 2 + Fix 3 gated off). ICD: `/usr/local/panvk/share/vulkan/icd.d/panfrost_icd.aarch64.json`.
- Backups: phone `libvulkan_panfrost.so.bak-20261215-prefix3` (Fix 2 only, md5 `09db5ba0...`) and
  `...bak-20261215-premediump` (before Fix 2). PC: `panvk-build/backup-panvk/`
  (`libvulkan_panfrost.so.fix3-gated-20261215`, `...pre-mediump-20261215`).
- Patch files in `panvk-build/`: `jm-v9-layers.patch` (layers, multiview, psiz, Fix 2 era) and
  `fix3-overlap.patch` (Fix 3 only; diff against the `*.orig-ovl` backups).

## Fix 2: fp16 (mediump) fragment outputs. INSTALLED, always on
- `panvk_vX_shader.c`, `panvk_lower_nir_io`: `nir_lower_mediump_io` on fragment outputs.
- Blend-heavy pixel pass: 18.4 -> 15.0 ms (about 18% faster). vkQuake: no change.
- Correctness: mediump output test 0 of 11 cases failed.

## Fix 3: vertex/fragment overlap. INSTALLED, OFF by default (`PANVK_OVERLAP=1` to enable)
- Separate vertex/tiler/compute and fragment sync chains, a second tiler heap alternated per
  batch, full dependency only where a barrier needs it, TLS/WLS reuse disabled when on.
- Geometry-heavy test: 6.1 -> 4.25 ms (-30%). Pixel-heavy: about -5%. Alternating: 20.4 -> 19.1 ms.
- vkQuake: about 0% (pixel-bound; vertex and fragment share the 2 cores). Screenshots identical.
- About 40% of vkQuake batches were overlap-capable (35000 batches, 20680 forced full dependency).
- Final-build regression, run with overlap off AND on: vkx 223 passed / 0 failed / 4 skipped in
  both AFBC and noafbc modes; vktest5, 8, comp, 2, 3, 4 pass; layers x4 = 4; psiz 64; multiview
  correct; mediump 0 of 11 failed; GPU faults 0 (re-checked against the installed driver).
- All temporary instrumentation (BATCHTIME, OVLSTAT, FBLOG) removed before install.

## vkQuake findings (timedemo demo1, native 1080x2388, performance mode on)
- Your settings: about 15.3 fps, GPU 96% busy. SSAO costs about 41 ms/frame, OIT about 12 ms.
- r_ssao (OIT off): 0 = 88.7 fps, 1 (Low, half res) = 18.7, 2 = 9.9, 3 = 9.5. OIT off alone: 18.3.
- SSAO compute (evaluate + filter) is about 19 ms at Low and scales with AO resolution
  (about 65 ms at full). `ssao_evaluate` (fp16): 1548 instructions, 58 registers, one thread,
  SFU-bound, no spills. This is real shader cost.
- About 17 ms is a fixed fragment cost in two batches, independent of AO resolution. The SSAO
  frame is split into seven render passes at 1080x2388; each large pass loads and stores the full
  color and depth/stencil attachments.
- AFBC is already on and helping: `PANVK_DEBUG=noafbc` gives 13.3 fps against 15.2.
- MSAA ruled out: `vid_fsaa 0` is 15.1 fps with the same batch times.
- No PanVK bug found behind the SSAO cost.

## Future PanVK scope (not current work)
- Transaction elimination (CRC) for arch 9. `panvk_image.c` `should_checksum` requires arch >= 10,
  and the CSF-only GPU-side tracking is not there. It would let unchanged tiles skip writes, but
  it would not help passes that change every pixel (such as the SSAO composite).

## State left on the phone
- Performance mode off, `/tmp/t7` deleted, no test processes running.
- vkQuake config restored (md5 starts `d7f965980a03`).
