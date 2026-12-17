# MTXT-1 5.9 RC1 · Global e Program Change

Sperimentale, base Korg 1.03. La verifica è avvenuta in emulazione ARM e Chromium con memoria e porte simulate. Mancano le prove sulla flash e sulle porte MIDI fisiche. Il formato dei preset resta quello della 5.8.

## Prima prova

1. Annota i valori Global attuali. Installa la 5.9 e verifica 059 dopo l'accensione normale. Ferma SEQ e ARP, rilascia le note ed esci dalle pagine di modifica.
2. In Global scegli il canale MIDI attivo e premi **Leggi Global**. L'editor usa KNOB e SOUND. Confronta i valori con quelli del pannello prima di scrivere. Se divergono fermati e annota quali.
3. Per la prima scrittura cambia solo PC.t. Controlla il riepilogo, conferma e attendi la rilettura. Non interrompere l'alimentazione. Riavvia normalmente e leggi di nuovo. Se cambi canale, seleziona quello nuovo dopo il riavvio.
4. Prova il richiamo di uno slot occupato con Program Change. Per verificare PC.t carica un preset dal pannello con LP e controlla su un monitor MIDI. Evita il MIDI thru verso lo stesso ingresso.

## Impostazioni

Sono presenti i 15 parametri del [manuale Korg](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/3-5_Edit_Global.htm) e due opzioni MTXT disponibili nell'editor. La calibrazione touch si esegue sullo strumento. Accendi tenendo REVERB, scegli la calibrazione con TYPE e premi ARP senza toccare la tastiera.

- PC.r riceve sul canale e sulle porte abilitate. Attivo in assenza di una configurazione MTXT. I valori MIDI 0–31 richiamano P01–P32. Alcuni controller li mostrano come 1–32. Nessun eco. I richiami durante riproduzione, note tenute, modifica o trasferimento possono essere ignorati.
- PC.t invia dopo un richiamo riuscito dal pannello. Disattivato di default.
- Disattivando MIDI RX si perde anche il controllo CC. Per riabilitarlo accendi con REVERB, scegli MIDI RX con TYPE, porta B a 1 e salva con ARP.
- Global legge la configurazione memorizzata. Il salvataggio non sostituisce la configurazione attiva fino al riavvio. I backup preset e logue non includono Global.

## Limiti e verifiche

La scrittura Global usa il settore originale GLOB, senza seconda copia. Mancanze di alimentazione possono causare perdita delle impostazioni. Il firmware controlla delimitatori, intervalli, contenuti inattesi e rilettura. PC.r e PC.t usano i byte 24–27, ipotizzati disponibili sulla base 1.03. Se contengono valori sconosciuti la modifica dei flag viene bloccata. In caso di LoCK non forzare la scrittura.

I test in src59 includono test_global.py con il VSB Korg 1.03 come argomento e test_backup.py con VSB originale e percorso Chromium. Per gli altri test vedi la [guida 5.8](MTXT-1-v5.8.md), usando i sorgenti e il VSB 5.9.

SHA-256 del VSB 7d5621decbbf281e259f931c43e86b9c2c83bc85bd57973a8fbb4373a846f5c7
