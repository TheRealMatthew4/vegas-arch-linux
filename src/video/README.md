# Hardware video decoding and encoding

For Linux 7.4 with the kernel modules from
[mt6835-linux-7.4](https://github.com/TheRealMatthew4/mt6835-linux-7.4) (`vegas/video/`, build instructions there).

- `vegas-video`, `video-decoder.service`: load the decoder and encoder at boot. If a load ever takes the phone down, the next
  boot skips it (`/var/lib/vegas-video.loading`).
- `vegas-video.conf`: stops the modules loading on their own.
- `v4l2m2m-drmprime.patch`: makes FFmpeg 9.1's `v4l2m2m` decoders hand out DMA buffers, which Firefox needs
  (LGPL-2.1-or-later, like the files it changes). Apply to FFmpeg 9.1, configure with at least
  `--enable-shared --enable-libdrm --enable-v4l2-m2m`, and put the built `libavcodec.so.63` in
  `/usr/local/lib/vegas-ffmpeg/`. Rebuild it when the system's FFmpeg major version changes.
- `install.sh <module folder>`: installs the above and sets Firefox up (through `firefox-gpu` and
  `/usr/lib/firefox/archpad.cfg`). It turns VP9 and AV1 streaming off so that sites send H.264.

Tried on one phone: H.264 in Firefox, YouTube included. Power use was about the same as software at 720p and roughly a
fifth lower at 1080p.

The encoder is what the Camera app (`phone/usr/local/bin/vegas-camera`) records video with; its video button only
shows when the encoder is loaded. Recording was tried with the main camera in a dark scene only.
