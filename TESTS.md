# MTXT-1 6.6 · Rapporto di verifica

Le suite qui descritte girano in emulazione. Il controllo del carico è provato con tempi simulati. Le misure di istruzioni riportate qui sono in emulazione.

**Verifiche automatiche**

Le 23 suite sono passate con codice ARM eseguito in Unicorn, periferiche simulate, memoria virtuale e Chromium con porte Web MIDI simulate.

| Area | Esito |
|---|---|
| MIDI | Decoder USB byte per byte, 1024 valori sui CC ritirati, canale e checksum errati, eco, clock intercalato, inoltro Korg e pacchettizzazione USB nativa della risposta ID |
| Manopole | Salvataggio Global, Catch bidirezionale, Soft, fine corsa, modifiche remote, Glide e swing |
| HOLD | EG + TYPE indietro, uno scatto o più per pressione, inviluppo conservato, note locali e MIDI, ripetizioni, rilascio, panic, passaggio ad ARP e SEQ |
| Glide | Due punti di intervento nel DSP verificati separatamente, pitch bend, AUTO, durata in blocchi, curve, CC, pannello, editor, preset precedenti simulati e HOLD indipendente |
| Tremolo | Verificati i comandi nativi di velocità e profondità dopo 50, 820 e 2.300 ms con EG premuto |
| EG Legato | Doppio clic EG, LEG1 e LEG0, intervallo scaduto, secondo clic prolungato, pagine protette e sequencer in riproduzione. Soglia CC68 fra 63 e 64, note sovrapposte, controllo delle scritture in RAM sul blocco Global, ritorno al valore iniziale dopo reinizializzazione |
| Arpeggiatore | LATC e ATCH, ADD, 25 scelte da pannello, 4.608 quantizzazioni FREE e 7.200 passi su 12 pattern |
| Sequencer | Lettura e scrittura degli otto passi, protezione in riproduzione, trasporto, 48 casi ritmici |
| Preset e unità | 32 preset, 48 slot logue, backup, richiamo, ripristino, rifiuto di dati corrotti |
| Global | Scambio SysEx simulato, byte riservati, risposta 0x23, rilettura completa, cambio canale, PC.r e PC.t al riavvio simulato, rifiuto di una modifica concorrente |
| Carico CPU | Punti di chiamata reali del ciclo audio, bypass e ripresa Korg, segnale diretto, oscillatore utente silenziato, oscillatori di fabbrica esclusi, transitorio isolato, contatore che ricomincia da zero. Tempi dei moduli simulati |
| MIDI 6.6 | CC120, CC121, RPN 0, isolamento NRPN, CC1, ricerca del canale, coda Program Change |
| Scritture interrotte | Prima scrittura, sovrascrittura e cancellazione interrotte, dati estranei rispettati |
| Editor | Collegamento editor–ARM, pannello, controlli dal vivo, tastiera, interfaccia mobile, italiano e inglese, VSB integrato |

## Spazio e manutenzione
La patch compilata con Zig 0.13.0 occupa 17.071 byte. Restano 209 byte contigui prima di 0x5fc00. Il VSB resta di 524.544 byte. In ITCM il builder verifica 36 byte di padding aggiuntivi per decoder USB e manopole. Il clock resta invariato.

### Istruzioni ARM per chiamata alla routine Glide

| Caso | 6.4 | 6.5 |
|---|---:|---:|
| OFF, nota ferma | 29 | 14 |
| ON, nota ferma | 38 | 14 |
| Rampa EXP | 69 | 53 |

Media di 100 chiamate in Unicorn, conteggio dinamico via UC_HOOK_CODE in test_cost.py. Eseguito il medesimo carico sulla 6.4. La routine esce prima quando pitch e gate sono invariati a rampa conclusa. I valori escludono gli altri stadi DSP, il costo delle periferiche e i tempi di attesa della memoria. Non sono cicli CPU né percentuali di carico complessivo.

Per il test fisico confrontare lo stesso preset e le stesse unità logue nelle due versioni. Registrare 60 secondi con Glide OFF, ON/EXP e ratchet, ripetere durante la lettura dei preset. Annotare click, interruzioni, note sospese e latenza. Dalla 6.6 l’editor mostra il carico misurato sullo strumento.

La mappa in firmware/base e il modulo relocate.py sono necessari per la ricompilazione. Il vecchio compilatore Rev. 4 è stato rimosso e i suoi test ora usano il firmware corrente. L’editor conserva le impronte delle versioni storiche per il riconoscimento di VSB esterni e il controllo del downgrade.

## Riproduzione

Dalla radice del progetto, con Python 3 e i file del ramo 6.6, esegui il controllo di integrità.

    python3 firmware/tools/verify.py

Per ricompilare serve il VSB Korg 1.03 originale. Per le suite di test servono Unicorn, Playwright e Chromium. Sostituisci i due percorsi con quelli locali.

    python3 -m pip install ziglang==0.13.0 pyelftools unicorn playwright
    python3 firmware/tools/verify.py /percorso/originale.vsb /percorso/chromium

La [guida](firmware/mtxt/MTXT-1-v6.6.md) descrive le prove sul synth. Browser e flash usano periferiche simulate. Il test USB si ferma prima del trasferimento fisico.
