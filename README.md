# MTXT-1 6.3 · NTS-1 mkII

**Versione ufficiale e consigliata del progetto MTXT-1 · ID 063**

La 6.3 è l’ultima versione stabile, provata su un Korg NTS-1 digital kit mkII fisico. È basata sul firmware Korg 1.03. MTXT-1 è un progetto indipendente.

[Editor e installer USB con firmware incluso](web/MTXT-1-Editor.html) · [Guida e installazione](firmware/mtxt/MTXT-1-v6.3.md) · [Firmware separato](firmware/mtxt/MTXT-1-v6.3.vsb) · [Sorgenti](firmware/mtxt/src) · [Rapporto di verifica](TESTS.md)

Scarica il file HTML con **Download raw file** e aprilo in Chrome. Collega un solo mkII, scegli KNOB in ingresso e SOUND in uscita. Prima di installare, esegui un [backup](web/LIBRARIAN.md) e salva il file sul computer.

Se hai già installato la 6.3 **EG + TYPE ←**, il firmware è identico e puoi usare direttamente l’editor. Se hai una 6.3 precedente, scegli **Reinstalla** dopo il backup. Tutte le varianti 6.3 riportano ID 063.

## Cosa cambia

- **EG** · Doppio clic per attivare o disattivare Legato. Il display mostra LEG1 o LEG0. Con ARP e SEQ fermi tieni EG e gira TYPE di uno scatto a sinistra per alternare HOLD e OFF. Rilascia EG fra due cambi. Per il Tremolo tieni premuto EG e regola A (velocità) e B (profondità) quando vuoi. Per scegliere l’inviluppo gira TYPE dopo aver rilasciato EG.
- **ARP** · Il precedente HOLD si chiama LATCH. ADD resta invariato.
- **Editor MIDI → EG** · HOLD e Legato sono comandi temporanei, accessibili anche con CC64 e CC68. Il sequencer interno rimane in Editor MIDI → SEQ.
- **Global** · Lettura e salvataggio tramite SysEx Korg con confronto di 32 byte. Dopo il riavvio verifica i valori salvati con Leggi Global. Controlla in particolare PC.r e PC.t.
- **Librarian** · Preset e Logue Units restano separati dai Global.

## English

**MTXT-1 6.3 is the latest recommended stable version, tested on a physical Korg NTS-1 mkII.** If you already installed the EG + TYPE ← build, you have the same firmware. Open the downloaded HTML file in Chrome, allow SysEx and select KNOB for input and SOUND for output. Back up your data before installing. Double-tap EG to toggle Legato (LEG1 or LEG0). With ARP and SEQ stopped, hold EG and turn TYPE left to toggle HOLD once per press. Hold EG and adjust A or B at any time for Tremolo. Release EG before selecting the envelope with TYPE. ARP latch now scrolls LATCH. CC64 controls manual hold and CC68 overrides EG legato until restart. Both use 0–63 for off and 64–127 for on. Read Global again after restarting to verify both Program Change flags.

Independent project, unaffiliated with Korg.
