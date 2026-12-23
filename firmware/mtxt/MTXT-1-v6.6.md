# MTXT-1 6.6 · ID 066

**Versione di prova** su base Korg 1.03, non ancora verificata sullo strumento. La stabile resta la 6.5.

## Editor e installazione

Scarica [MTXT-1-Editor.html](../../web/MTXT-1-Editor.html) e aprilo in Chrome. In accensione normale scegli Connetti MIDI. Verifica KNOB in ingresso, SOUND in uscita e il canale. In alto, Editor 6.5 indica la versione del file e Firmware indica quella ricevuta dal synth. Il trattino indica che manca una risposta.

Prima dell’aggiornamento salva un backup completo con [Editor 6.5](https://mongio.github.io/Editor-Lab/mtxt-1/6.5/). Chiudi quella scheda. L’editor 6.6 riconosce la 6.5 ma ne limita le funzioni. Scegli Usa MTXT-1 6.6 · ID 066. L’immagine integrata coincide con [MTXT-1-v6.6.vsb](MTXT-1-v6.6.vsb). Accendi tenendo premuto OSC, verifica USB, controlla la destinazione e conferma. Attendi il termine prima di riavviare normalmente.

Al riavvio controlla che il synth risponda con ID 066. Prima prova solo la lettura di Global e preset.

## Novità della 6.6 e prove sul synth

Il **controllo del carico** misura il lavoro del ciclo audio. Se per circa 85 ms supera il 97% del tempo disponibile, sospende un modulo e lo indica sul display: **CPUr** riverbero, **CPUd** delay, **CPUM** modulazione, **CPUO** oscillatore utente. Un effetto sospeso lascia passare il segnale diretto. Se l’oscillatore da solo è troppo pesante viene silenziato. Cambia TYPE per riattivare. Il controllo non protegge da un’unità che entra in un ciclo infinito o che scrive fuori dalla sua memoria.

1. **Carico**. Collega l’editor. Accanto a Firmware appare CPU in percentuale. Annota il valore con i tuoi suoni abituali: nessuno deve provocare sospensioni.
2. **Sovraccarico**. Abbassa il volume. Carica la combinazione di unità che bloccava lo strumento. Il display deve mostrare CPU e il pannello deve tornare a rispondere. Cambia TYPE su quel modulo e verifica che riprenda.
3. **CC121**. Attiva HOLD con CC64, tieni una nota, invia CC121. La nota termina, Glide e Legato restano invariati.
4. **Pitch bend**. In EG imposta 12, muovi il bend e verifica un’ottava. Riporta a 2. Il valore torna a 2 all’accensione.
5. **Vibrato**. Muovi la rotella CC1 fino a zero e verifica che l’intonazione torni esatta.
6. **Program Change**. Con SEQ in corsa invia un Program Change. Il suono cambia allo Stop.
7. **Canale**. Scegli nell’editor un canale sbagliato. Dopo circa un secondo deve passare a quello giusto.
8. **Preset**. Salva due volte lo stesso slot e richiamalo.

## Risposta delle manopole

Accendi tenendo premuto REVERB per entrare in Global. Dopo PC.t e prima di CAL, TYPE porta alla voce che mostra direttamente JUMP, CtCH o Soft. Usa B per scegliere, salva con ARP e riavvia. In alternativa usa Global → Manopole A/B nell’editor. Il valore vale per entrambi i potenziometri ed è indipendente dai preset.

- **Jump** è il comportamento iniziale. Il valore segue subito la posizione fisica.
- **Catch** conserva il valore corrente fino a quando la manopola lo raggiunge o lo attraversa. La tolleranza è di due punti su 1023.
- **Soft** rimappa la corsa dal valore corrente fino ai due estremi. A fine corsa la manopola si riallinea.

Prova un preset con cutoff alto e A fisicamente in basso. Ripeti in senso inverso, poi muovi il cutoff dall’editor e verifica il nuovo aggancio. Prova separatamente B, LFO, Sweep, Tremolo, mix degli effetti e tempo del Glide. Sono inclusi anche lunghezza ARP, swing e probabilità del ratchet nelle pagine fisse. TYPE, BPM, selettori discreti, Global e modifiche dirette dei passi conservano il comportamento specifico. Per tornare alla 6.4 imposta prima Jump, salva e riavvia per preservare la lettura dei flag PC.

## Glide e preset

Tieni EG e gira TYPE a destra di uno scatto. Rilascia EG. La pagina GLId resta aperta fino a un clic su EG.

| Comando | Risultato |
|---|---|
| TYPE | OFF disattiva il Glide. ON scorre anche tra note staccate. AUTO richiede sovrapposizione. |
| A | LIN lineare in semitoni, EXP esponenziale approssimata con partenza rapida |
| B | Durata in millisecondi, da circa 5 a 5000 |
| Doppio clic EG fuori pagina | Legato, che governa il riattacco dell’inviluppo |

Salva due suoni con tempi e Legato diversi. Richiamali e premi ↻ in Editor MIDI → EG. Controlla che HOLD non cambi. I preset precedenti richiamano il Legato Global e disabilitano Glide. Il record resta di 536 byte. Il campo riservato prog[127] contiene la firma e le impostazioni solo nella copia preset. Prima del caricamento viene ripristinato il campo nativo.

Per la prova audio usa prima ON con due note distanti un’ottava. Poi in AUTO alterna note separate e sovrapposte. Verifica anche pitch bend, ARP, SEQ e un oscillatore logue. Controlla eventuali scatti, note bloccate e carico con effetti attivi.

CC5 imposta il tempo. CC65 disattiva a 0–63 e attiva a 64–127. AUTO, curva e stato ARP sono ora controllati da SysEx. Vedi la [tabella MIDI](../../MIDI.md).

## Prove specifiche della 6.6

1. **HOLD**. Ferma SEQ e ARP. Seleziona AHR. Tieni premuto EG, gira TYPE a sinistra di uno scatto e controlla che appaia HOLD. Rilascia EG. Premi e rilascia una nota e poi una seconda. Deve restare l’ultima. Ripeti EG + TYPE a sinistra per disattivare. Controlla che appaia OFF e che il tipo resti AHR. Ogni pressione consente un solo cambio. Per scegliere un altro inviluppo gira TYPE con EG rilasciato. Ripeti mentre stai ancora suonando una nota. Questa deve suonare fino al rilascio del tasto. Un inviluppo che decade fino al silenzio può esaurirsi anche col gate aperto.
2. **Tremolo**. Tieni EG per almeno due secondi, poi regola A (velocità) e B (profondità). Ripeti muovendoli subito. Verifica che il tremolo cambi senza attivare HOLD. Controlla anche il clic breve. Avviando ARP o SEQ termina la tenuta manuale.
3. **LATCH**. Con ARP attivo, controlla il passaggio da LATC ad ATCH una volta sola. Prova ADD e il ritorno a ON. Verifica il rilascio delle note via MIDI.
4. **EG dal vivo**. Dalla schermata normale fai due clic brevi su EG. Inizia il secondo entro circa 250 ms dal rilascio del primo. Il display mostra LEG1 quando attivi Legato e LEG0 quando lo disattivi. Un solo clic seleziona subito EG. Una seconda pressione prolungata lascia disponibile il Tremolo senza cambiare Legato. Apri Editor MIDI → EG. Prova HOLD (CC64) e Legato (CC68). Valori 0–63 disattivano e 64–127 attivano. Usa ↻ per rileggere lo stato. Per sentire il legato sovrapponi due note con attacco lento. Il comando modifica il comportamento delle note successive. Verifica che dopo il riavvio torni il Legato salvato in Global. Salvando il preset si memorizza il Legato effettivo.
5. **Global**. Leggi i valori e annota canale, PC.r e PC.t. Ferma sequencer e arpeggiatore, disattiva HOLD e rilascia i tasti. Cambia una sola impostazione e salva. Lascia aperta la pagina. Riavvia il synth, seleziona il canale salvato e premi Leggi Global. Verifica anche dal pannello che PC.r e PC.t siano invariati. Prova poi a modificarli, riavvia e prova ricezione e trasmissione di Program Change. Ripristina le impostazioni iniziali.
6. **Regressioni**. Prova il richiamo di due preset con sequenze differenti, la scrittura degli otto passi da fermo, Avvia e Ferma, e la lettura delle unità logue. Controlla che non rimangano note sospese.

## MIDI e memoria

Global usa la richiesta Korg 0x0E e il dump 0x51. Il blocco contiene 32 byte, codificati in 37 byte MIDI. L’editor parte dalla lettura originale e controlla che nulla sia cambiato prima di inviare. Modifica i parametri nei byte 4–18. Modifica i byte 24–27 solo quando cambia un flag PC o la risposta A/B e trova spazio vuoto o una firma MT compatibile. Attende 0x23 e confronta tutti i byte alla rilettura. Il confronto aggiuntivo dopo il riavvio richiede la stessa sessione dell’editor e gli stessi identificativi di porta. Con porte riassegnate controlla i valori manualmente. Il messaggio di conferma della scrittura da solo non prova la persistenza dopo lo spegnimento.

Il protocollo SysEx MTX usa la richiesta 75 per leggere HOLD e Legato. La richiesta 77 restituisce la revisione 66.

## Prova del pannello

1. Esci da LP, SP e dalle pagine fisse di ARP e SEQ sullo strumento. Rilascia i pulsanti. Connetti l’editor e attendi ID 066.
2. Seleziona FILTER nell’editor. Verifica il LED e muovi A e B. Dovresti vedere per circa un secondo la lettera della manopola e il valore MIDI. Sul synth A deve regolare Cutoff e B Resonance.
3. Passa a Sweep. A regola la velocità e B la profondità. Verifica i due lati dello zero. Ripeti per OSC e LFO, poi per EG e Tremolo.
4. Seleziona un effetto in DELAY o REVERB. Muovi Dry / Wet. B fisica segue il mix e al centro deve apparire bALn. Seleziona di nuovo la pagina principale per tornare a Depth. Anche un pulsante fisico riporta alla gestione locale.
5. Con un menu preset o una pagina fissa aperti, verifica che i comandi di visualizzazione non cambino pagina. I normali CC dei parametri continuano a modificare il suono. Rileggi gli otto passi per confrontarli con quelli iniziali.

La selezione automatica riguarda OSC, FILTER, EG, MOD, DELAY e REVERB. L’editor invia il cambio di sezione al synth. La selezione di una pagina sul synth non apre automaticamente quella pagina nell’editor. I valori MIDI ricevuti aggiornano i controlli senza ritrasmissione.

## Messaggi del pannello

Il seguito del pannello usa un solo SysEx per variazione. I campi 0–5 selezionano una sezione, 6–17 indicano A e B, 18–23 i parametri secondari, 24–25 i due mix e 26–28 le sottopagine.

## Prova di sola lettura

1. Apri MTXT-1-Editor.html in Chrome, abilita MIDI e SysEx, seleziona KNOB in ingresso e SOUND in uscita sullo stesso canale del synth. Le porte chiamate MIDI non sono quelle dell’editor.
2. Librarian → Leggi unità installate legge solo le intestazioni. Seleziona OSC01 e premi Esporta unità. Se manca il CRC del trasferimento, l’editor confronta due letture complete. Verifica inoltre lunghezza, ELF, intestazione SDK2, identificativi e nome. Un CRC non nullo errato viene rifiutato.
3. Premi Salva file con nome oppure Download. Controlla il file sul disco. In caso di errore annota la riga intera e ripeti Leggi unità installate prima di riprovare. Non sostituire unità fino a verifica del backup.
4. Prova Backup unità, Backup preset e infine Backup completo. Quest’ultimo verifica prima i logue. Gli slot vuoti vengono conteggiati. Il file è pronto in memoria al termine della lettura e va salvato prima di avviare altre operazioni. Se il browser non offre la scelta del percorso, l’editor avvia il download normale.
5. La lettura dei preset ammette note e riproduzione. Scritture e richiami richiedono ancora lo strumento fermo. Global richiede spegnimento e riaccensione manuali dopo il salvataggio.

## Controlli bipolari

In OSC → LFO, B regola Pitch a sinistra e Shape a destra. In FILTER → Sweep, B regola la salita a sinistra e la discesa a destra. L’editor mostra la profondità di ciascun lato su scala 0–100, arrotondata dai valori MIDI. Azzera o un doppio clic sulla manopola invia il valore centrale 64.

In DELAY e REVERB, Dry / Wet regola il bilanciamento tra segnale diretto ed effetto. Il cursore va da Dry 100 a Wet 100. Premi 50 / 50 per tornare al centro. La manopola B regola separatamente Depth. In MOD usa B secondo l’algoritmo scelto.

## Sequencer e pannello

Apri **Editor MIDI → SEQ** e premi **Ferma**. Premi Leggi dal synth per conservare i passi che non vuoi modificare. Attiva almeno un passo, modifica la griglia e premi Scrivi 8 passi. L’editor verifica ogni campo e rilegge l’intera sequenza. Premi **Avvia** per ascoltare la sequenza interna e **Ferma** per arrestarla. Questi comandi lasciano intatte le modifiche locali ancora da inviare. Prima di avviare esci da LP e SP e rilascia i pulsanti del synth. Salva il suono in uno slot per conservarlo.

Swing e ratchet di ARP e SEQ sono indipendenti. Usa i rispettivi comandi di invio dalla schermata normale o da ARP1, ARP2, SEQ1 e SEQ2. Esci dai menu LP e SP prima di scrivere.

### Protocollo MIDI 6.6

L’editor prepara il trasporto con un SysEx di breve durata e invia Start o Stop MIDI Real Time. I messaggi esterni ordinari seguono il percorso Korg. Evita il rinvio verso altre macchine perché Start e Stop non sono filtrati per canale.

Lo stato 79 restituisce 61 quando il dispositivo è pronto, 1 durante la riproduzione e 2 se occupato. Ogni modifica di un campo usa un messaggio SysEx seguito dalla verifica in lettura.

## Generazione locale

La ricompilazione facoltativa richiede il VSB Korg 1.03 originale per Mac, Python 3 con venv, pyelftools e ziglang 0.13.0. Dalla radice del progetto su Mac esegui il comando seguente. Lo script chiede il file originale, installa le dipendenze in un ambiente temporaneo, verifica SHA-256 e salva in Download senza installare nulla sul synth.

    /bin/zsh firmware/mtxt/src/build-mac.zsh

In alternativa, con dipendenze installate, usa Python.

    python3 firmware/mtxt/src/build.py originale.vsb --out MTXT-1-v6.6.vsb

SHA-256 atteso 47c3f424bd445fb9f043dcc336068a963b53ac8906cb2c8a446c1f207f991804

Mantieni alimentazione stabile e copie indipendenti. Nessuna garanzia di recupero. Il ripristino non annulla le scritture già completate.
