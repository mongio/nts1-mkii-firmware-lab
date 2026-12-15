# NTS-1 digital kit mkII — localizzazione nel firmware 1.3

> **Analisi iniziale.** La [verifica della Rev 3](../firmware/rev3/Verifica.md) aggiorna lo stato delle prove su hardware e del ripristino.

Analisi statica dell’immagine firmware contenuta nell’updater Windows 1.3. Gli indirizzi sotto sono indirizzi di esecuzione (base flash `0x08000000`); le funzioni Ghidra sono ancora nominate `FUN_...` e non sono state modificate né rinominate nel progetto.

## Oscillatore

- Tabella descrittori a `0x08048bc8`: `OFF`, `SAW`, `TRI`, `SQR`, `VPM`, `NOISE`, `USER`.
- Gestore selezione a `FUN_0804f9b0` (`0x0804f9b0`). Per gli indici `0–5` seleziona le forme standard; dall’indice `6` entra nel percorso che elenca/carica oscillatori utente.
- Nel ciclo DSP `FUN_080528d0`, il byte `stato +0xCC` seleziona un fattore da una tabella a `0x08048bac` per i sei modi standard; i modi utente seguono il valore di ripiego. Questo dimostra che la selezione del menu entra nel percorso audio, anche se la generazione interna delle singole forme d’onda va ancora ricostruita.
- Il firmware contiene anche il modulo d’esempio `Waves` dell’SDK, ma è distinto dal codice delle forme standard.

## Filtro

- Tabella a `0x08048c00`: `LP 2`, `LP 4`, `BP 2`, `BP 4`, `HP 2`, `HP 4`, `Thru`.
- Gestore della scelta a `FUN_08050564` (`0x08050564`); aggiorna il modo filtro nello stato condiviso e il parametro associato. `FUN_08050700` (`0x08050700`) aggiorna un altro parametro del filtro, saltando l’aggiornamento quando è selezionato `Thru`.
- Il ciclo audio principale è `FUN_080528d0` (`0x080528d0`). Legge il modo filtro dal byte `stato +0xCD` e contiene rami distinti per gli indici `0–5`, con coefficienti che corrispondono alle risposte LP/BP/HP a 2 o 4 poli; il ramo predefinito realizza `Thru`. Questo collega la tabella del pannello al trattamento audio.
- `FUN_0802d028` è un’altra routine audio multistadio trovata nel firmware, ma non ho ancora dimostrato che sia collegata alla tabella LP/BP/HP: non va confusa con il percorso appena mappato.

## Inviluppo

- Tabella a `0x08048c38`: `ADSR`, `AHR`, `AR`, `AR LOOP`, `OPEN`.
- Gestore della scelta a `FUN_08050ac0` (`0x08050ac0`); aggiorna il modo in stato condiviso e le relative opzioni.
- `FUN_080528d0` legge il modo inviluppo dal byte `stato +0xCE`; il valore `OPEN` (`4`) esclude il normale ramo di inviluppo. La parte di codice che aggiorna con precisione tempi e fasi resta da decodificare: Ghidra non ricostruisce correttamente un salto indiretto in quel tratto.

I tre byte di selezione occupano quindi `stato +0xCC` (oscillatore), `+0xCD` (filtro) e `+0xCE` (inviluppo) nello stesso oggetto RAM (`0x24000790`).

## Arpeggiatore e sequencer

### Arpeggiatore

