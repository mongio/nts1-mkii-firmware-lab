# MTXT-1 6.6 · MIDI · IT / EN

KNOB → ingresso / input · SOUND → uscita / output. Autorizzare SysEx / Allow SysEx. Canale del synth / Match the synth channel.

## CC musicali / Musical CCs

Il secondo numero nella coppia è il controllo fine Korg. Per una manopola a 7 bit usare il primo.  
The second number is the Korg fine control. Use the first one for a 7-bit knob.

| Sezione / Section | Funzione / Parameter | CC | Origine / Origin |
|---|---|---|---|
| System | Master volume | 7/39 | Korg |
| System | NRPN MSB/LSB, data entry | 99/98, 6/38 | Korg |
| OSC | Type, A, B | 53, 54/102, 55/103 | Korg |
| OSC LFO | Rate, depth | 24/56, 26/58 | Korg |
| Filter | Type, cutoff, resonance | 42, 43/107, 44/108 | Korg |
| Sweep | Rate, depth | 46/110, 45/109 | Korg |
| EG | Type, attack, release | 14, 16/48, 19/49 | Korg |
| Tremolo | Rate, depth | 21/51, 20/50 | Korg |
| MOD | Type, A, B | 88, 28/60, 29/61 | Korg |
| Delay | Type, A, B, mix | 89, 30/62, 31/63, 33/113 | Korg |
| Reverb | Type, A, B, mix | 90, 34/114, 35/115, 36/116 | Korg |
| ARP | Pattern, scale, length | 117, 118, 119 | Korg + MTXT |
| Vibrato | Modulation, 0–127, up to ±50 cents | 1 | MTXT |
| Glide | Time, 0–127 | 5 | MTXT |
| HOLD | Off / On | 64 | MTXT |
| Glide | Off / On | 65 | MTXT |
| Legato | Off / On | 68 | MTXT |
| System | Pitch bend range, RPN 0/0, 0–24 semitones, default 2 | 101, 100, 6 | MTXT |
| System | All Sound Off, All Notes Off | 120, 123–127 | Korg |
| System | Reset All Controllers: HOLD off, bend centred, CC1 and RPN cleared. Glide and Legato keep their value | 121 | MTXT |

Off 0–63 · On 64–127. HOLD richiede ARP e SEQ fermi per attivarsi / stop ARP and SEQ to engage HOLD. Program Change 0–31 → P01–P32, Global PC.r / PC.t. Con ARP, SEQ o note attive l’ultimo Program Change attende e parte appena lo strumento è fermo / the latest one waits until ARP, SEQ and notes are idle. Start FA, Continue FB, Stop FC, Clock F8. I messaggi Real Time non hanno canale / Real Time messages are channel-independent.

CC117 → UP DOWN U-D D-U CONV DIV C-D D-C RAND STOC UP2 RIP, valori / values 0, 10, …, 110.  
CC118 → OCT MAJ SUS AUG MIN DIM CHRO PENT DORI WHOL PMIN USER. ONE 0, 5, …, 55. FREE 60, 65, …, 115. KEYS dal pannello / panel only.

**Rimossi / Retired** — CC80, 81, 85, 104, 105, 106, 111, 112. Nessun fallback CC proprietario / no private CC fallback.

## USB SysEx MTX v1

Formato esadecimale / hex format

    F0 7D 4D 54 58 01 ch op data xor F7
    F0 7D 4D 54 58 41 ch id data xor F7

Prima riga richiesta, seconda risposta. 7D è condiviso per uso sperimentale. Controllare tutto il prefisso. Il campo xor copre i quattro byte precedenti. È un controllo di errore, senza autenticazione.  
First line request, second line response. The experimental 7D ID is shared. Check the whole prefix. XOR covers the preceding four bytes and provides error detection only.

Canale / channel 0–15. Il canale 127 è accettato solo dalla richiesta 77, la risposta contiene il canale reale / channel 127 is accepted only by query 77, the reply carries the real channel. Operazioni in decimale / decimal operations.

| Op | Dati / Data |
|---|---|
| 0, 2 | Preset selection and packed restore stream. Use the Librarian. |
| 1 | Query ID. 0–31 step fields, 32–37 rhythm, 73 Glide mode/curve, 74 time, 75 HOLD/Legato, 72 suspended modules (bits 0–3 OSC, MOD, DELAY, REVERB, cleared by the read), 76 audio load in percent (127 = 127 or more), 77 firmware, 78 page, 79 status, 80–87 and 90–121 preset protocol |
| 5 | Glide AUTO = 127 |
| 6 | LIN 0–63, EXP 64–127 |
| 7 | ARP OFF 0–31, ON 32–63, LATCH 64–95, ADD 96–127 |
| 8 | Prepare editor Stop (0) or Start (1) immediately before FC or FA on USB |
| 16–44 | Display focus, field = op − 16 |
| 48–79 | Internal step write, op = 48 + 4 × step (0–7) + field (state, note, velocity, gate) |
| 80–85 | ARP then SEQ, each with swing offset, amount and mode |

Esempio di sola lettura / read-only example, channel 1, ID 066

    TX  F0 7D 4D 54 58 01 00 01 4D 4D F7
    RX  F0 7D 4D 54 58 41 00 4D 42 4E F7

Global e unità logue mantengono i SysEx Korg / Global and logue units retain native Korg SysEx. The USB installer uses its own update mode.
