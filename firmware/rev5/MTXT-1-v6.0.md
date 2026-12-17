# MTXT-1 6.0 RC1 · ID 060

Build sperimentale per NTS-1 mkII, base Korg 1.03. Stesso formato preset e Global della 5.9. Il logo MTXT-1 scorre verso sinistra prima della versione r6.0.

## Prova sul pannello

1. Annota le impostazioni e installa il VSB con l’editor 6.0. Verifica 060 in accensione normale.
2. Riaccendi tenendo premuto REVERB. Ruota TYPE. Dopo APO trovi PC.r, PC.t e infine CAL. Su CAL il tasto ARP avvia la calibrazione.
3. Su PC.r o PC.t usa B per scegliere 0 oppure 1. PC.r abilita la ricezione dei Program Change da 0 a 31 per P01–P32. PC.t abilita l’invio al richiamo dal pannello. In assenza di valori MTXT salvati, PC.r vale 1 e PC.t vale 0.
4. Per la prima prova cambia PC.t e annulla con REVERB. Rientra e verifica il valore precedente. Poi ripeti e salva con ARP restando su PC.t. Non scollegare durante il salvataggio. Dopo il riavvio controlla il valore con Leggi Global nell’editor.
5. Se compare LoCK, i byte riservati contengono valori sconosciuti. Annulla con REVERB.

Il salvataggio dal pannello usa la routine originale Korg. Il settore Global è privo di seconda copia. Per i limiti relativi a MIDI RX, canale e richiamo durante la riproduzione vedi la [guida 5.9](MTXT-1-v5.9.md).

## Verifiche

Test ARM con periferiche simulate, browser Chromium e verifica locale dei 512 blocchi VSB. Restano da verificare sullo strumento resa del display e persistenza delle impostazioni. In src60, test_menu.py riceve il VSB originale, test5.py riceve originale e VSB 6.0. Gli altri test seguono la guida 5.9.

SHA-256 del VSB 5ebd154c1f1ed5745ba49108fd94b8ca141aee61f97bff6d8c202314e7c1f754
