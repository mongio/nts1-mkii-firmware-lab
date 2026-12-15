# Verifica tecnica · Revision 3

L’immagine è stata generata dal VSB contenuto nell’updater Korg 1.3 per Mac fornito per il progetto. Ogni offset nella relazione esclude i 256 byte iniziali del contenitore. Per ottenere l’indirizzo flash si somma 0x08000000.

## Confronto binario con Korg 1.3

| Settore | Offset inclusi | Byte diversi Rev 2 | Byte diversi Rev 3 |
|---|---|---:|---:|
| 0 | 0x00000–0x1FFFF | 22 | **0** |
| 1 | 0x20000–0x3FFFF | 0 | 31 |
| 2 | 0x40000–0x5FFFF | 274 | 18.108 |
| 3 | 0x60000–0x7FFFF | 0 | **0** |

Il settore 0, compreso il codice di avvio e la sorgente dei 29.584 byte copiati in RAM, è identico su tutti i 131.072 byte. L’intestazione, il blocco finale di 1.024 byte e la versione 1.03 sono invariati. La somma modulo 65.536 dei valori a 16 bit little-endian nel corpo intero è zero su entrambe le immagini.

Il 16 dicembre 2026 è stata segnalata una prima installazione riuscita su un NTS-1 mkII con l’updater Mac. Prima del trasferimento entrambe le versioni mostravano 1.03. La conferma riguarda la procedura di aggiornamento. Il comportamento musicale, il riavvio a freddo e il ripristino richiedono riscontri separati.

Nel modello offline la routine di confronto, con il settore completo nel buffer, confronta 65.536 parole da 16 bit prima di saltare il settore 0. Lo stesso vale per il settore 3. Il confronto trova differenze nei settori 1 e 2 nelle due direzioni. Se si simula un buffer più corto di due byte, il percorso cambia. Nessuna osservazione diretta delle cancellazioni sullo strumento è disponibile. La simulazione non garantisce il recupero.

## Modifiche

La Rev 2 alterava direttamente le routine di selezione e riproduzione nel settore 0. La Rev 3 lascia sul posto tutto il codice originale di quel settore. Trasferisce una copia di 15 intervalli, per 18.040 byte, nella parte del settore 2 che nell’immagine Korg contiene solo 0xFF. Ne deriva una modifica più estesa nel codice applicativo e un rischio di regressioni anche al di fuori dell’arpeggiatore.

- Otto siti di chiamata o salto nel settore 1 e cinque puntatori nel settore 2 indirizzano il flusso verso le copie.
- La diramazione per i 12 modi inizia a 0x57000, la tabella delle etichette a 0x57100 e le routine ricollocate a 0x57200. L’ultimo byte utilizzato è 0x5B877. La parola per il bilanciamento della somma è a 0x571FC.
- Il byte a +12 dello stato dell’arpeggiatore è azzerato anche dal codice originale. La Rev 3 lo usa come fase per RIP. Le prove non escludono accessi indiretti da altri sottosistemi.
- Gli indici di UP2 seguono (2 × passo) modulo lunghezza. RIP mantiene lo stesso indice per due emissioni e lascia alla routine UP originale il calcolo dell’altezza e il ritorno a zero.
- Il generatore usa la mappa in `src/map.json`. La mappa contiene gli offset dei salti e dei puntatori ricavati dalla visita del codice. Il generatore decodifica le destinazioni dall’originale e le ricalcola nella copia.

## Risultati offline

- L’analisi Thumb-2 con LLVM 19 ha seguito 6.124 istruzioni nelle regioni originali e 6.162 nella versione ricollocata con l’estensione. Le verifiche coprono 536 istruzioni B.W/BL, 376 riferimenti al PC, 22 puntatori interni e 13 ingressi identificati. La visita parte dagli ingressi noti e non dimostra l’assenza di altri percorsi indiretti.
- Il modello nel test esegue un sottoinsieme delle istruzioni del VSB. Sostituisce le funzioni di copia e riempimento, il display e l’emissione della nota con funzioni locali. La temporizzazione esterna è esclusa.
- I test hanno verificato 12 etichette, input fuori intervallo, 780 variazioni di selezione e la corrispondenza tra le destinazioni della diramazione principale dei dieci casi Korg e le rispettive copie.
- Su UP, UP2 e RIP sono state controllate 21.600 emissioni simulate con sei tabelle di intervalli, lunghezze 1–24 e quattro volte la lunghezza per ciascuna combinazione. Sono stati controllati separatamente 144 riattacchi di RIP dopo la prima nota di una coppia.
- Le altre nove modalità Korg sono state verificate a livello di diramazioni. Il loro comportamento musicale completo non è stato simulato. Il modello non emula il dispositivo intero, la memoria flash fisica, l’interazione con i preset o il trasferimento USB.

## Impronte SHA-256

| Elemento | Impronta |
|---|---|
| VSB Korg 1.3 | `f49601e5addacbeab2ef9741dff6640d4914fefb5fd200115ddee761d276c1fd` |
| VSB Rev 2 di confronto, commit 6e111d1 | `197dbf5128cfdad43bb870072a927f5784ab45082bb77d2b96edaf14e88f39f2` |
| VSB Rev 3 | `31f34b3256f78819a916c5ba447c336c2ae52bfaaec185f08e94768b03ad5102` |
| Settore 0, Korg e Rev 3 | `01e69da3b73da6d528e9c5fcc11ec75d827d81f3924829bdbf35f53b0692454c` |
| Sorgente della copia in RAM, Korg e Rev 3 | `cf5d2974dc9c847dd31df29c6b2fc15b67526b704e2341f7d18b64edcd4b8ba1` |
