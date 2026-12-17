# MTXT-1 5.8 RC1 · NTS-1 mkII · ID 058

Versione sperimentale su base Korg 1.03. Formato preset invariato dalla 5.7. Test su ARM emulato e Chromium con porte simulate. Da verificare sullo strumento, in particolare la lettura completa delle unità logue via SysEx. La lettura dei nomi usa un comando separato.

## Prima prova

1. Installa il VSB dalla pagina firmware dell’editor. Dopo il riavvio normale collega KNOB e SOUND, abilita SysEx e verifica 058 nella pagina firmware. Ferma il sequencer e lascia chiusi LP e SP.
2. Leggi i 32 preset. Esporta uno slot occupato come .mtxtpreset. Nel Librarian recupera l’elenco, seleziona un’unità occupata ed esportala come .nts1mkiiunit. Se il trasferimento fallisce, conserva gli originali e annota banco, slot ed errore. Evita il ripristino finché non hai verificato le esportazioni.
3. Prova il backup completo. Conserva una copia separata. Per la prima prova di importazione usa uno slot libero e verifica il richiamo dopo il riavvio.

## Suoni e pannello

I controlli MIDI in tempo reale modificano lo strumento. Per modifiche locali invia prima i parametri e, se necessario, la sequenza e il ritmo con i relativi comandi. Salva dal synth registra lo stato effettivo in P01–P32. Richiama agisce sul synth e non riallinea tutte le manopole grafiche. Il salvataggio locale del browser resta separato.

Doppio OSC apre LP, doppio FILTER apre SP. TYPE sceglie, OSC carica in LP e FILTER salva in SP. MOD annulla entrambi senza scrivere. Il menu rimane aperto fino alla scelta. In caso di busy attendi la fine del trasferimento e rileggi lo slot prima di riprovare.

## Archivi

Backup preset, unità o completo in .mtxtbackup. Sono disponibili 16 OSC, 16 MOD, 8 DELAY e 8 REVERB. I preset fanno riferimento agli slot e possono cambiare suono dopo una sostituzione. Usa solo file fidati. Gli hash rilevano danni accidentali e non certificano la provenienza.

Controlla i conflitti prima di confermare. Il ripristino scrive prima le unità poi i preset e rilegge i dati. Le posizioni vuote nell’archivio non cancellano contenuti sul synth. Al primo errore il trasferimento si ferma. Gli slot già scritti restano modificati. Non scollegare lo strumento durante la scrittura.

## Verifica

SHA-256 del VSB 0354708aafdfb9dcd57d2a0cb8b2374657c0e2f6ebaca78228a8056c3ee9da0e

Da root con le dipendenze del progetto, Unicorn, Playwright e Chromium, eseguire con Python i test in src58. test5.py e test_presets.py ricevono il VSB originale e quello 5.8, test_remote.py e test_recall.py il solo originale, test_backup.py e test_editor.py l’originale e il percorso di Chromium, test_library.py il percorso di Chromium.
