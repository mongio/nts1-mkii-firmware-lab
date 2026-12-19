# MTXT-1 6.2 · ID 062

Versione ufficiale del progetto MTXT-1 per NTS-1 mkII, basata su Korg 1.03. Firmware indipendente, non affiliato a Korg.

## Editor e installazione

Scarica [MTXT-1-Editor.html](../../web/MTXT-1-Editor.html) e aprilo in Chrome. In accensione normale scegli Connetti MIDI. Verifica KNOB in ingresso, SOUND in uscita e il canale. In alto, Editor 6.2 indica la versione del file e Firmware indica quella ricevuta dal synth. Il trattino indica che manca una risposta.

Fai un backup completo e salva il file sul computer. In Installer USB usa Abilita MIDI e rileva prima di spegnere. Scegli Usa MTXT-1 6.2 · ID 062. L’immagine integrata coincide con [MTXT-1-v6.2.vsb](MTXT-1-v6.2.vsb). Il pulsante prepara e verifica il file. Per installarlo accendi tenendo premuto OSC, verifica USB, controlla la destinazione e conferma. Attendi il termine della scrittura prima di riavviare normalmente.

La 6.2 è stata provata su NTS-1 mkII fisico. Dopo il riavvio controlla che il firmware rilevato sia 6.2 · ID 062. Se hai già installato la RC2, il firmware è identico e puoi usare direttamente il nuovo editor. Se hai la RC1, scegli Reinstalla perché il numero 062 è invariato.

## Prova del pannello

1. Esci da LP, SP e dalle pagine fisse di ARP e SEQ sullo strumento. Rilascia i pulsanti. Connetti l’editor e attendi ID 062.
2. Seleziona FILTER nell’editor. Verifica il LED e muovi A e B. Dovresti vedere per circa un secondo la lettera della manopola e il valore MIDI. Sul synth A deve regolare Cutoff e B Resonance.
3. Passa a Sweep. A regola la velocità e B la profondità. Verifica i due lati dello zero. Ripeti per OSC e LFO, poi per EG e Tremolo.
4. Seleziona un effetto in DELAY o REVERB. Muovi Dry / Wet. B fisica segue il mix e al centro deve apparire bALn. Seleziona di nuovo la pagina principale per tornare a Depth. Anche un pulsante fisico riporta alla gestione locale.
5. Con un menu preset o una pagina fissa aperti, verifica che i comandi di visualizzazione non cambino pagina. I normali CC dei parametri continuano a modificare il suono. Rileggi gli otto passi per confrontarli con quelli iniziali.

La selezione automatica riguarda OSC, FILTER, EG, MOD, DELAY e REVERB. L’editor invia il cambio di sezione al synth. La selezione di una pagina sul synth non apre automaticamente quella pagina nell’editor. I valori MIDI ricevuti aggiornano i controlli senza ritrasmissione.

## Messaggi del pannello

Solo dopo aver rilevato ID 062 su KNOB e SOUND, l’editor invia sul canale selezionato CC111 con valore 126, CC111 con il campo e CC112 con il valore da mostrare. I campi 0–5 selezionano una sezione, 6–17 indicano A e B, 18–23 i parametri secondari, 24–25 i due mix e 26–28 le sottopagine. Il firmware ignora le sequenze incomplete scadute e dà priorità alle operazioni di memoria. Il test test_follow.py verifica la selezione, le chiamate ai LED, il testo, i potenziometri e l’integrità della sequenza in emulazione.

## Prova di sola lettura

