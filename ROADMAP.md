# MTXT-1 · Roadmap 6.5

## Italiano

- [ ] **Global → Knob Mode**. Scelta persistente fra Catch (Pickup) e Jump per i potenziometri A e B. Disponibile sullo strumento e nella pagina Global dell’editor via SysEx, senza CC dedicati. TYPE resta invariato.
  - **Catch**. Dopo il richiamo di un preset, un cambio di parametro o una modifica remota, il valore resta fermo finché la manopola raggiunge o attraversa il valore corrente. Prima dell’aggancio, ignorare il movimento anche in uscita MIDI.
  - **Jump**. Al primo movimento applicare subito la posizione fisica della manopola.
  - Verificare aggancio da entrambe le direzioni, valori estremi e persistenza dopo il riavvio.
- [ ] **MIDI**. Migrare il protocollo proprietario a SysEx e riservare i CC ai controlli musicali.

## English

- [ ] **Global → Knob Mode**. Save a persistent choice of Catch (Pickup) or Jump for knobs A and B. Expose it on the device and in the editor’s Global page over SysEx, with no dedicated CC. Leave TYPE unchanged.
  - **Catch**. After preset recall, parameter reassignment or remote editing, keep the current value until the knob reaches or crosses it. Suppress outgoing knob messages until pickup.
  - **Jump**. Apply the physical position as soon as the knob moves.
  - Test pickup from both directions, range endpoints and persistence after restart.
- [ ] **MIDI**. Move the proprietary protocol to SysEx and reserve CCs for musical controls.
