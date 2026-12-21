# MTXT-1 6.4 · NTS-1 mkII

**Versione ufficiale e consigliata · Glide e Legato nei preset · ID 064**

MTXT-1 6.4 è stata provata con esito positivo su un Korg NTS-1 digital kit mkII fisico.

[Editor e installer USB con firmware incluso](web/MTXT-1-Editor.html) · [Guida e installazione](firmware/mtxt/MTXT-1-v6.4.md) · [Firmware separato](firmware/mtxt/MTXT-1-v6.4.vsb) · [Sorgenti](firmware/mtxt/src) · [Rapporto di verifica](TESTS.md)

Scarica il file HTML con **Download raw file** e aprilo in Chrome. Collega un solo mkII, scegli KNOB in ingresso e SOUND in uscita. Prima di installare, esegui un [backup](web/LIBRARIAN.md) e salva il file sul computer.

Tieni EG e gira TYPE verso destra. Rilascia EG e scegli con TYPE fra OFF, ON e AUTO (solo note sovrapposte). A seleziona LIN o EXP, B regola il tempo fra circa 5 ms e 5 s. Premi EG per uscire.

## Cosa cambia

- **EG** · Doppio clic per attivare o disattivare Legato. Il display mostra LEG1 o LEG0. Con ARP e SEQ fermi tieni EG e gira TYPE di uno scatto a sinistra per alternare HOLD e OFF. Rilascia EG fra due cambi. Per il Tremolo tieni premuto EG e regola A (velocità) e B (profondità) quando vuoi. Per scegliere l’inviluppo gira TYPE dopo aver rilasciato EG.
- **ARP** · Il precedente HOLD si chiama LATCH. ADD resta invariato.
- **Editor MIDI → EG** · Il preset memorizza Legato e Glide. HOLD resta dal vivo. Dopo il richiamo premi ↻ per rileggere i valori. Il sequencer interno rimane in Editor MIDI → SEQ.
- **Global** · Lettura e salvataggio tramite SysEx Korg con confronto di 32 byte. Dopo il riavvio verifica i valori salvati con Leggi Global. Controlla in particolare PC.r e PC.t.
- **Librarian** · Preset e Logue Units restano separati dai Global.

## English

MTXT-1 6.4 is the official recommended version, tested on a physical Korg NTS-1 digital kit mkII. Download the HTML, open it in Chrome and select KNOB input and SOUND output. Back up before flashing. Hold EG and turn TYPE right, release EG, then turn TYPE to select OFF, ON or AUTO (overlapping notes). A selects LIN or EXP, B sets time. Tap EG to exit. Presets store Legato and Glide. HOLD stays live. Refresh with ↻ after recall. Older presets select Global Legato and disable Glide.

Independent project, unaffiliated with Korg.
