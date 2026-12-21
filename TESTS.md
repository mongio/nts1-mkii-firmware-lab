# MTXT-1 6.3 · Rapporto di verifica

Il responsabile del progetto ha confermato il collaudo della 6.3 (ID 063, EG + TYPE ←) su NTS-1 mkII fisico. Il firmware pubblicato su main è identico a quello provato.

**Verifiche automatiche**

Le 16 suite sono passate con codice ARM eseguito in Unicorn, periferiche simulate, memoria virtuale e Chromium con porte Web MIDI simulate.

| Area | Esito |
|---|---|
| HOLD | EG + TYPE indietro, uno scatto o più per pressione, inviluppo conservato, note locali e MIDI, ripetizioni, rilascio, panic, passaggio ad ARP e SEQ |
| Tremolo | Verificati i comandi nativi di velocità e profondità dopo 50, 820 e 2.300 ms con EG premuto |
| EG Legato | Doppio clic EG, LEG1 e LEG0, intervallo scaduto, secondo clic prolungato, pagine protette e sequencer in riproduzione. Soglia CC68 fra 63 e 64, note sovrapposte, controllo delle scritture in RAM sul blocco Global, ritorno al valore iniziale dopo reinizializzazione |
| Arpeggiatore | LATC e ATCH, ADD, 25 scelte da pannello, 4.608 quantizzazioni FREE e 7.200 passi su 12 pattern |
| Sequencer | Lettura e scrittura degli otto passi, protezione in riproduzione, trasporto, 48 casi ritmici |
| Preset e unità | 32 preset, 48 slot logue, backup, richiamo, ripristino, rifiuto di dati corrotti |
| Global | Scambio SysEx simulato, byte riservati, risposta 0x23, rilettura completa, cambio canale, PC.r e PC.t al riavvio simulato, rifiuto di una modifica concorrente |
| Editor | Collegamento editor–ARM, pannello, controlli dal vivo, tastiera, interfaccia mobile, italiano e inglese, VSB integrato |

## Spazio e manutenzione

La patch Thumb compilata con Zig 0.13.0 e -Oz occupa 14.330 byte contro 13.533 nella 6.2. I blocchi del ciclo di rilascio, del servizio di memoria e del menu Global sono stati spostati verso la fine del settore, lasciando 2.950 byte contigui fra la patch e il primo blocco, contro 419. La dimensione del VSB resta 524.544 byte. La struttura di stato da 32 byte comprende anche le nuove opzioni. Nessuna modifica al clock e nessun dato di benchmark della CPU audio.

La mappa in firmware/base e il modulo relocate.py sono necessari per la ricompilazione. Il vecchio compilatore Rev. 4 è stato rimosso e i suoi test ora usano il firmware corrente. L’editor conserva le impronte delle versioni storiche per il riconoscimento di VSB esterni e il controllo del downgrade.

## Riproduzione

Dalla radice del progetto, con Python 3 e i file del ramo 6.3, esegui il controllo di integrità.

    python3 firmware/tools/verify.py

Per ricompilare serve il VSB Korg 1.03 originale. Per le suite di test servono Unicorn, Playwright e Chromium. Sostituisci i due percorsi con quelli locali.

    python3 -m pip install ziglang==0.13.0 pyelftools unicorn playwright
    python3 firmware/tools/verify.py /percorso/originale.vsb /percorso/chromium

La [guida della 6.3](firmware/mtxt/MTXT-1-v6.3.md) descrive le prove ripetibili sullo strumento. Nei test automatici il trasporto SysEx è simulato. Il collaudo su hardware non copre tutte le combinazioni di unità logue di terze parti.
