# NTS-1 digital kit mkII · Rev. 4c · KEYS

Base Korg 1.03 · 16 dicembre 2026 · Sperimentale

| Revisione | Riscontro |
| --- | --- |
| 4b | Installata su un mkII. In HOLD, il giro sembra proseguire quando si aggiunge una nota. Il display non mostrava HOLD e ADD. |
| 4c | Verificata in emulazione. Restano da provare sullo strumento il display, il lampeggio, la tastiera e la continuità del giro. |

## Scarica il firmware

**[NTS-1_mkII_v1_3_Rev4c_KEYS.vsb](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev4c/NTS-1_mkII_v1_3_Rev4c_KEYS.vsb)** · 524.544 byte · ID 043

Apri il file direttamente in **Installer USB → Apri VSB**. Controlla che la destinazione sia **Rev. 4c · KEYS**. Non servono i file della 4 o della 4b. Per una prova senza scrittura fermati a **Verifica USB**.

**Installazione e ripristino** · La pagina di verifica è in sola lettura. L’installer USB può scrivere il firmware. L’installazione fisica della 4c e il ritorno al firmware originale sono ancora da verificare. Una scrittura interrotta può rendere inutilizzabile il synth. Conserva una copia dei tuoi dati e dell’updater originale.

## Sorgenti

Il [C ricostruito della 4c](src/arp.c) consente di riprodurre questo VSB a partire dal solo firmware Korg 1.03 originale. Vedi [compilazione e test](../rev4/README.md).

## Come provare KEYS

Tieni premuto **ARP** e premi più volte **OSC**, proseguendo oltre **FCHR** fino a **KEYS**. FREE mantiene il comportamento precedente. In KEYS il controllo **ARP + A** determina quante ottave percorrere sull’intero accordo. Ogni passo suona una nota.

Con pattern UP e le note Do, Mi, Sol in un registro centrale, il risultato atteso è il seguente.

| A | Giro in KEYS |
| --- | --- |
| 1 | Do, Mi, Sol, poi di nuovo Do |
| 2 | Do, Mi, Sol, poi le stesse tre note un’ottava sopra |
| 3 | L’accordo percorre tre ottave in totale |
| 4 | L’accordo percorre quattro ottave in totale |

- **HOLD** mantiene il gruppo dopo il rilascio. Prova a cambiare note a metà giro e ascolta se il ritmo prosegue senza ripartire dal primo passo.
- **ADD** consente di aggiungere una nota e rimuoverla premendo di nuovo lo stesso tasto. Con A a 1 verifica che le note attive entrino o escano dal giro.
- **Display e LED** · Dopo una pressione lunga del solo ARP, al rilascio deve comparire il nome dello stato. In HOLD il LED conserva il ritmo abituale. In ADD il lampeggio ha frequenza doppia. Cambiando scala con ARP e OSC lo stato deve restare invariato.

## Verificare il collegamento USB

Scarica [NTS1-Verifica-4c.html](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/a7174098bca00691978af8dec6466b70649fe494/firmware/rev4c/NTS1-Verifica-4c.html) e aprilo in Chrome. Il controllo del file è facoltativo e indipendente da quello USB.

1. Assicurati che non sia in corso alcun aggiornamento. Chiudi le altre applicazioni MIDI. Con USB collegata e strumento spento, tieni premuto OSC e accendi il mkII in modalità update.
2. Premi **Abilita MIDI** e consenti SysEx. Scegli **KNOB** come ingresso dal synth e **SOUND** come uscita verso il synth. Evita le porte denominate MIDI.
3. Premi **Verifica USB**. Il registro mostra il riconoscimento del modello, la versione e, per la 1.03, i parametri di trasferimento.

Sul mkII fisico è confermata la lettura della versione in modalità update su KNOB/SOUND. La terza richiesta ha restituito in emulazione un massimo di 16.384 byte e flag 0x02. Il riscontro fisico di questi due valori è ancora da raccogliere. **1.03 è comune alle revisioni** e non identifica quella installata.

### Prova del trasferimento in emulazione

In una prova separata, il codice di ricezione della 4b eseguito in emulazione ha ricostruito in RAM i 524.288 byte della 4c in 512 blocchi da 1.024 byte. Il confronto è riuscito byte per byte. I test negativi hanno rilevato un indice errato e un checksum alterato. La prova si è fermata prima della scrittura flash. Trasporto USB fisico, conferma finale, riavvio e ripristino restano da verificare.

## Impronte SHA-256

```text
8a2ec6058cd55d897af98133690434804cc2d68b4f8145c55ba9fe5078077699  NTS-1_mkII_v1_3_Rev4c_KEYS.vsb
6868e16574c953ce3c697ab3b8cf02c27265d91fe9057a6c677c4f2574fd20f4  NTS1-Verifica-4c.html
```
