# MTXT-1 Editor 6.3

Il Librarian ha due schede, **Logue Units** e **Preset**. Per leggere o scrivere le impostazioni generali aprire **Global** dal menu principale.

Usare Chrome o Edge con Web MIDI e autorizzare SysEx. Il Librarian funziona in accensione normale. Collegare un solo NTS-1 mkII, scegliere il canale del synth e premere **Leggi unità installate**. La coppia KNOB e SOUND viene cercata automaticamente. Non serve selezionare un file per leggere l’inventario.

Le colonne OSC, MOD, DELAY e REVERB contengono 16, 16, 8 e 8 slot. Il trattino indica uno slot non letto. Solo una risposta esplicita di slot vuoto produce **Libero**. **Errore** blocca l’invio. Controllare porte, canale e permessi e ripetere Leggi unità installate se necessario.

Selezionare lo slot, aprire un file .nts1mkiiunit attendibile e controllare il tipo. L’editor verifica l’intestazione ELF ARM, la destinazione mkII, API 2, tipo e dimensione. Non può certificare che il codice dell’unità sia sicuro. Prima di sostituire un’unità, conservare il file originale. La sostituzione cambia anche i preset che fanno riferimento allo slot.

Dopo la conferma l’editor rilegge lo slot e blocca l’invio se l’identificativo o il nome sono cambiati. Dopo l’invio confronta nome, banco e identificativi della nuova unità. Non verifica byte per byte il codice installato. Non scollegare durante la scrittura.

## Backup

Prima di sostituire le unità, scegli il backup completo per includere i 48 slot delle unità e i 32 slot dei preset. Al termine salva il file sul computer. Conserva anche gli originali delle unità. Se cambia il contenuto di uno slot, i preset che lo usano possono suonare diversamente.

La versione del firmware viene letta in accensione normale. Per aggiornare il synth segui la [guida della 6.3](../firmware/mtxt/MTXT-1-v6.3.md).
