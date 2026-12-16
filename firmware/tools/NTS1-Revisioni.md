# NTS-1 mkII · Editor USB e revisioni Firmware Lab

L’editor USB apre un singolo VSB esterno. Il generatore delle revisioni resta separato. Per ottenere la 4c da una 4 o 4b di riferimento usa il [generatore 4c su GitHub](https://github.com/mongio/nts1-mkii-firmware-lab/tree/main/firmware/rev4c). L’editor non produce o modifica VSB.

## Prima prova in sola lettura

1. Apri l’HTML in Chrome sul computer e seleziona il VSB di destinazione. Controlla l’ID che compare sotto il nome del file.
2. Con il synth spento e USB collegata, tieni premuto OSC e accendi il mkII. Chiudi gli altri programmi MIDI. Premi **Abilita MIDI**, consenti SysEx e verifica KNOB in ingresso e SOUND in uscita.
3. Premi **Verifica USB**. Il profilo atteso è Korg 1.03, massimo 16.384 byte e flag 0x02. Seleziona la revisione installata soltanto se la conosci. Per la prova in sola lettura lascia vuota la casella e fermati qui.

L’ID di destinazione proviene dal VSB. L’ID installato è dichiarato dall’utente e viene azzerato a ogni nuova verifica. Il bootloader comunica 1.03 anche con le revisioni di laboratorio. Non si può dedurre l’ID dal numero 1.03. La cronologia del computer non identifica in modo affidabile il dispositivo.

| ID | VSB di riferimento |
| --- | --- |
| 000 | Korg originale 1.03 |
| 030 | Rev. 3 |
| 040 | Rev. 4 |
| 042 | Rev. 4b |
| 043 | Rev. 4c |

Esempio con la 4b installata e la 4c scelta come destinazione. Seleziona 042 come revisione installata. La pagina mostra 042 → 043 e propone Installa. Nella direzione inversa mostra un avviso e propone Forza installazione. Per lo stesso ID propone Reinstalla. La destinazione 000 da una revisione diversa o sconosciuta richiede Forza ripristino Korg. Per le altre destinazioni, se la versione installata è sconosciuta, occorre Forza installazione. Nessuna opzione disabilita i controlli di compatibilità.

**L’installer può scrivere realmente.** La procedura è sperimentale. Scrittura, riavvio e recupero non sono stati collaudati sullo strumento fisico. Una scrittura fallita può renderlo inutilizzabile. Conserva dati e updater originale. Durante una scrittura mantieni la scheda aperta, il computer attivo e l’USB collegata. In assenza di conferma finale non spegnere, non scollegare e non ritentare automaticamente. Conserva il registro. La conferma finale del bootloader non equivale alla rilettura della flash.

Il pannello MIDI conserva la mappa CC della Rev. 4. Il confronto numerico riguarda le revisioni del firmware sulla stessa base 1.03. Altre basi Korg e varianti precedenti senza impronta riconosciuta restano escluse.

## Per chi prepara i prossimi VSB

Lo script Python separato stamp_revision.py è un passaggio di produzione per le nuove build, da eseguire dopo il collegamento del codice. Non serve a un musicista che ha già il VSB. Non rinumerare i file storici.

- Assegna a ogni nuova build un intero crescente, mai riutilizzato, tra 044 e 999999. Lo script controlla l’intervallo. Il responsabile della release deve assicurare che l’ID sia successivo a quelli pubblicati.
- Riserva gli ultimi 64 byte del settore 2 nel layout della build. Verifica che il codice non li utilizzi. Lo script rifiuta l’area se contiene byte diversi da FF, controlla SHA-256 dell’input, somma a 16 bit, intestazione e settori 0 e 3. Scrive un nuovo file senza sovrascrivere quello di partenza.
- Usa Python 3 con la sintassi seguente, sostituendo i segnaposto con i dati della nuova build.

```sh
python3 stamp_revision.py INPUT.vsb OUTPUT.vsb --revision ID --sha256 HASH_INPUT
```

Pubblica l’impronta SHA-256 dell’output insieme alle note di rilascio. L’impronta interna protegge dagli errori accidentali e non autentica l’autore. Per le nuove build l’editor richiede di confrontare l’impronta completa con quella distribuita da una fonte attendibile.

### Formato NTS1REV1

Il record inizia all’offset 0x600C0 del VSB, corrispondente a 0x5FFC0 nel contenuto trasmesso. I primi 8 byte sono NTS1REV1 in ASCII. Seguono ID uint32 little-endian, 18 byte a zero, 32 byte SHA-256 e 2 byte di compensazione little-endian. Il digest è calcolato sul VSB completo con gli ultimi 34 byte del record impostati a FF. La compensazione azzera la somma modulo 65536 delle parole a 16 bit del payload. Il record non modifica il bootloader. Per leggerlo dal synth servirà in futuro una risposta dedicata del firmware.

### Verifiche

La prova in Chromium usa porte virtuali e il codice ricevente ARM in emulazione, con periferiche e programmazione fisica simulate. Un file di prova sintetico con ID 050 è stato utilizzato soltanto per collaudare il formato e non costituisce una Rev. 5. Alterazioni dell’ID, del contenuto e di un settore protetto sono state respinte anche ripristinando la somma a 16 bit.
