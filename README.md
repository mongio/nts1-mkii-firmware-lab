# NTS-1 mkII firmware lab

Static reverse-engineering notes and an experimental firmware modification for the Korg NTS-1 digital kit mkII firmware 1.3.

The first experiment adds two arpeggiator patterns:

- **UP2** reads positions `0, 2, 4, 6, ...` modulo the configured arpeggio length. For an even length it visits only even positions; for an odd length it eventually visits every position.
- **RIP** triggers each position twice before advancing.

## Experimental updater file

[`firmware/nts1_mkii_v1_3_arp_up2_rip_experimental.VSB`](firmware/nts1_mkii_v1_3_arp_up2_rip_experimental.VSB) is a reconstructed Korg updater container for testing. Its 256-byte header and trailing 0x400-byte block are copied unchanged from the official 1.3 package; the 0x7FC00-byte firmware payload is replaced with the modified raw image.

SHA-256: `0d6dcb0571cf19db0ca035fe93930fea207dac3d73669e97794ac874e0ab3b18`

The file has the expected container length and header structure. It has **not** been run through Korg's updater or accepted by an NTS-1 mkII bootloader. The device may reject it, malfunction, or require recovery with the official updater. Keep the official 1.3 updater and original firmware available before attempting installation.

## Reproducible patch

`patch/nts1_mkii_v1_3_up2_rip.ips` is a compact delta for the raw 1.3 firmware payload. The patcher checks the original image hash before applying it and checks the resulting hash afterward. `scripts/rebuild_vsb.py` replaces the payload in a locally obtained 1.3 `.VSB`, preserving its header and trailing block.

| Image | SHA-256 |
|---|---|
| Required original raw image | `b63df176d3dc739e0e24aa66dcbe77a2edceec1d0cc4d02b3e2035dd6e9e3bbd` |
| Patched raw image | `6b64aebfd0f7b700e8ec6abf505070220d55a811e18633726ac572c81be43708` |

Apply the patch with:

```text
python scripts/apply_ips_patch.py original_flash.bin patched_flash.bin patch/nts1_mkii_v1_3_up2_rip.ips
```

Rebuild a `.VSB` from your own official 1.3 file and the patched raw image with:

```text
python scripts/rebuild_vsb.py original.vsb patched_flash.bin experimental.vsb
```

## Status

This is an offline prototype. Neither the new code nor the reconstructed updater file has been tested on hardware. The added code uses a region that is `0xFF` in the supplied dump; whether that area is safe to use on hardware remains unverified.

The experimental `.VSB` includes the original Korg 1.3 firmware with the changes described here. This is an independent research project and is not affiliated with Korg.

## Contents

- `docs/analysis-it.md` — Italian notes from the firmware analysis.
- `docs/patch-notes.md` — patch design and implementation addresses.
- `ghidra/PatchArpFirmware.java` — Ghidra script used to produce the offline prototype.
- `patch/` — compact IPS delta only.
- `scripts/apply_ips_patch.py` — hash-checking patch applicator.
- `scripts/rebuild_vsb.py` — rebuilds the updater container from a locally obtained original `.VSB` and patched raw image.
