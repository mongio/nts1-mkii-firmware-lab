# MTXT-1 6.1 RC1 · ID 061

Build sperimentale per NTS-1 mkII, base Korg 1.03. La release 6.0 resta separata. Inizia con l’editor nuovo e il firmware 060. Le prove 061 sono in emulazione. La correzione del dump va confermata sullo strumento.

## Prova di sola lettura

1. Apri MTXT-1-Editor.html in Chrome, abilita MIDI e SysEx, seleziona KNOB in ingresso e SOUND in uscita sullo stesso canale del synth. Le porte chiamate MIDI non sono quelle dell’editor.
2. Librarian → Retrieve legge solo le intestazioni. Seleziona OSC01 e premi Esporta unità. Se manca il CRC del trasferimento, l’editor confronta due letture complete. Verifica inoltre lunghezza, ELF, intestazione SDK2, identificativi e nome. Un CRC non nullo errato viene rifiutato.
3. Premi Salva file con nome oppure Download. Controlla il file sul disco. In caso di errore annota la riga intera e ripeti Retrieve prima di riprovare. Non sostituire unità fino a verifica del backup.
4. Prova Backup unità, Backup preset e infine Backup completo. Quest’ultimo verifica prima i logue. Gli slot vuoti vengono conteggiati. Il file è pronto in memoria al termine della lettura e va salvato prima di avviare altre operazioni. Se il browser non offre la scelta del percorso, l’editor avvia il download normale.
5. Con 060 ferma SEQ e ARP e non toccare il pannello durante le letture. Con 061 lettura Global e preset ammettono note e riproduzione, conservando i blocchi della memoria condivisa. Scritture e richiami richiedono ancora lo strumento fermo. Global richiede spegnimento e riaccensione manuali dopo il salvataggio.

## Sequencer e pannello

Ferma SEQ e apri SEQ2 con doppio clic su SEQ (con 060 apri ARP2). Attiva almeno un passo nella griglia e premi Scrivi 8 passi. L’editor rilegge l’intera griglia. Esci con lo stesso tasto, premi SEQ per ascoltare e salva il suono in uno slot per conservarlo. ARP1, ARP2, SEQ1 e SEQ2 usano ora il livello base del display. I valori modificati sono temporanei.

## Generazione locale

Nessun VSB 061 distribuito. Richiede il VSB Korg 1.03 originale per Mac, Python 3 con venv, pyelftools e ziglang 0.13.0. Dalla radice del progetto su Mac esegui il comando seguente. Lo script chiede il file originale, installa le dipendenze in un ambiente temporaneo, verifica SHA-256 e salva in Download senza installare nulla sul synth.

    /bin/zsh firmware/rev5/src61/build-mac.zsh

In alternativa, con dipendenze installate, usa Python.

    python3 firmware/rev5/src61/build5.py originale.vsb --out MTXT-1-v6.1-rc1.vsb

SHA-256 atteso ba67b873a1efe6997820cf176cb55871bfc4b0a5b40647b2bee1178085bc61f7

L’aggiornamento è sperimentale. Mantieni alimentazione stabile e copie indipendenti. Nessuna garanzia di recupero. Il ripristino non annulla le scritture già completate.
