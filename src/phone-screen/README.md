# Phone Screen

Shows the phone's screen on a PC, with mouse and keyboard control. The phone's GPU turns and shrinks the picture and its video encoder compresses it, so it stays smooth and hardly uses the phone's processor.

Measured on one phone in landscape with a 3D game running: about 34 full screens per second and 5% of one core, over USB or wirelessly. Stock `wayvnc` managed less than one, because it turns the picture on the processor and then cannot use the video encoder.

## Phone

Needs `wayvnc`, the Panfrost driver and the video encoder from `mt6835-linux-7.4` (`src/video`). `neatvnc-1.0.3-vegas-h264.patch` adds the hardware path to [neatvnc](https://github.com/any1/neatvnc) 1.0.3 (ISC license):

    git clone -b v1.0.3 https://github.com/any1/neatvnc && cd neatvnc
    git apply ../neatvnc-1.0.3-vegas-h264.patch
    meson setup build --buildtype release -Dtls=disabled -Dnettle=disabled
    ninja -C build

Copy `build/libneatvnc.so.1.0.3` to the phone as `/usr/local/lib/vegas-vnc/libneatvnc.so.1`. Only Phone Screen uses it; the system's own copy stays. This build has no encryption of its own: the launcher shares over a private socket through SSH. Do not open it to a network.

`NVNC_FIT=WIDTHxHEIGHT` in wayvnc's environment limits the picture size.

## PC

Install TigerVNC 1.16 (other versions need H.264 support too) and copy `phone-screen` to `~/.local/bin/`. It logs in as root by SSH key. Addresses and key go in `~/.config/phone-screen.conf`:

    PHONES="10.55.0.1 my-phone"
    KEY=~/.ssh/phone_key

`phone-screen` fits a 1920x1080 monitor, `phone-screen 2388x1080` sends full size, and `phone-screen -ViewOnly` only looks.

In use on one phone and one PC (Fedora). Turning while sharing was measured on an invisible full-size screen: 60 frames per second, upright and sideways both ways.