- La tabella pattern a `0x080446b8` ha dieci voci, indici `0–9`, con etichette `UP`, `DOWN`, `U-D`, `D-U`, `CONV`, `DIV`, `C-D`, `D-C`, `RAND`, `STOC`. `FUN_0801d2a4` applica la scelta; `FUN_0801d2d8` incrementa/decrementa l’indice e lo limita a `0–9`.
- La tabella scale a `0x08044708` contiene sei voci: `OCT`, `MAJ`, `SUS`, `AUG`, `MIN`, `DIM`. `FUN_0801d09c` applica la scala e limita l’indice a `0–5`.
- `FUN_0801d100` applica la lunghezza dell’arpeggio. Scala il valore del controllo sul massimo `24` letto dalla tabella e memorizza un valore `1–24` nello stato di lavoro.
- Il tempo passa da `FUN_0801d188`; con la gamma predefinita la conversione copre `56–240 BPM`. La funzione richiama `FUN_0801d754`, che prepara i valori temporali condivisi. La gamma estesa dipende da un parametro globale e viene interpolata da una tabella.
- Questi selettori condividono la struttura RAM che inizia a `0x2400f540`: lunghezza a `+0x02`, scala a `+0x09`, pattern a `+0x0B`. Il dispatch dei controlli è in `FUN_0801b794`: casi `0x24`, `0x25` e `0x26` corrispondono rispettivamente a pattern, scala e lunghezza; il caso `0x28` aggiorna il tempo. Il caso `0x27` gestisce uno stato runtime a tre valori tramite routine di attivazione e rilascio; è compatibile con le modalità Run off/on/latch descritte nel manuale, ma l'associazione esatta dei valori non è ancora provata.
- Il motore di playback è `FUN_0801c878`: legge l’insieme delle note tenute, il pattern, la scala e la lunghezza, calcola l’indice della nota successiva e invia l’evento di nota. `FUN_0801cd08` rimuove una nota dall’elenco quando viene rilasciata.
- La tabella intervalli a `0x080445c0` contiene le sei scale come semitoni: `OCT` = `0,12,24,36,48,60`; `MAJ` = `0,4,7,12,16,19`; `SUS` = `0,5,7,12,17,19`; `AUG` = `0,4,8,12,16,20`; `MIN` = `0,3,7,12,15,19`; `DIM` = `0,3,6,12,15,18`. La tabella a `0x080445b8` indica `1` grado per OCT e `3` per ciascuna delle altre scale. I rami del motore corrispondono ai dieci pattern elencati sopra; `RANDOM` e `STOCHASTIC` usano il generatore pseudo-casuale.

Il manuale conferma i dieci pattern, le sei scale, la lunghezza `1–24` e la gamma di tempo predefinita `56–240 BPM`, con gamma estesa `10–600 BPM` configurabile.

### Prototipo offline UP2 e RIP

**Revisione 2. Scartare il primo file con hash che inizia per `0d6dcb05`.** Due salti puntavano alla seconda metà di un’istruzione. Adesso arrivano a `0x08056e3a`. Il selettore TYPE conserva i byte originali `A8 BF` della condizione che limita la scelta. Una parola dati a `0x08056e3e` mantiene a zero la somma a 16 bit del corpo del VSB, come nell’originale. Questa proprietà non dimostra che lo strumento accetti il file. La versione dichiarata resta 1.3 e l’updater Windows potrebbe saltare il trasferimento se la stessa versione è già installata.

- Ho preparato una patch offline del dump 1.3. `UP2` usa l’indice `2*n mod lunghezza`: con una lunghezza pari percorre solo le posizioni pari, mentre con una lunghezza dispari percorre tutte le posizioni. Questa trasformazione agisce sull’indice interno dei passi; la corrispondenza esatta con i tasti MIDI tenuti non è stata verificata sul dispositivo. `RIP` ripete ciascuna posizione per due eventi prima di avanzare.
- I due record menu vengono aggiunti a una tabella descriptor spostata nella zona `0x08056f00`; le etichette sono `UP2 ` e `RIP `. Sono aggiornati i limiti dei due costruttori UI, del selettore e del dispatch di playback. Il selettore azzera inoltre il byte di fase usato da RIP.
- Il percorso di cambio pattern salva l’indice come valore a 16 bit nella configurazione runtime; il ripristino passa dallo stesso selettore. La patch amplia entrambi i punti che limitavano la scelta a `0–9`, così gli indici `10–11` passano anche dal richiamo dei preset.
- Il codice aggiunto è nella zona inizializzata a `0xFF` che inizia a `0x08056ce0`. È un code cave plausibile nell’immagine analizzata, ma l’uso di quest’area non è stato verificato sul dispositivo.
- Il file raw patchato ha SHA-256 `d08f3995dc24afe62920e2d344809f532a1eb1a374218f29fb1d196f2614304d`; l’originale è rimasto invariato. Ho ricostruito un candidato `.VSB` sostituendo il payload raw e mantenendo invariati header e blocco finale di 0x400 byte. Il candidato non è stato provato con l’updater Korg né sul dispositivo; il code cave e i controlli del bootloader restano non verificati.

