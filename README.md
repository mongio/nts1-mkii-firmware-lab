# MTXT-1 6.5 · ID 065 · NTS-1 mkII

**6.5 è la versione stabile consigliata, provata su NTS-1 mkII.** Progetto indipendente da Korg. [Apri Editor Lab](https://mongio.github.io/Editor-Lab/mtxt-1/6.5/)

[Editor e installer 6.5](web/MTXT-1-Editor.html) · [Guida e test sul synth](firmware/mtxt/MTXT-1-v6.5.md) · [VSB](firmware/mtxt/MTXT-1-v6.5.vsb) · [MIDI IT/EN](MIDI.md) · [Test e CPU](TESTS.md) · [Sorgenti](firmware/mtxt/src)

1. Prima di aggiornare salva il backup completo con [Editor 6.4](https://mongio.github.io/Editor-Lab/mtxt-1/6.4/). Chiudi poi la scheda.
2. Scarica l’HTML 6.5 con Download raw file. Aprilo in Chrome, autorizza MIDI e SysEx, usa KNOB in ingresso e SOUND in uscita. Il nuovo protocollo rileva la 6.5 in accensione normale. La versione può risultare sconosciuta sulla 6.4.
3. Usa l’installer integrato. Accendi tenendo premuto OSC prima di premere Verifica USB. Dopo il riavvio controlla ID 065. Leggi Global, seleziona la risposta di A/B, salva e riavvia. Jump è il valore iniziale.

Il protocollo privato viaggia su SysEx USB. Non viene inviata alcuna richiesta di compatibilità tramite i vecchi CC. Usa l’editor corrispondente al firmware installato per il Librarian. Chiudi la pagina Glide prima di gestire le memorie. Prima di un eventuale ritorno alla 6.4 ripristina Jump e salva i Global per mantenere leggibili i flag Program Change precedenti.

## English

**6.5 is the recommended stable version, tested on an NTS-1 mkII.** [Open Editor Lab](https://mongio.github.io/Editor-Lab/mtxt-1/6.5/) Save a full backup with the 6.4 editor before upgrading. Close that tab, download the 6.5 HTML via Download raw file, open in Chrome and allow MIDI and SysEx. Select KNOB input and SOUND output. Firmware 6.4 may show as unknown because this editor never probes using legacy CCs.

Use the built-in installer with one mkII connected. Power on holding OSC for update mode. Check the target before confirming and keep power connected until completion. Restart normally and check ID 065. Read Global, select Jump, Catch or Soft for A/B, save and power cycle. Before attempting a downgrade, save Jump in Global so the 6.4 firmware can read the original Program Change flags. Recovery is not guaranteed.

Use the same patch with the same logue units for A/B tests. Recall a preset with cutoff above the physical knob position. Jump takes effect immediately, Catch waits for the current value and Soft scales travel until an endpoint. Check each direction and reload a preset. TYPE, tempo and discrete selectors retain their own behavior. See [MIDI](MIDI.md) for controller assignments.