1. Apri MTXT-1-Editor.html in Chrome, abilita MIDI e SysEx, seleziona KNOB in ingresso e SOUND in uscita sullo stesso canale del synth. Le porte chiamate MIDI non sono quelle dell’editor.
2. Librarian → Leggi unità installate legge solo le intestazioni. Seleziona OSC01 e premi Esporta unità. Se manca il CRC del trasferimento, l’editor confronta due letture complete. Verifica inoltre lunghezza, ELF, intestazione SDK2, identificativi e nome. Un CRC non nullo errato viene rifiutato.
3. Premi Salva file con nome oppure Download. Controlla il file sul disco. In caso di errore annota la riga intera e ripeti Leggi unità installate prima di riprovare. Non sostituire unità fino a verifica del backup.
4. Prova Backup unità, Backup preset e infine Backup completo. Quest’ultimo verifica prima i logue. Gli slot vuoti vengono conteggiati. Il file è pronto in memoria al termine della lettura e va salvato prima di avviare altre operazioni. Se il browser non offre la scelta del percorso, l’editor avvia il download normale.
5. Con 062 lettura Global e preset ammettono note e riproduzione, conservando i blocchi della memoria condivisa. Scritture e richiami richiedono ancora lo strumento fermo. Global richiede spegnimento e riaccensione manuali dopo il salvataggio.

## Controlli bipolari

In OSC → LFO, B regola Pitch a sinistra e Shape a destra. In FILTER → Sweep, B regola la salita a sinistra e la discesa a destra. L’editor mostra la profondità di ciascun lato su scala 0–100, arrotondata dai valori MIDI. Azzera o un doppio clic sulla manopola invia il valore centrale 64.

In DELAY e REVERB, Dry / Wet regola il bilanciamento tra segnale diretto ed effetto. Il cursore va da Dry 100 a Wet 100. Premi 50 / 50 per tornare al centro. La manopola B regola separatamente Depth. In MOD usa B secondo l’algoritmo scelto.

## Sequencer e pannello

Apri **Editor MIDI → SEQ** e premi **Ferma**. Premi Leggi dal synth per conservare i passi che non vuoi modificare. Attiva almeno un passo, modifica la griglia e premi Scrivi 8 passi. L’editor verifica ogni campo e rilegge l’intera sequenza. Premi **Avvia** per ascoltare la sequenza interna e **Ferma** per arrestarla. Questi comandi lasciano intatte le modifiche locali ancora da inviare. Prima di avviare esci da LP e SP e rilascia i pulsanti del synth. Salva il suono in uno slot per conservarlo.

Swing e ratchet di ARP e SEQ sono indipendenti. Usa i rispettivi comandi di invio dalla schermata normale o da ARP1, ARP2, SEQ1 e SEQ2. Esci dai menu LP e SP prima di scrivere.

### Protocollo MIDI 6.2

Dopo ID 062, la risposta 62 a CC105 con valore 76 abilita il trasporto diretto. Il campo 29 del protocollo del pannello accetta 1 per avviare e 0 per fermare. L’editor verifica lo stato dopo il comando. Se manca il supporto diretto, usa MIDI Start e Stop standard. In emulazione la RC1 richiede di attivare prima il sequencer sul synth.

La richiesta CC105 con valore 79 restituisce 61 quando il dispositivo è pronto, 1 durante la riproduzione e 2 se occupato. Ogni modifica invia CC104 con valore 116, CC104 con il campo 0–37 e CC106 con il valore. La rilettura usa CC105 con il campo. I campi 0–31 sono gli otto passi, 32–34 il ritmo ARP e 35–37 il ritmo SEQ. Un trasferimento interrotto può lasciare modifiche parziali. Rileggi prima di riprovare.

## Generazione locale

La ricompilazione facoltativa richiede il VSB Korg 1.03 originale per Mac, Python 3 con venv, pyelftools e ziglang 0.13.0. Dalla radice del progetto su Mac esegui il comando seguente. Lo script chiede il file originale, installa le dipendenze in un ambiente temporaneo, verifica SHA-256 e salva in Download senza installare nulla sul synth.

    /bin/zsh firmware/rev5/src62/build-mac.zsh

In alternativa, con dipendenze installate, usa Python.

    python3 firmware/rev5/src62/build5.py originale.vsb --out MTXT-1-v6.2.vsb

SHA-256 atteso 01c289ebeb345fae88859be89815f7407675974523a2ac114d6e7181617ae225

Mantieni alimentazione stabile e copie indipendenti. Nessuna garanzia di recupero. Il ripristino non annulla le scritture già completate.
