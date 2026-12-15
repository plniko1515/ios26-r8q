# Galaxy S20 FE 5G (r8q, SM-G781B/E) — hardware notes

Port target for the iOS 26 source snapshot in `ios26/`. Same SM8250 / Adreno 650
as the z3q (S20 Ultra) port this tree came from, but several peripherals differ.
Values below were read from the live device tree and its AOSP kernel source
(`YatogamiRaito/s20fe-kernel`).

| Item | z3q (source port) | r8q (this port) |
|---|---|---|
| board-id | 15 | **8** (`qcom,board-id = <8 8>`), model `R8Q ... REV04` |
| compatible | qcom,kona | qcom,kona-mtp |
| GICv3 dist / redist | 0x17a00000 / 0x17a60000 | same |
| MSI | 0x17a10040 | same |
| memory | — | 0x80000000/0x3cc00000 + 0xc0000000/0x14000000 |
| GPU | Adreno 650, chipid 0x06050002, a650_* | same (confirmed in DT) |
| GPU carveout | — | kgsl 0x3d00000, SMMU 0x3da0000 |
| Display | MDSS 0xae00000, 1440x3200 | MDSS 0xae00000, **1080x2400**, panel `sw43404 amoled` |
| cont_splash | 0x9c000000 0x02400000 | 0x9c000000 **0x02300000** |
| Touch | sec_ts at i2c 0x48, IRQ TLMM 15 | **STM FTS at i2c 0x49** (`i2c@a94000`), IRQ GPIO **101**; driver `st,fts` |
| Wi-Fi | Broadcom BCM4375 PCIe | **Qualcomm QCA6490** (`qcom,cnss-qca6490@b0000000`, ath11k), DMA pool 0xa0000000/0x10000000 |
| PMIC | MAX77705 | MAX77705 at i2c 0x980000/0x66 |
| ADSP carveout | 0x8a700000 0x02c00000 | same (pil_adsp_region) |
| UFS | sda38 darwin, LBA 28904448..62458874 | to be carved from `userdata` (sda36); GPT uses **4096-byte** logical blocks, 128 GiB UFS |

## Firmware extracted from the device (private, do not redistribute)

`private/fw/` holds the four A650 blobs consumed by
`ios26/tools/gen-z3q-gpu-firmware.py`: `a650_gmu.bin`, `a650_sqe.fw`,
`a650_zap.mdt`, `a650_zap.b02`. They were pulled from this phone's
`/vendor/firmware` and `/vendor/firmware_mnt/image`. Do not commit them to a
public repository without permission.

## Build status

- Source snapshot validation (`python3 ios26/tools/apply-kernel-overlay.py`) passes
  on an LF-checked-out tree (352 files). Windows `core.autocrlf=true` breaks the
  hashes — clone/fetch in Linux.
- `.github/workflows/xnu.yml` builds XNU 26.5 `DEVELOPMENT_ARM64_SWEET` on a
  macOS GitHub runner, applying this tree's overlay instead of the upstream
  `IOS-26-Hot` patches (which target SM8150 / Adreno 640).
- The `ios26/` port must not be built with the root `common/build.sh` (iOS 16 path).
