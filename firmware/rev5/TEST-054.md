# MTXT-1 · riscontri sullo strumento e attività aperte

## Preset · ID 054

Identificazione riuscita, scansione interrotta con 121. In probe.h IPSR, BASEPRI o PRIMASK diversi da zero impediscono la lettura richiesta. Il codice non distingue i tre casi né indica lo stadio raggiunto. Esito inconcludente. Mantenere la protezione. Separare la richiesta MIDI dalla lettura in un contesto compatibile con il driver, a piccoli blocchi. Indicare fase e motivo di arresto nell’editor.

## Librarian · requisiti

Leggere dal synth la lista dei logue installati. Quattro pagine per 48 slot complessivi.

| Pagina | Slot | ID banco nell’editor |
|---|---:|---:|
| OSC | 16 | 4 |
| MOD | 16 | 1 |
| DELAY | 8 | 2 |
| REVERB | 8 | 3 |

L’ordine degli ID è MOD, DELAY, REVERB, OSC.
 Mostrare per ogni slot numero e nome dell’unità oppure stato libero. Distinguere le letture fallite dagli slot vuoti. Consentire la sostituzione con conferma esplicita, rilettura e aggiornamento della lista. I preset seguono lo slot, quindi la sostituzione può cambiarne il suono.

## SEQ · nota persistente dopo Stop

Rara sulla 5.3, finora non osservata sulla 5.4 DIAG. Causa aperta. Provare Stop in più punti del passo, con gate lungo, tie, swing e ratchet. Verificare separatamente il rilascio del suono interno, i Note Off MIDI e l’assenza di nuovi attacchi dopo Stop.
