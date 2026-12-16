# MTXT-1 v5.2 RC1 · Mario Texture

[Firmware ID 052](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.2-rc1.vsb) · [Editor HTML](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Codice e test](src52)

Sperimentale, solo NTS-1 mkII, base Korg 1.03. Nessun test fisico della 5.2. Una scrittura fallita può lasciare il dispositivo inutilizzabile. Conserva una copia dei tuoi dati. SHA-256 del VSB

`11f26e3b9f0558a8510ef4e265f943ff287a3c1dcae75143e33ab30e0899a2af`

## Ritmo

Un doppio clic su ARP apre ARP2. Un doppio clic su SEQ apre SEQ2. Esci con un clic sullo stesso tasto. Il clic singolo sul trasporto SEQ attende circa 250 ms. Esci dalla registrazione prima di entrare nella pagina. I parametri sono indipendenti e volatili.

- TYPE sceglie ALL, EVEN, ODD, RAND, LAST o HUMN. A regola lo swing da 50 a 75%.
- B sceglie OFF o 2, 3, 4 attacchi. RAND applica il valore scelto con probabilità circa 50%.
- In HUMN B regola la probabilità da 0 a 100%. Quando interviene, i pesi di ×2, ×3 e ×4 sono 55%, 30% e 15%. Entrando o uscendo da HUMN sul pannello la quantità torna a zero.
- In SEQ2 EVEN e ODD si riferiscono agli slot numerati da 1. LAST identifica la fine della sequenza memorizzata. Le pause non vengono ribattute. Da verificare tie, cambi di direzione, clock esterno e carico DSP sullo strumento.

In modalità normale seleziona KNOB in ingresso e SOUND in uscita. Attiva ricezione MIDI e identifica il firmware. Usa ↓ ARP2 oppure ↓ SEQ2 per leggere e Live IN per seguire la pagina visibile ogni 900 ms a riproduzione browser ferma. Disattiva Live IN prima di modificare i valori sul computer. Apri la pagina corrispondente sul synth per inviare. Il trasferimento degli otto passi richiede ancora ARP2. Il sequencer da 32 passi del browser è indipendente.

Protocollo MIDI come nella [5.0](README.md), con indici 32–34 per ARP e 35–37 per SEQ. L’ordine è swing meno 50, quantità o percentuale, modalità 0–5. Scrivi la modalità prima della quantità. La pagina SEQ2 ha ID 3.

## Librarian

Apri la pagina HTML in Chrome, chiudi altri editor MIDI e collega un solo mkII in modalità normale. Premi Librarian, autorizza SysEx e prova prima Scan. Le porte devono essere KNOB e SOUND. Scegli un file .nts1mkiiunit attendibile, ripeti Scan sul banco selezionato e conferma Send solo per uno slot vuoto. Se la risposta è incerta, rileggi il banco prima di riprovare. Nessuna cancellazione o sostituzione di unità. Non scollegare durante la scrittura.

Il codice controlla la destinazione, invia dati SDK2 con CRC32 e conferma per blocco, poi confronta i metadati dello slot. La rilettura dei metadati non verifica l’eseguibilità del plugin. Riferimenti tecnici consultati per il protocollo e il formato sono [loguectl 0.1.1](https://www.npmjs.com/package/loguectl) e [logue SDK](https://github.com/korginc/logue-sdk/tree/main/platform/nts-1_mkii). Nessuna dipendenza runtime da npm.

## Verifiche

Dalla radice con le dipendenze Python e Playwright indicate nella [guida 5.0](README.md).

```sh
python firmware/rev5/src52/build5.py originale.vsb --out nuova.vsb
python firmware/rev5/src52/test5.py originale.vsb firmware/rev5/MTXT-1-v5.2-rc1.vsb
python firmware/rev5/src52/test_editor.py originale.vsb
python firmware/rev5/src52/test_library.py
```

Test ARM con periferiche simulate, browser collegato all’emulatore attraverso un ponte MIDI di prova, Librarian con dispositivo e file sintetici. Nessuna scrittura fisica. La versione lascia invariati i limiti degli slot logue e non aggiunge memorie preset permanenti.
