# Preset interni · indagine su Korg 1.03

La 5.3 conserva il salvataggio Korg. Nessun comando di scrittura preset aggiunto. Offset dal payload ARM senza intestazione VSB.

* 0x1A698 inizializza un record PROG. Copia 0x12C byte a +0x1C, riempie con FF i 172 byte da +0x148, scrive PRED a +0x1F4. Il riempimento iniziale da solo non prova che i byte restino disponibili.
* 0x1A754 interroga il driver per base e passo (0x10A0C, 0x10A20). Esamina fino a 16 posizioni, verifica PROG e confronta il progressivo a +0x1FC. 0x1ACE8 e 0x1AF5C richiamano questa ricerca. Le posizioni partecipano al recupero dello stato recente. Assegnarle direttamente a P01…P16 rischia di perdere i preset al successivo salvataggio.
* 0x1ACF6 legge 512 byte e richiama 0x24468. 0x1AFAC confronta 504 byte. Il percorso di scrittura allinea a 4096 byte, chiama 0x1133C e poi 0x11310. Serve verificare la geometria per ogni driver e quali dati vengono riscritti insieme.
* RAM di lavoro a 0x20004290. Gli otto passi occupano 32 byte a +0x120. ARP2 e SEQ2 usano quattro byte separati a 0x2400F580. Per il richiamo occorre definire anche il comportamento se manca una unità logue.

## Prossime verifiche

Simulare il driver con una memoria fittizia, tracciare letture, cancellazioni e scritture per almeno 33 salvataggi e riavvii. Verificare interruzioni a ogni fase e convivenza con le banche logue. Otto immagini da 512 byte richiedono 4 KiB, sedici 8 KiB, trentadue 16 KiB, prima di metadati aggiuntivi e copie di recupero. Numero disponibile ancora da dimostrare.

Interfaccia proposta con numerazione automatica da P01. Doppio OSC per richiamare, doppio FILTER per salvare, TYPE per scegliere e lo stesso pulsante per confermare e uscire. Collaudare prima in RAM.