### Sequencer

- La tabella a `0x080447a0` contiene i cinque pattern `FORWARD`, `REVERSE`, `BOUNCE`, `STOCHASTIC`, `RANDOM`, con indici `0–4`. `FUN_0801fa60` applica il pattern nello stato RAM a `0x2400f718`.
- Il dispatch `FUN_0801b794` associa i controlli `0x21–0x23` a pattern, trasposizione e gate complessivo. I valori vengono conservati nella configurazione RAM che inizia a `0x20004290`, agli offset `+0x118`, `+0x11A`, `+0x11C`, e ripristinati da `FUN_0801a8f0`.
- `FUN_0801faa4` accetta 18 posizioni di trasposizione; il manuale le descrive come `−8…+9` semitoni. `FUN_0801fb08` accetta valori fino a `100`, coerenti con il gate complessivo `1–100%` documentato da Korg.
- Ogni passo occupa 4 byte nel buffer a `0x2400f6e0`: il primo byte contiene un flag di validità nel nibble basso, poi ci sono nota, velocity e gate. I setter `FUN_0801fc08`, `FUN_0801fc2c` e `FUN_0801fc40` aggiornano rispettivamente flag/nota, velocity e gate. `0x65` nel gate rappresenta `TIE`. `FUN_0801fba0` copia gli otto record (32 byte) nel buffer di playback; `FUN_0801a8f0` li ripristina dalla configurazione a `0x200043b0`.
- Il motore di playback è `FUN_0801f292`: scorre i record attivi, applica trasposizione e gate, usa la velocity del passo e avanza secondo il pattern selezionato. Gli indici `0–4` seguono l’ordine della tabella: forward, reverse, bounce, stochastic e random. La routine consultata insieme all’arpeggiatore è `FUN_0801f080`, legata alla temporizzazione.
- Il tempo è condiviso con l’arpeggiatore. Nel manuale la registrazione di un singolo passo comprende nota, gate `1–100%` o tie, e velocity `1–127`; il layout RAM dei singoli campi resta da mappare.

I nomi e gli intervalli trovati nel firmware corrispondono alle opzioni del [manuale Korg per il sequencer](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/3-3_Edit_Seq.htm) e dell’[arpeggiatore](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/3-4_Edit_Arp.htm).

## Cosa chiarisce il SDK ufficiale

