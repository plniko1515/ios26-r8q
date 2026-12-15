# iOS 26 on Galaxy S20 FE 5G (r8q) — port in progress

This repository ports the iOS 26 XNU/userland work from
[`ch1tmdgus/hackios-z3q`](https://github.com/ch1tmdgus/hackios-z3q)
(Galaxy S20 Ultra / z3q, SM8250 + Adreno 650) to the **Galaxy S20 FE 5G**
(**SM-G781B**, codename **r8q**, same Snapdragon 865 / Adreno 650).

The `ios26/` tree is a source snapshot against Apple open-source XNU
`xnu-12377.121.6` (iOS 26.5.2 / 23F84 userland from iPhone12,3 D421AP).
The root-level `common/build.sh` is the old **iOS 16** path and must not be
used for this port.

## Current state (device-tested)

- **UEFI (Mu-Silicium r8qPkg) boots** on the phone (Project Silicium logo).
- **XNULOADER + XNU 26.5 kernel boot**: 7 cores up, GPT parsed, `darwin`
  partition found at LBA 23354368..31218682, GPU pool carved. The kernel
  reaches `mount(2)` and fails with *unknown Volume Signature* / *cannot
  mount root* — expected while `darwin` is still empty.
- Boot image must be header v1 with the DTB appended *and* a `loader.efi`
  entry inside the XNUP payload; without the loader entry the firmware
  falls back to its diagnostic logger and cold-resets in a loop.
- Note: Windows mounts the phone's UFS as it enumerates USB, which made
  TWRP appear to reboot-loop; the phone itself was fine.

## What is already done

- Full source tree imported, checksum manifest validated on an LF checkout.
- macOS GitHub Actions workflow (`.github/workflows/xnu.yml`) builds
  `DEVELOPMENT_ARM64_SWEET` with this tree's kernel overlay instead of the
  SM8150 patches from `IOS-26-Hot`, and embeds the phone's A650 firmware.
- Device-specific adaptations for r8q:
  - loader `platform_r8q` (GIC 0x17a00000, 8 cores, fb 0x9c000000),
    `-DLOADER_TARGET_R8Q`, keeping the kernel's `"y2q"` platform identity;
  - UFS `darwin` partition geometry for a 30 GiB carve out of `userdata`;
  - early framebuffer 1080×2400 / stride 4320;
  - STM FTS touch protocol (I²C 0x49) adapted from the z3q `sec_ts` driver.
- Hardware data/private inputs extracted from the device: scrubbed DTB,
  GPT head/tail, `xbl.img`, A650 GPU firmware (`private/fw/`).
- Hardware notes: [`docs/R8Q.md`](docs/R8Q.md).

## Remaining work (ordered)

1. **Rootfs** — `.github/workflows/rootfs-r8q.yml` builds the 28 GiB HFSX
   image on a macOS runner (native APFS/HFSX); stream `gzip -dc | dd` into
   `darwin` from TWRP (no local 28 GiB file needed). **← current blocker**
2. **Boot to SpringBoard** — with rootfs in place, verify lock/home screen.
3. **Touch** — finish the STM FTS bring-up (SE13 bus @ 0xa94000, PM8150 LDO
   power, IRQ GPIO 101), validate with `touch_steps=1..7 touch_log=1`.
4. **Audio / 3D** — speaker/ADSP and Metal fidelity after a stable boot.

## Warning

This is an experimental research port. It can erase `/data`. Back up the
phone's boot, GPT, `persist`, `modem`, `tz` and `xbl` before flashing. None of
the Apple system files, SDKs or device firmware are licensed for
redistribution; `private/fw/` contains blobs extracted from one physical
phone and should not be published without the owner's permission.
