# MTXT-1 6.1 RC2 · ID 061

Build sperimentale per NTS-1 mkII, base Korg 1.03.

## Editor e installazione

Scarica [MTXT-1-Editor.html](../../web/MTXT-1-Editor.html) e aprilo in Chrome. In accensione normale scegli Connetti MIDI. Verifica KNOB in ingresso, SOUND in uscita e il canale. In alto, Editor 6.1 indica la versione del file e Firmware indica quella ricevuta dal synth. Il trattino indica che manca una risposta.

Fai un backup completo e salva il file sul computer. In Installer USB usa Abilita MIDI e rileva prima di spegnere. Scegli Usa MTXT-1 6.1 · ID 061. L’immagine integrata coincide con [MTXT-1-v6.1-rc2.vsb](MTXT-1-v6.1-rc2.vsb). Il pulsante prepara e verifica il file. Per installarlo accendi tenendo premuto OSC, verifica USB, controlla la destinazione e conferma. Attendi il termine della scrittura prima di riavviare normalmente. La RC1 sperimentale ha lo stesso ID 061 e richiede la reinstallazione per usare la scrittura diretta della RC2.

Installazione USB della 6.1 RC2 confermata su NTS-1 mkII fisico. I test automatici delle singole funzioni sono stati eseguiti in emulazione.

## Prova di sola lettura

1. Apri MTXT-1-Editor.html in Chrome, abilita MIDI e SysEx, seleziona KNOB in ingresso e SOUND in uscita sullo stesso canale del synth. Le porte chiamate MIDI non sono quelle dell’editor.
2. Librarian → Leggi unità installate legge solo le intestazioni. Seleziona OSC01 e premi Esporta unità. Se manca il CRC del trasferimento, l’editor confronta due letture complete. Verifica inoltre lunghezza, ELF, intestazione SDK2, identificativi e nome. Un CRC non nullo errato viene rifiutato.
3. Premi Salva file con nome oppure Download. Controlla il file sul disco. In caso di errore annota la riga intera e ripeti Leggi unità installate prima di riprovare. Non sostituire unità fino a verifica del backup.
4. Prova Backup unità, Backup preset e infine Backup completo. Quest’ultimo verifica prima i logue. Gli slot vuoti vengono conteggiati. Il file è pronto in memoria al termine della lettura e va salvato prima di avviare altre operazioni. Se il browser non offre la scelta del percorso, l’editor avvia il download normale.
5. Con 060 ferma SEQ e ARP e non toccare il pannello durante le letture. Con 061 lettura Global e preset ammettono note e riproduzione, conservando i blocchi della memoria condivisa. Scritture e richiami richiedono ancora lo strumento fermo. Global richiede spegnimento e riaccensione manuali dopo il salvataggio.

## Controlli bipolari

In OSC → LFO, B regola Pitch a sinistra e Shape a destra. In FILTER → Sweep, B regola la salita a sinistra e la discesa a destra. L’editor mostra la profondità di ciascun lato su scala 0–100, arrotondata dai valori MIDI. Azzera o un doppio clic sulla manopola invia il valore centrale 64.

In DELAY e REVERB, Dry / Wet regola il bilanciamento tra segnale diretto ed effetto. Il cursore va da Dry 100 a Wet 100. Premi 50 / 50 per tornare al centro. La manopola B regola separatamente Depth. In MOD usa B secondo l’algoritmo scelto.

## Sequencer e pannello

Con la 6.1 RC2 ferma il sequencer. Premi Leggi dal synth per conservare i passi che non vuoi modificare. Attiva almeno un passo, modifica la griglia e premi Scrivi 8 passi. L’editor verifica ogni campo e rilegge l’intera sequenza. Premi SEQ per ascoltare. Salva il suono in uno slot per conservarlo.

Swing e ratchet di ARP e SEQ sono indipendenti. Usa i rispettivi comandi di invio dalla schermata normale o da ARP1, ARP2, SEQ1 e SEQ2. Esci dai menu LP e SP prima di scrivere.

### Protocollo MIDI RC2

La richiesta CC105 con valore 79 restituisce 61 quando il dispositivo è pronto, 1 durante la riproduzione e 2 se occupato. Ogni modifica invia CC104 con valore 116, CC104 con il campo 0–37 e CC106 con il valore. La rilettura usa CC105 con il campo. I campi 0–31 sono gli otto passi, 32–34 il ritmo ARP e 35–37 il ritmo SEQ. Un trasferimento interrotto può lasciare modifiche parziali. Rileggi prima di riprovare.

## Generazione locale

La ricompilazione facoltativa richiede il VSB Korg 1.03 originale per Mac, Python 3 con venv, pyelftools e ziglang 0.13.0. Dalla radice del progetto su Mac esegui il comando seguente. Lo script chiede il file originale, installa le dipendenze in un ambiente temporaneo, verifica SHA-256 e salva in Download senza installare nulla sul synth.

    /bin/zsh firmware/rev5/src61/build-mac.zsh

In alternativa, con dipendenze installate, usa Python.

    python3 firmware/rev5/src61/build5.py originale.vsb --out MTXT-1-v6.1-rc2.vsb

SHA-256 atteso d07f298cd622dcc89ff54a9e3dd04cc519a98ea716af2e0c27a85807d0e087f1

L’aggiornamento è sperimentale. Mantieni alimentazione stabile e copie indipendenti. Nessuna garanzia di recupero. Il ripristino non annulla le scritture già completate.
