# Phone camera for every program

Makes the phone's cameras behave like a normal Linux webcam. "Phone camera" (`/dev/video10`, 768x1024) is always
listed, and the sensor is powered only while a program is watching.

- `phone/usr/local/sbin/phone-camera` with `phone-camera.service`: waits for a program to start streaming, runs
  `vegas-cam-up` with the chosen lens and stops it about two seconds after the program stops.
- `phone/usr/local/bin/phone-camera-button` with the user units `phone-camera-button.path` and `.service`: a floating
  button while the camera is in use. Tap for the next lens (Front, Main, Wide), drag to move it. Needs GTK 4,
  gtk4-layer-shell and PyGObject.
- `v4l2loopback-idle-camera.patch`: needed. Without it v4l2loopback 0.15.4 lists the camera while it is idle but will
  not describe its picture format, and Chromium and Firefox fail to open it. It also makes a program start with a new
  picture instead of the last one from the previous use.

The camera drivers, `vegas-cam-up` and the capture program are in
[`mt6835-linux-7.4`](https://github.com/TheRealMatthew4/mt6835-linux-7.4), under `vegas/camera`.

## Install

Apply the patch to v4l2loopback 0.15.4, build it for the phone's kernel and put `v4l2loopback.ko` in
`/usr/local/lib/vegas-cam/$(uname -r)/`. Copy the files above to the same paths on the phone (the units are in
`phone/etc/systemd`), then:

    systemctl daemon-reload
    systemctl enable --now phone-camera
    systemctl --global enable phone-camera-button.path     # from the next login

`vegas-camsvc off` hides the camera from programs, and `vegas-camsvc on` brings it back.

## Limits

- Only one program can read the device at a time. The Camera app counts as one.
- Changing lens pauses the picture for about 0.7 seconds.
- Checked with Chromium and Firefox on one phone, and after several restarts. Flatpak programs have not been tried.
- It can take up to a minute after startup before programs see the camera.
- If browsers hang for about 30 seconds before opening the camera, update the video codec modules from
  `mt6835-linux-7.4` (fixed there on 2026-12-28).
