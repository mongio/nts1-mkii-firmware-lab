# Preset interni · indagine su Korg 1.03

La 5.3 conserva il salvataggio Korg. Nessun comando di scrittura preset aggiunto. Offset dal payload ARM senza intestazione VSB.

* 0x1A698 inizializza un record PROG. Copia 0x12C byte a +0x1C, riempie con FF i 172 byte da +0x148, scrive PRED a +0x1F4. Il riempimento iniziale da solo non prova che i byte restino disponibili.
* 0x1A754 interroga il driver per base e passo (0x10A0C, 0x10A20). Esamina fino a 16 posizioni, verifica PROG e confronta il progressivo a +0x1FC. 0x1ACE8 e 0x1AF5C richiamano questa ricerca. Le posizioni partecipano al recupero dello stato recente. Assegnarle direttamente a P01…P16 rischia di perdere i preset al successivo salvataggio.
* 0x1ACF6 legge 512 byte e richiama 0x24468. 0x1AFAC confronta 504 byte. Il percorso di scrittura allinea a 4096 byte, chiama 0x1133C e poi 0x11310. Serve verificare la geometria per ogni driver e quali dati vengono riscritti insieme.
* RAM di lavoro a 0x20004290. Gli otto passi occupano 32 byte a +0x120. ARP2 e SEQ2 usano quattro byte separati a 0x2400F580. Per il richiamo occorre definire anche il comportamento se manca una unità logue.

## Verifica su v5.3 RC1

Eseguire dalla radice con Python, unicorn e pyelftools, senza -O.

```
python firmware/rev5/src53/test_storage.py firmware/rev5/MTXT-1-v5.3-rc1.vsb
```

La tabella driver a 0x3C174 restituisce 0x10000 e 0x1000 tramite 0x10A34 e 0x10A3C. Con questa tabella il test esegue in Unicorn il salvataggio ARM 0x1AE80 con argomento zero e la ricerca 0x1A754. Simula le periferiche e i controlli di disponibilità. Il record PROG sintetico passa il controllo 0x24468.

| Offset nella memoria dati esterna | Uso osservato |
|---|---|
| 0x010000–0x01FFFF | 16 settori del salvataggio automatico |
| 0x020000 | Inizio del percorso alternativo indicato da 0x1A8AC con argomento 1. Escludere tutto il blocco da 64 KiB |
| 0x030000–0x06FFFF | Ipotesi per P01–P32, da verificare in sola lettura |
| 0x1E0000–0x21FFFF | 16 × 16 KiB |
| 0x240000–0x26FFFF | 8 × 24 KiB |
| 0x280000–0x2AFFFF | 8 × 24 KiB |
| 0x2C0000–0x37FFFF | 16 × 48 KiB |

Le ultime quattro righe derivano dai cicli logue a 0x13C40–0x13E3E e dai percorsi di scrittura a 0x136BA–0x13A04. Gli indirizzi riguardano il driver analizzato. Il VSB non contiene il dump della memoria dati del singolo strumento.

Su 33 salvataggi seguiti da scansione, ogni scrittura da 512 byte comporta la cancellazione di 4096 byte. I salvataggi 17 e 33 tornano al primo settore. Anche la coda del settore viene cancellata. In 192 simulazioni con scrittura interrotta prima del progressivo la scansione ritrova il record precedente. Non copre interruzioni durante il progressivo o la cancellazione fisica.

## Proposta per 32 preset

Due settori indipendenti per preset, totale 256 KiB. Nel modello Python ciascuna copia usa 536 byte con intestazione, numero, generazione, 512 byte di programma, quattro byte ritmici, CRC32 e conferma finale. Simulati 96 salvataggi, 51 456 scritture parziali e 96 corruzioni singole. I dati del modello sono sintetici. Il modello non esegue scritture sullo strumento.

Il preset dovrà richiamare banco, slot e valori compatibili. Se cambia il componente nello slot deve suonare quello nuovo. Tenere separati i metadati di autosalvataggio. Verificare slot vuoto, limiti dei parametri e associazione degli indici al richiamo.

Doppio OSC per richiamare, doppio FILTER per salvare, TYPE per scegliere e lo stesso pulsante per confermare e uscire.

Prima di abilitare la scrittura occorrono lettura della zona candidata sul dispositivo, verifica degli altri utilizzatori inclusi reset e updater, prova del richiamo in RAM e verifica dei tempi di cancellazione. Una lettura tutta FF da sola non garantisce che l'area sia libera.
