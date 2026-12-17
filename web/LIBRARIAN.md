# MTXT-1 Editor 5.6.1

Usare Chrome o Edge con Web MIDI e autorizzare SysEx. Il Librarian funziona in accensione normale. Collegare un solo NTS-1 mkII, scegliere il canale del synth e premere **Retrieve**. La coppia KNOB e SOUND viene cercata automaticamente. Non serve selezionare un file per leggere l’inventario.

Le colonne OSC, MOD, DELAY e REVERB contengono 16, 16, 8 e 8 slot. Il trattino indica uno slot non letto. Solo una risposta esplicita di slot vuoto produce **Libero**. **Errore** blocca l’invio. Controllare porte, canale e permessi e ripetere Retrieve se necessario.

Selezionare lo slot, aprire un file .nts1mkiiunit attendibile e controllare il tipo. L’editor verifica l’intestazione ELF ARM, la destinazione mkII, API 2, tipo e dimensione. Non può certificare che il codice dell’unità sia sicuro. Prima di sostituire un’unità, conservare il file originale. La sostituzione cambia anche i preset che fanno riferimento allo slot.

Dopo la conferma l’editor rilegge lo slot e blocca l’invio se l’identificativo o il nome sono cambiati. Dopo l’invio confronta nome, banco e identificativi della nuova unità. Non verifica byte per byte il codice installato. Non scollegare durante la scrittura.

Il rilevamento della versione installata è nella pagina Installer USB. Eseguire la lettura in accensione normale, poi riavviare in modalità update. La revisione MTXT rimane sconosciuta senza una lettura riuscita. Il controllo automatico delle funzionalità MIDI non modifica questo valore.

Test simulato in Chromium con Playwright e Python tramite `python web/tests/librarian.py /percorso/chromium`. Verifica sullo strumento fisico ancora necessaria.
