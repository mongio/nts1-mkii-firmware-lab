# NTS-1 mkII firmware lab

> **Revision 2 · experimental, untested on hardware.** Discard the first build (SHA-256 starting with `0d6dcb05`). It has a playback branch error and a TYPE selector error. The filename is unchanged. Check the full hash below to identify revision 2.

Static reverse-engineering notes and an experimental firmware modification for the Korg NTS-1 digital kit mkII firmware 1.3.

The first experiment adds two arpeggiator patterns:

- **UP2** reads positions `0, 2, 4, 6, ...` modulo the configured arpeggio length. For an even length it visits only even positions; for an odd length it eventually visits every position.
- **RIP** triggers each position twice before advancing.

UP2 remaps the firmware's internal step index. The [Korg manual](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/3-4_Edit_Arp.htm) describes arpeggio length as playback duration, so the exact relationship between these indices and the held MIDI notes still needs confirmation on hardware.

## Experimental updater file · revision 2

This revision corrects two RIP branches, preserves the original TYPE conditional instruction and restores the original 16-bit sum. The package still reports version 1.3. The Windows updater may skip it when 1.3 is already installed. No recovery procedure has been verified.

[`firmware/nts1_mkii_v1_3_arp_up2_rip_experimental.VSB`](firmware/nts1_mkii_v1_3_arp_up2_rip_experimental.VSB) is a reconstructed Korg updater container for testing. Its 256-byte header and trailing 0x400-byte block are copied unchanged from the official 1.3 package; the 0x7FC00-byte firmware payload is replaced with the modified raw image.

SHA-256: `197dbf5128cfdad43bb870072a927f5784ab45082bb77d2b96edaf14e88f39f2`

The file has the expected container length and header structure. It has **not** been run through Korg's updater or accepted by an NTS-1 mkII bootloader. The device may reject it, malfunction, or require recovery with the official updater. Keep the official 1.3 updater and original firmware available before attempting installation.

## Reproducible patch

`patch/nts1_mkii_v1_3_up2_rip.ips` is a compact delta for the raw 1.3 firmware payload. The patcher checks the original image hash before applying it and checks the resulting hash afterward. `scripts/rebuild_vsb.py` replaces the payload in a locally obtained 1.3 `.VSB`, preserving its header and trailing block.

| Image | SHA-256 |
|---|---|
| Required original raw image | `b63df176d3dc739e0e24aa66dcbe77a2edceec1d0cc4d02b3e2035dd6e9e3bbd` |
| Patched raw image | `d08f3995dc24afe62920e2d344809f532a1eb1a374218f29fb1d196f2614304d` |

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
