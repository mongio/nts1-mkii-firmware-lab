# MTXT-1 v5.0 RC1 · Mario Texture

Firmware sperimentale per NTS-1 digital kit **mkII**, base Korg 1.03. ID 050. Prove in emulazione, nessun collaudo di questa versione su uno strumento fisico. Un aggiornamento fallito può rendere inutilizzabile il synth. Il ripristino non è garantito.

[Scarica il VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.0-rc1.vsb) · [Editor bilingue HTML](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Sorgenti](src)

SHA-256 del VSB di 524544 byte

```
5480f4663edf7060e56251fe35f63f1edc55e39e392ea02eb15424a3575dcb1f
```

Salva la pagina HTML e aprila in Chrome. Nell’installer scegli il VSB, verifica il modello e segui le indicazioni per la modalità update. La 4c va ancora indicata manualmente come ID 043. In modalità update il dispositivo comunica 1.03. Il riconoscimento 050 richiede la nuova versione già avviata in modalità normale.

## Sul pannello

- All’avvio è prevista la sequenza MTXT → -  1 → r5.0. Il primo tasto interrompe la presentazione.
- Clic ARP per attivare o disattivare. Lo spegnimento attende circa 250 ms per distinguere il doppio clic.
- Tieni ARP per circa un secondo. HOLD → ADD → ON cambia al superamento della soglia. Guarda display e LED prima di rilasciare. In ADD il periodo del lampeggio si dimezza. Per modificare un parametro senza cambiare modalità, comincia il gesto prima della soglia.
- ARP premuto e primo scatto TYPE antiorario da qualsiasi pattern per **ARP1**. Poi lascia ARP. TYPE cambia pattern, A lunghezza oppure ottave KEYS, B tempo. OSC…REV scelgono le scale. OSC ripetuto porta a KEYS dopo FCHR.
- Doppio clic ARP per **ARP2**. TYPE sceglie ALL, EVEN (passi pari), ODD (dispari), RAND o LAST (ultimo del giro). A imposta swing 50–75%, B imposta ×1 (OFF), ×2, ×3, ×4 attacchi totali per passo. Valori iniziali 50%, OFF e ALL.
- Un clic ARP chiude la pagina lasciando attivo l’arpeggio. Per passare da una pagina all’altra, esci prima. In ARP2 i sei tasti di sintesi sono inattivi.

## Editor e sequencer interno

1. In modalità normale usa KNOB in ingresso e SOUND in uscita, seleziona il canale del synth e abilita MIDI RX Short Message. Premi **Identifica firmware**. Un timeout lascia la revisione sconosciuta. Se passi all’installer conferma l’identità solo con lo stesso synth.
2. Ferma SEQ, esci dalla registrazione e apri Sequencer. **Leggi dal synth** sostituisce la pagina visibile. Salva nel browser la sequenza precedente prima di modificarla.
3. Per scrivere, apri ARP2 sul synth e premi **Scrivi 8 passi**. Con 16 o 32 passi viene inviata solo la pagina visibile. Ogni campo viene riletto. La scrittura è progressiva e può essere parziale se interrotta. Rileggi prima di riprovare.
4. Esci da ARP2, disattiva ARP e prova SEQ con il browser fermo. Verifica note, pause, velocity e gate. I dati sono nei buffer RAM del synth. Non è implementato il salvataggio non volatile. Conserva una copia nel browser. Il trasferimento non include tie, tempo, divisione o ratchet per passo.
5. Le impostazioni ARP2 dell’editor sono separate dallo swing e dalle ribattute del sequencer del browser. Usa **Invia ad ARP2** con ARP2 aperta.

## Riproduzione e limiti

Dalla radice del progetto con Python 3.12 e il VSB originale Korg 1.03, in un ambiente virtuale.

```sh
python -m pip install -r firmware/rev4/requirements-arm.txt
python firmware/rev5/src/build5.py originale.vsb --out nuova.vsb
python firmware/rev5/src/test5.py originale.vsb firmware/rev5/MTXT-1-v5.0-rc1.vsb
python -m pip install playwright
python -m playwright install chromium
python firmware/rev5/src/test_editor.py originale.vsb
```

I test eseguono il codice ARM con periferiche simulate. Il test browser intercetta le risposte prima del trasporto USB. Da verificare sul synth l’avvio, il verso di TYPE, i LED, il trasporto MIDI su KNOB/SOUND, il clock esterno, RAND, la riproduzione SEQ e la tenuta con unità DSP pesanti. La lista fisica passa da 32 a 24 note per riservare otto byte di stato. Restano 24 note memorizzabili e 96 posizioni KEYS. Clock e identificativi USB invariati.

### Protocollo sperimentale ID 050

Richiesta CC105 con indice 77 per la versione o 78 per la pagina. Risposta CC111 indice, CC112 valore. Indici 0–31 per otto gruppi di quattro campi (tipo 1 nota o 2 pausa, altezza, velocity, gate). Indici 32–34 per swing meno 50, fattore meno uno e modalità. Solo in ARP2, CC104 pari a 64 più l’indice seleziona un campo per il successivo CC106. Evita altri controller che inviino questi CC durante l’editing.
