# UP2 and RIP patch notes

> **Historical Rev 2 notes.** The current [Rev 3 implementation](../firmware/rev3/Verifica.md) relocates the modified routines. The original addresses below describe the older build.

The prototype targets the raw NTS-1 digital kit mkII 1.3 flash image whose SHA-256 is recorded in the root README.

## Revision 2

The original experimental build is withdrawn. Its two BNE instructions at `0x08056e28` and `0x08056e34` targeted the second halfword of a 32-bit instruction. Both now target `0x08056e3a`, where the branch back to `0x0801cabe` begins. The first branch is shared by all non-RIP patterns.

The encoder now retains the original `A8 BF` (IT GE) bytes at `0x0801d2e8`. The previous `A0 BF` encoding lost the condition on the assignment of the maximum value.

The sum of little-endian 16-bit words modulo 65536 over the official file after its 256-byte header is zero. Revision 2 preserves that property using a data word at `0x08056e3e` after the unconditional return branch. The header and last 1024 bytes remain identical to stock. This observation does not establish which checks the hardware performs.

## Changes

- Extends the arpeggiator label builder and pattern selector from ten entries to twelve.
- Relocates the twelve 8-byte descriptors to `0x08056f00`; the scale table at `0x08044708` remains intact.
- Adds `UP2 ` and `RIP ` descriptors with runtime pattern codes 10 and 11.
- Routes the playback dispatch through a replacement TBB table in the erased-looking region beginning at `0x08056ce0`.
- `UP2` computes `(2 * current_position) % arpeggio_length` before using the existing ascending-note calculation. This remaps the firmware's internal step index; the exact relationship to the held MIDI-note list has not been confirmed on hardware. With an even length, the resulting cycle covers only even positions; with an odd length, it covers all positions.
- `RIP` uses byte `0x2400f54c` as an alternating phase flag. The selector and the existing arpeggiator reset path clear that byte. After the first event the position is held; after the second the normal next position is accepted.
- Extends the encoder clamp to indices 0–11. The existing runtime configuration stores the selected index as a 16-bit value and restores it through the selector.

## Address map

| Address | Purpose |
|---|---|
| `0x0801d258` | UI descriptor builder; upper bound changed to 11 |
| `0x0801d2a4` | Pattern selector entry redirects to the extended helper |
| `0x0801d2a0`, `0x0801d2d0` | Descriptor table pointers redirected to `0x08056f00` |
| `0x0801d2d8` | Encoder clamp changed to 0–11 |
| `0x0801ca2c` | Playback dispatch bound changed to 11 |
| `0x0801ca30` | Original TBB dispatch redirected to the added dispatcher |
| `0x0801caba` | Common arpeggio-step update redirected through the RIP phase handler |
| `0x08056ce0` | Extended selector helper |
| `0x08056d50` | Extended playback dispatcher |
| `0x08056d90` | UP2 index calculation |
| `0x08056e20` | RIP phase handler |
| `0x08056f00` | Twelve pattern descriptors and two new labels |

The code cave is all `0xFF` in the analyzed dump, but its runtime use has not been verified. The repository includes a reconstructed `.VSB` that preserves the official 1.3 header and trailing 0x400-byte block while replacing the 0x7FC00-byte payload. The package structure is checked locally, but neither the Korg PC updater nor the device bootloader has been tested with it. Treat it as experimental; installation and recovery are unverified.
