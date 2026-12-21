# MTXT-1 6.4 · Rapporto di verifica

Il responsabile del progetto ha confermato il collaudo con esito positivo della 6.4 (ID 064) su NTS-1 mkII fisico.

**Verifiche automatiche**

Le 17 suite sono passate con codice ARM eseguito in Unicorn, periferiche simulate, memoria virtuale e Chromium con porte Web MIDI simulate.

| Area | Esito |
|---|---|
| HOLD | EG + TYPE indietro, uno scatto o più per pressione, inviluppo conservato, note locali e MIDI, ripetizioni, rilascio, panic, passaggio ad ARP e SEQ |
| Glide | Due punti di intervento nel DSP verificati separatamente, pitch bend, AUTO, durata in blocchi, curve, CC, pannello, editor, preset precedenti simulati e HOLD indipendente |
| Tremolo | Verificati i comandi nativi di velocità e profondità dopo 50, 820 e 2.300 ms con EG premuto |
| EG Legato | Doppio clic EG, LEG1 e LEG0, intervallo scaduto, secondo clic prolungato, pagine protette e sequencer in riproduzione. Soglia CC68 fra 63 e 64, note sovrapposte, controllo delle scritture in RAM sul blocco Global, ritorno al valore iniziale dopo reinizializzazione |
| Arpeggiatore | LATC e ATCH, ADD, 25 scelte da pannello, 4.608 quantizzazioni FREE e 7.200 passi su 12 pattern |
| Sequencer | Lettura e scrittura degli otto passi, protezione in riproduzione, trasporto, 48 casi ritmici |
| Preset e unità | 32 preset, 48 slot logue, backup, richiamo, ripristino, rifiuto di dati corrotti |
| Global | Scambio SysEx simulato, byte riservati, risposta 0x23, rilettura completa, cambio canale, PC.r e PC.t al riavvio simulato, rifiuto di una modifica concorrente |
| Editor | Collegamento editor–ARM, pannello, controlli dal vivo, tastiera, interfaccia mobile, italiano e inglese, VSB integrato |

## Spazio e manutenzione

La patch Thumb occupa 15.591 byte. Restano 1.689 byte prima di 0x5fc00. Il Glide usa 16 byte di padding ITCM controllato durante la compilazione. Il calcolo del tempo assume 64 campioni a 48 kHz. Non sono disponibili misure del margine CPU. Il clock resta invariato.

La mappa in firmware/base e il modulo relocate.py sono necessari per la ricompilazione. Il vecchio compilatore Rev. 4 è stato rimosso e i suoi test ora usano il firmware corrente. L’editor conserva le impronte delle versioni storiche per il riconoscimento di VSB esterni e il controllo del downgrade.

## Riproduzione

Dalla radice del progetto, con Python 3 e i file del ramo 6.4, esegui il controllo di integrità.

    python3 firmware/tools/verify.py

Per ricompilare serve il VSB Korg 1.03 originale. Per le suite di test servono Unicorn, Playwright e Chromium. Sostituisci i due percorsi con quelli locali.

    python3 -m pip install ziglang==0.13.0 pyelftools unicorn playwright
    python3 firmware/tools/verify.py /percorso/originale.vsb /percorso/chromium

La [guida della 6.4](firmware/mtxt/MTXT-1-v6.4.md) descrive le prove ripetibili sullo strumento. Nei test automatici il trasporto SysEx è simulato. Il collaudo su hardware non copre tutte le combinazioni di unità logue di terze parti.
