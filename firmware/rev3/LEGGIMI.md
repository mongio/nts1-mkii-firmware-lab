# NTS-1 digital kit mkII · UP2 e RIP · Revision 3

**Firmware sperimentale per NTS-1 digital kit mkII.** Prima installazione riuscita segnalata su Mac il 16 dicembre 2026. Il ripristino dell’originale resta da verificare. Una scrittura fallita può rendere inutilizzabile lo strumento. Conserva separatamente l’updater originale e i tuoi dati.

## Editor web

Apri `NTS1-Lab.html` in Chrome dopo aver estratto lo ZIP. Per provare l’editor puoi tenere il firmware originale. Se il browser limita i permessi MIDI sui file locali, esegui `python3 -m http.server 8000 --bind 127.0.0.1` nella cartella estratta e apri [la pagina locale](http://127.0.0.1:8000/NTS1-Lab.html).

1. Con lo strumento acceso normalmente, premi **Connetti MIDI** e scegli ingresso, uscita e canale. Sul synth verifica che MIDI RX Short Message sia attivo.
2. Trascina le manopole in verticale. Con un’uscita selezionata invii i singoli CC. I valori iniziali sono esempi. La pagina segue i CC in ingresso senza ritrasmetterli.
3. Le otto memorie conservano soltanto i 23 valori visibili, a 7 bit, nel browser corrente. **Richiama** aggiorna il pannello. **Invia al synth** chiede conferma prima di trasmettere tutti i valori. Le memorie possono andare perse se cancelli i dati del browser o sposti il file.
4. I controlli dell’arpeggiatore usano i valori grezzi dei CC 117–119. La selezione MIDI dei due nuovi pattern resta da provare. Per la prima verifica musicale usa il pannello dello strumento.

Mappatura tratta dalla tabella MIDI del [manuale Korg mkII](https://www.korg.com/us/support/download/product/0/933/), pagina 32. Le prove automatiche usano porte simulate. La modalità Firmware chiude la connessione dell’editor.

## Preparare la Rev 3 in locale

Il kit contiene due patch binarie BPS e gli strumenti di ricostruzione. Scarica il [System Updater Korg 1.3 per Mac](https://www.korg.com/us/support/download/software/0/933/5196/) e monta il DMG. I dati restano sul computer.

- **App Mac**. In Firmware scegli la cartella che contiene la sola app originale. Se non riesci a selezionare il volume, copia l’app originale in una cartella vuota e seleziona quella cartella. Scarica lo ZIP generato, estrailo e leggi `LEGGIMI.txt`. Il pacchetto richiede la firma locale. Controlla il contenuto dello script prima di usarlo.
- **Solo VSB**. Dal Finder scegli Mostra contenuto pacchetto, poi Contents/Resources/vsb. Seleziona il VSB originale in Firmware. Il generatore rifiuta input diversi dall’originale atteso e riconosce le Rev 2 e 3 note.
- **Installazione**. La pagina prepara i file. Il trasferimento avviene con l’app su Mac. L’app modificata perde la firma originale del pacchetto. La firma locale non garantisce la compatibilità con il dispositivo. Non ci sono procedure di recupero convalidate.

## Cosa cambia per chi suona

Il selettore dell’arpeggiatore conserva le dieci voci Korg fino a STOC e aggiunge UP2 e RIP. La tabella mostra le posizioni a partire da 1, con LENGTH impostato a 5.

| Modo | Prime dieci posizioni |
|---|---|
| UP | 1 2 3 4 5 · 1 2 3 4 5 |
| UP2 | 1 3 5 2 4 · 1 3 5 2 4 |
| RIP | 1 1 2 2 3 3 4 4 5 5 |

UP2 avanza di due posizioni con ritorno all’inizio. Con una lunghezza pari percorre solo le posizioni dispari, per esempio 1 3 5 1 3 5 su sei passi. Con una lunghezza dispari le attraversa tutte. L’altezza effettiva dipende dall’accordo e dal comportamento di UP.

RIP ripete ciascuna posizione per due impulsi. Nella Rev 3 il contatore avanza dopo la seconda emissione. La fase viene azzerata alla selezione di RIP e sul percorso di nuovo attacco esaminato.

## Impronta del firmware

Il file `NTS-1_mkII_v1_3_UP2_RIP_Rev3.vsb` è lungo 524.544 byte. La versione 1.03 appare anche nell’originale e nella Rev 2. Verifica lo SHA-256 della Rev 3.

```text
31f34b3256f78819a916c5ba447c336c2ae52bfaaec185f08e94768b03ad5102
```

## Ricostruzione e prove facoltative

I comandi seguenti partono dalla cartella estratta. Sostituisci i percorsi tra virgolette con quelli della tua copia originale. Il generatore Python richiede Python 3.9 o successivo e rifiuta di sovrascrivere file esistenti.

```sh
python3 src/build_r3.py "/percorso/originale.vsb" --output ricostruzione.vsb
python3 src/test_r3.py "/percorso/originale.vsb" ricostruzione.vsb
python3 src/pack_mac.py "/percorso/originale.app"
```

Il generatore Python produce lo ZIP compresso. La pagina web genera uno ZIP senza compressione con gli stessi file e permessi. L’impronta delle due confezioni è diversa. Lo SHA-256 del VSB è identico.

Per la visita statica e il confronto dei settori servono Linux e `libLLVM-19.so` con supporto ARM. Per i test JavaScript serve Node 22 o successivo. La pagina non richiede Node.

```sh
python3 src/audit_llvm.py "/percorso/originale.vsb"
python3 src/compare_sectors.py "/percorso/originale.vsb"
node src/test_web.mjs "/percorso/originale.app"
```

La patch BPS `vsb` è destinata al contenitore intero. La patch `raw` è destinata esclusivamente al payload di 523.264 byte estratto dal file. Per rigenerarle usa `python3 src/make_patch.py "/percorso/originale.vsb" nuova-cartella`. Il comando `python3 src/embed.py` aggiorna i dati incorporati nella pagina. Ulteriori dettagli in [Verifica.md](Verifica.md).
