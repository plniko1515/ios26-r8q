# iOS 26 on Galaxy S20 FE 5G (r8q) — port in progress

This repository ports the iOS 26 XNU/userland work from
[`ch1tmdgus/hackios-z3q`](https://github.com/ch1tmdgus/hackios-z3q)
(Galaxy S20 Ultra / z3q, SM8250 + Adreno 650) to the **Galaxy S20 FE 5G**
(**SM-G781B**, codename **r8q**, same Snapdragon 865 / Adreno 650).

The `ios26/` tree is a source snapshot against Apple open-source XNU
`xnu-12377.121.6` (iOS 26.5.2 / 23F84 userland from iPhone12,3 D421AP).
The root-level `common/build.sh` is the old **iOS 16** path and must not be
used for this port.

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

1. **XNU kernel** — get the first macOS CI build green; fix any overlay
   compile errors against `xnu-12377.121.6`.
2. **Partition** — shrink `/data` f2fs by 30 GiB while in Android with root,
   write the new GPT (both copies) with the carved `darwin` entry, verify.
   The planned values are currently compiled into the loader and
   `sweet_ufs.c`; they must match the carved GPT exactly.
3. **Userland image** — download the iOS 26.5.2 IPSW (9.9 GB), build the
   case-sensitive HFS+ root image with `de-pac-arm64e` and the HotMetal2
   bundle, and stream it to `darwin` from TWRP.
4. **Boot** — build `loader.efi` (needs the D421AP ADT from the IPSW), wrap
   it in a Samsung BOOT image with the r8q DTB and the UEFI/shim from this
   phone's `xbl`, then boot from TWRP and inspect the serial log.
5. **Touch** — finish the STM FTS bring-up (SE13/SE5 bus, PM8150 LDO power),
   validate with `touch_steps=1..7 touch_log=1`.
6. **Audio / 3D** — speaker/ADSP and Metal fidelity after a stable boot.

## Warning

This is an experimental research port. It can erase `/data`. Back up the
phone's boot, GPT, `persist`, `modem`, `tz` and `xbl` before flashing. None of
the Apple system files, SDKs or device firmware are licensed for
redistribution; `private/fw/` contains blobs extracted from one physical
phone and should not be published without the owner's permission.