Il [README ufficiale del logue SDK per NTS-1 mkII](https://github.com/korginc/logue-sdk/blob/main/platform/nts-1_mkii/README.md#unit-api-overview) documenta callback distinte per rendering audio (`unit_render`), clock a 4 PPQN (`unit_tempo_4ppqn_tick_func`) e note (`unit_note_on` / `unit_note_off`). Specifica inoltre che, per un oscillatore, gli eventi del sequencer interno possono arrivare come eventi note. Questo rende plausibile che il playback individuato interagisca con un livello di callback del runtime.

La documentazione non associa però quei nomi alle routine `FUN_0801c878` e `FUN_0801f292`; Ghidra continua a non mostrare riferimenti statici diretti e alcune chiamate di emissione nota puntano fuori dall’immagine estratta. Non considero quindi dimostrato che queste due routine siano proprio le callback SDK.

Il SDK serve a caricare moduli personalizzati (per esempio oscillatori ed effetti), non a sostituire direttamente il sequencer, l’arpeggiatore o il filtro integrati. Può essere una via per realizzare un oscillatore alternativo; modificare le funzioni standard richiederebbe invece una patch del firmware e una procedura di aggiornamento verificata.

## Lettura di SD esterne tramite USB

- Il [manuale Korg](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/2-1_connections-3.htm) documenta la porta USB-C per collegare l’NTS-1 mkII a un computer e scambiare MIDI/dati con KORG Kontrol Editor. Le specifiche dichiarano alimentazione USB bus-powered e consumo massimo di 500 mA; non documentano un ruolo host per periferiche di archiviazione.
- Il [logue SDK di Korg](https://github.com/korginc/logue-sdk/blob/main/platform/nts-1_mkii/README.md) identifica la CPU come STM32H725. Il [datasheet ST](https://www.st.com/resource/en/datasheet/stm32h725ie.pdf) conferma che il chip supporta USB OTG device/host; ST fornisce middleware USB Host con classe Mass Storage e FatFs. Quindi la capacità del processore, da sola, non è il limite.
- Nella scansione delle stringhe dell’immagine firmware compaiono `usb_midi` e `serial_midi`; non ho trovato riferimenti riconoscibili a USB Host, MSC, SCSI, FAT/FatFs o SD. È un indizio, non una prova dell’assenza di codice, dato che il firmware è privo dei simboli di sviluppo.
- Un lettore SD USB richiederebbe che la porta funzioni da host, alimenti la periferica tramite VBUS e includa il supporto software per USB Mass Storage, filesystem e selezione dei file. Il firmware e la documentazione pubblica non chiariscono se il circuito USB-C dell’NTS-1 possa assumere quel ruolo e fornire VBUS. Il logue SDK non espone alle unità personalizzate API USB host o filesystem.

Conclusione provvisoria: il processore è capace, ma la lettura diretta di una SD USB non risulta una funzione pronta da abilitare con il solo SDK o con una piccola modifica firmware. Per valutarne la fattibilità servono schema/foto dettagliate della sezione USB e VBUS e bisogna sapere che cosa si vorrebbe leggere (unità Korg, sequenze o campioni audio). Un host esterno potrebbe leggere la SD e inviare poi i dati all’NTS-1 tramite USB-MIDI/protocollo Korg, senza trasformare la porta dell’NTS-1 in una porta host.

## Contenitore e updater 1.3

- Il file `.VSB` inizia con un’intestazione di `0x100` byte. Dopo l’intestazione, il corpo è lungo `0x80000` byte. Il file `flash.bin` estratto coincide esattamente con i primi `0x7FC00` byte del corpo; segue un blocco di `0x400` byte che inizia con `KORG` e poi è quasi tutto `0xFF`. Questo blocco finale non è incluso nell’immagine analizzata finora.
- Nell’updater Windows, `FUN_004072c0` verifica il testo `KORG SYSTEM FILE`, legge i campi dell’intestazione e controlla che il file contenga la lunghezza dichiarata. Durante il trasferimento il programma divide i dati in pacchetti, li adatta al formato SysEx a 7 bit e calcola un checksum additivo per ciascun pacchetto (`FUN_00407120`).
- Non ho trovato nel percorso PC analizzato una verifica di firma digitale o un checksum crittografico dell’intera immagine. L’unità risponde comunque con codici d’errore che includono checksum, formato, versione e scrittura flash; il bootloader può imporre controlli che l’eseguibile PC non rivela.

## Limite attuale

I motori di playback e il formato dei passi sono localizzati. Il SDK chiarisce le interfacce generali di clock e note, ma non rivela il collegamento preciso tra runtime e routine interne. Anche le chiamate di emissione nota passano in parte da indirizzi esterni all’immagine. Il contenitore e il protocollo PC sono ora abbastanza compresi da preparare un pacchetto modificato in modo coerente; non è ancora provato che il bootloader accetti modifiche al firmware. Prima di considerare installabile una patch occorre chiarire il blocco finale da `0x400` byte e verificare la risposta dell’unità, mantenendo disponibile il file originale per il ripristino.
