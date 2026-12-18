# NTS-1 mkII firmware lab

## MTXT-1 6.1 RC2 · ID 061 · Experimental

[Editor 6.1](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src61) · [Guida e compilazione locale](firmware/rev5/MTXT-1-v6.1.md)

La 6.1 RC2 è incorporata nell’editor ed è disponibile anche come [VSB separato](firmware/rev5/MTXT-1-v6.1-rc2.vsb). L’editor mostra la versione rilevata in accensione normale su KNOB e SOUND. Con la RC2 puoi scrivere gli otto passi a sequencer fermo e inviare swing e ratchet di ARP e SEQ dalla schermata normale. Con la 6.0 rimangono i comandi precedenti. Verifiche in emulazione completate, prova sullo strumento ancora da fare.

## MTXT-1 v6.0 RC1 · ID 060 · Global dal pannello e logo scorrevole

[VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v6.0-rc1.vsb) · [Editor 6.0](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/9fa88aa318b455ae014ed9d4cb0d0eaa2b7c484d/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src60) · [Guida](firmware/rev5/MTXT-1-v6.0.md)

PC.r e PC.t tra APO e CAL. TYPE seleziona, B modifica, REVERB annulla, ARP salva sulle due voci PC. La build 060 è stata installata, avviata e provata nelle sue funzioni su un NTS-1 mkII fisico. La validazione hardware non è ancora completa.

## MTXT-1 v5.9 RC1 · ID 059 · Global e Program Change

[VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.9-rc1.vsb) · [Editor 5.9](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/2c94d97aa1699a1bea89aca1b9d0834df61d50f3/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src59) · [Guida](firmware/rev5/MTXT-1-v5.9.md)

15 parametri Korg e due opzioni Program Change. RC testata in emulazione. Leggere e confrontare i valori sul pannello prima di salvare. Le modifiche si applicano al riavvio.

## MTXT-1 v5.8 RC1 · ID 058 · preset MIDI e backup

[VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.8-rc1.vsb) · [Editor 5.8](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/92a207c0d541efd5f48b500b9ba8d12d516d2c9f/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src58) · [Guida](firmware/rev5/MTXT-1-v5.8.md)

32 preset via MIDI, esportazione delle unità logue e backup separato o completo. Test in emulazione. Verificare le esportazioni sul synth prima del ripristino. Il ripristino può sovrascrivere gli slot e non annulla le scritture già completate.

## MTXT-1 v5.7 RC1 · ID 057 · menu preset

[VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.7-rc1.vsb) · [Editor 5.7](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/2d850b2103e803d1cce7d4b45d6f72c1ef15d86a/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src57)

Doppio OSC per LP, doppio FILTER per SP. TYPE seleziona lo slot. Il numero resta visibile fino alla conferma o all’annullamento. Un clic su MOD annulla e mostra End. Lo stesso pulsante che ha aperto il menu conferma. Attendere done. Se appare buSY il menu resta aperto sullo stesso numero. Nessun nuovo tentativo automatico. In caso di LoCK, Err o bAd annullare con MOD e interrompere le scritture.

Stesso formato e routine di memorizzazione della 5.6. Nessun backup automatico. Versione sperimentale provata in emulazione, da verificare sul pannello fisico. Salvare i dati prima dell’aggiornamento. SHA-256 `99f10b64792065388b77295b8711826c0a571fd6171fd51291e938cccbb95ea7`.

## MTXT-1 v5.6 RC1 · ID 056 · 32 preset interni

[VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.6-rc1.vsb) · [Editor 5.6](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src56)

**Sperimentale, prova fisica ancora necessaria.** SAVE scrive nella memoria esterna. Fare un backup, usare alimentazione stabile e verificare prima con la 055 che l’area candidata sia vuota su una macchina senza preset MTXT. Gli altri usi della memoria e la compatibilità con aggiornamenti futuri non sono esclusi. La scansione 055 su una macchina con preset rileverà dati. Non cancellarli.

SHA-256 `dbc6131c20bff2e5c34b912498011ee03f8739ad79d86f01cc99510deac5f4d7`

### Comandi

Fermare ARP e SEQ, uscire dalle relative pagine e rilasciare le note. Non inviare MIDI o usare Librarian durante l’operazione.

| Azione | Apri | Scegli con TYPE | Conferma |
|---|---|---|---|
| Salva | Doppio FILTER | SP01 … SP32 | FILTER |
| Richiama | Doppio OSC | LP01 … LP32 | OSC |

Ogni menu parte da P01. Doppio clic entro circa 250 ms. Un altro pulsante annulla. Controllare il numero prima della conferma, che sostituisce il preset selezionato senza altra domanda. Attendere **done** prima di altre operazioni. **EmPt** indica uno slot vuoto, **buSY** strumento occupato, **LoCK** destinazione non riconosciuta o non verificabile, **bAd** programma non valido, **Err** errore di memoria. In caso di LoCK, bAd o Err interrompere le scritture e annotare lo slot.

Per il primo test salvare un suono riconoscibile in P01, cambiarlo, richiamarlo e verificare le impostazioni. Per distinguere il preset dall’autosalvataggio modificare di nuovo il suono e attendere che la macchina si stabilizzi prima di spegnere. Riaccendere e richiamare P01.

### Formato e limiti

Programma Korg da 512 byte, scala MTXT, otto passi interni e quattro byte ARP2/SEQ2 per swing e ratchet. Le unità logue restano nei loro slot, la sostituzione può cambiare il suono. Le note trattenute e la fase del trasporto non sono memorizzate. Il normale autosalvataggio rimane attivo. L’editor identifica la versione e mostra una guida. LOAD e SAVE si eseguono sul pannello.

Due settori da 4096 byte per slot tra 0x30000 e 0x6FFFF. La prima scrittura crea una copia. Le successive alternano le copie, con CRC32 e conferma finale dopo rilettura. Il richiamo sceglie la generazione valida più recente. Una scrittura incompleta può bloccare altri salvataggi su quello slot per proteggere dati sconosciuti.

Test offline con Zig 0.13.0 tramite ziglang, pyelftools, Unicorn, Playwright e Chromium. Eseguire da firmware/rev5/src56 con il VSB Korg 1.03 originale.

```sh
python test5.py original.vsb ../MTXT-1-v5.6-rc1.vsb
python test_presets.py original.vsb ../MTXT-1-v5.6-rc1.vsb
python test_recall.py original.vsb
python test_editor.py original.vsb /path/to/chromium
python test_library.py /path/to/chromium
```

I test eseguono il codice ARM con periferiche simulate. La prova in memoria virtuale non misura tempi o affidabilità della flash fisica.

## MTXT-1 055 DIAG · verifica differita della memoria preset

[VSB 055](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.5-DIAG.vsb) · [Editor 5.5](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src55)

La 054 ha restituito 121 sullo strumento. La 055 passa la richiesta MIDI al ciclo di gestione dei salvataggi Korg e l’editor interroga il risultato. Serve la coppia aggiornata. La scansione è in sola lettura. Restano attivi i salvataggi automatici. Nessun preset utente viene scritto. Build sperimentale verificata solo in emulazione. Fare un backup prima di aggiornare.

1. Installare il VSB con l’editor in modalità update. SHA-256 `6e044ecaaa7c319894975addb1189c0dedd4642d75492f81fab409db2498db29`.
2. Riaccendere normalmente, scegliere KNOB in ingresso e SOUND in uscita, verificare ID 055. Fermare ARP, SEQ e altre attività MIDI.
3. Premere **Verifica memoria preset** e riportare la riga completa. FF 64/64 significa che i settori contengono solo FF. Occorre comunque escludere altri usi prima di scrivere.

PROG 1 e PROG 2 controllano le firme prima e dopo la scansione. Codici 116 attesa scaduta, 117 richiesta in corso, 118 nessuna richiesta, 119 interrupt, 120 BASEPRI, 121 PRIMASK, 122 driver, 123 memoria occupata o non pronta, 124 lettura fallita, 125 firme mancanti, 126 indice invalido.

Il test offline test_recall.py controlla l’inoltro della richiesta di autosalvataggio e richiama due programmi sintetici in ordine A/B/A tramite la routine Korg. Verifica gli otto passi attivi e il cursore. DSP, periferiche e salvataggio fisico simulati. La funzione LOAD sul pannello resta da implementare.

## Archivio · 054 DIAG · usare la 055 per nuove verifiche

[Diagnostica VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.4-DIAG.vsb) · [Editor aggiornato](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Codice e test](firmware/rev5/src54diag)

Build temporanea per NTS-1 mkII, verificata solo in emulazione. L’installazione sostituisce il firmware e comporta i rischi di un aggiornamento sperimentale. Fare un backup prima di procedere. La scansione aggiunta legge soltanto. Il normale autosalvataggio Korg rimane attivo. Nessuna funzione di salvataggio preset in questa versione.

1. Verificare il VSB con SHA-256 `132e45e4400841069def02e961287479f5618db54558e4531cdd26c94123eb82`. Installare con l’editor in modalità update e alimentazione stabile.
2. Riaccendere normalmente, selezionare KNOB in ingresso e SOUND in uscita. Identificare ID 054. Fermare ARP e SEQ, evitare altre operazioni MIDI e Librarian.
3. Premere **Verifica memoria preset** vicino a Identifica firmware. Copiare l’intera riga finale. FF 64/64 indica solo byte FF nell’area candidata, senza dimostrare che sia riservabile. In caso di dati presenti non cancellare nulla.

CC105 campo 104 controlla le firme PROG e PRED prima e dopo la lettura. Campi 38–76 e 79–103 per 64 settori da 4096 byte da 0x30000 a 0x6FFFF. Risposte 9 per FF e 10 per dati presenti. Nessun contenuto grezzo trasmesso. Codici di arresto 121 contesto inadatto, 122 driver diverso, 123 memoria occupata o non pronta, 124 lettura fallita, 125 firme mancanti, 126 indice invalido. In caso di errore l'esito è inconcludente.

## MTXT-1 v5.3 RC1 · ID 053

[VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.3-rc1.vsb) · [Editor](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src53) · [Analisi preset](firmware/rev5/PRESETS.md)

- SEQ breve alterna Play e Stop dopo la finestra del doppio clic (circa 250 ms). Corretto il controllo dello stato di trasporto.
- Tieni SEQ e ruota TYPE di uno scatto a sinistra per fissare SEQ1. Rilascia SEQ. TYPE cambia direzione di lettura, A regola il gate e B il tempo.
- Doppio SEQ apre SEQ2. In entrambe le pagine un clic SEQ esce senza fermare. Un ulteriore clic dalla schermata principale controlla la riproduzione.
- Editor con riconoscimento 053 e Live IN per 052 e 053. Preset ancora in studio.

Versione sperimentale verificata in emulazione ARM e Chromium con USB simulata. Da provare sullo strumento. Fai un backup prima di aggiornare. SHA-256 VSB `efbae2fb698c4e6bc2f782630741b2a957b7e89325aeb134ea5639868029a611`.

## MTXT-1 v5.2 RC1 · ID 052

[Guide and tests](firmware/rev5/MTXT-1-v5.2.md) · [Firmware](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.2-rc1.vsb) · [Editor with Librarian](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html)

Experimental, simulated devices only. Independent ARP2 and SEQ2 rhythm settings, HUMN probability, Live IN and empty-slot SDK2 uploads. Back up your work before testing.

## MTXT-1 v5.1 RC1 · ID 051

[Scarica il VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.1-rc1.vsb) · [Editor aggiornato](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Sorgenti](firmware/rev5/src51)

Rimossa la scritta scorrevole NTS-1. Nell’installer, prima del riavvio con OSC, usa **Abilita MIDI e rileva** sul synth acceso normalmente con MIDI RX abilitato. ID 050 e 051 supportati. Il bootloader comunica solo 1.03. Dopo il riavvio conferma che il synth sia lo stesso. Se manca la risposta la revisione resta sconosciuta. Build sperimentale verificata solo in emulazione. Il ripristino non è garantito.

SHA-256 `8b7cfc72d2d944a29c18a8c2387b0bf9d5e86bcf564f6b294e285a75bcf88aa4`. Per compilazione e test della 5.1 segui la guida 5.0 sostituendo `rev5/src/` con `rev5/src51/` e usando il VSB 5.1 come riferimento.

## MTXT-1 v5.0 RC1 · Mario Texture

[Guide and source](firmware/rev5/README.md) · [Firmware VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev5/MTXT-1-v5.0-rc1.vsb) · [MTXT-1 Editor HTML](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html)

Experimental mkII build, tested in emulation only. Includes hands-free ARP pages, swing, ratcheting and an eight-step RAM editor. Keep a local backup. Power-cycle persistence is unverified. A failed firmware update may leave the synth unusable.

## USB installer and MIDI editor · experimental

[Download NTS1-Editor-USB.html](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/NTS1-Editor-USB.html) · [Guida italiana e identificativi](firmware/tools/NTS1-Revisioni.md) · [Build tool](firmware/tools/stamp_revision.py)

**This page can write to the synth.** USB installation and recovery have only been tested in emulation. A failed write can leave the instrument unusable. For a read-only check, stop after **Verifica USB**.

Save the HTML file locally and open it in Chrome. Supply a compatible external VSB for the mkII on Korg 1.03. The editor identifies the file automatically. The device reports only 1.03, so the installed lab revision is entered manually. The separate build tool assigns IDs to future releases.

## [Rev 4c · KEYS, HOLD and ADD](firmware/rev4c/README.md)

**Experimental · Korg 1.03 · mkII only.** Rev 4b was tested on a physical synth. Rev 4c has been tested in emulation only. KEYS plays the whole held or latched chord over one to four octaves. FREE is unchanged.

- [Guida italiana e prove](firmware/rev4c/README.md) · [Download Rev 4c VSB](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/firmware/rev4c/NTS-1_mkII_v1_3_Rev4c_KEYS.vsb) · [Read-only USB and VSB checks](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/a7174098bca00691978af8dec6466b70649fe494/firmware/rev4c/NTS1-Verifica-4c.html)
- Open the downloaded VSB directly in the USB installer. No earlier lab firmware file is required. For a read-only check, use the verification page.
- In update mode select **KNOB** for input and **SOUND** for output. Version 1.03 alone cannot identify the installed revision.

[C sources and build instructions for 4, 4b and 4c](firmware/rev4/README.md) · [Rev 4c C code](firmware/rev4c/src/arp.c)

## Rev 3 archive

**Rev 3 · UP2 and RIP** for the Korg NTS-1 digital kit **mkII**, plus a standalone Web MIDI editor. [Guida in italiano](firmware/rev3/LEGGIMI.md)

> **Experimental firmware.** One successful installation on a physical mkII using the Mac updater was reported on 16 December 2026. A return to Korg firmware is unverified. A failed transfer can leave the instrument unusable. Keep a separate original updater and back up your data.

## Rev 3 downloads and setup

**[Download the Rev 3 kit](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/downloads/NTS1-Rev3-Lab.zip)** · [SHA-256 checksums](SHA256SUMS.txt) · [Browse source](firmware/rev3)

1. Extract the ZIP and open **NTS1-Lab.html** locally in a Web MIDI browser. The interface is in Italian. The MIDI editor works independently of the firmware tools. The GitHub file viewer only shows source code.
2. To build firmware, get the [official Korg 1.3 Mac updater](https://www.korg.com/us/support/download/software/0/933/5196/) and mount its disk image. In **Firmware**, choose the directory containing the original app, or select the original VSB inside it. The page checks the files locally and generates the modified bundle or VSB. No upload is needed.
3. The web page does **not** flash the device. Read the [Mac preparation notes](firmware/rev3/mac/LEGGIMI.txt) before attempting any device update. The generated app requires local signing and has no Apple notarization for the modification.

The two binary BPS patches below reuse the original code from your local copy. No full Rev 3 system image or Korg application is included in this kit.

| File | Required input |
|---|---|
| [NTS1-Rev3-vsb.bps](firmware/rev3/NTS1-Rev3-vsb.bps) | Original 524,544-byte Korg 1.3 VSB, including header and trailer |
| [NTS1-Rev3-raw.bps](firmware/rev3/NTS1-Rev3-raw.bps) | Original 523,264-byte raw firmware payload, for research only |

**Identify the generated Rev 3 VSB by its SHA-256.** The version number 1.03 is shared with the original and Rev 2.

```text
31f34b3256f78819a916c5ba447c336c2ae52bfaaec185f08e94768b03ad5102
```

## Musical changes

Two new TYPE entries follow STOC. Here are the first ten internal positions for a length of five, numbered from one. The sounding pitches depend on the notes and interval settings.

| TYPE | Positions |
|---|---|
| UP | 1 2 3 4 5 · 1 2 3 4 5 |
| UP2 | 1 3 5 2 4 · 1 3 5 2 4 |
| RIP | 1 1 2 2 3 3 4 4 5 5 |

UP2 advances by two and wraps at the selected length. At even lengths it only visits the odd positions in the table's numbering. RIP advances after the second trigger. See the [original arpeggiator controls](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/3-4_Edit_Arp.htm).

## Editor preview

The standalone page offers 23 MIDI CC controls, channel and port selection, incoming CC updates and eight local memories. Memories hold the visible 7-bit controls. They do not capture the entire state of the synth. Recalling a memory stays local until you explicitly send it. Arpeggiator controls expose raw CC values pending hardware mapping of the extra patterns. Switching to Firmware disconnects the editor. No SysEx permission is requested.

## Evidence and limits

| Check | Result |
|---|---|
| Hardware update | One report of success with 1.03 on both sides and Force Update Mode enabled on Mac |
| Musical behavior | Expected sequences tested offline. Listening tests on hardware pending |
| Binary comparison to Korg 1.3 | Sectors 0 and 3 unchanged, 31 bytes differ in sector 1 and 18,108 in sector 2 |
| Recovery | Full-buffer simulation skips sectors 0 and 3 in both directions. No physical erase trace or verified restore |
| Browser tools | JavaScript tests with mock MIDI ports and a local reference app. Browser-to-device operation still needs testing |

The builder relocates 15 regions of application code to keep the first 128 KiB identical to Korg 1.3. This changes more application code than Rev 2. Equality between the two files cannot guarantee recovery. Windows installation, long sessions and data retention are untested.

## Reproduction

Run from the root of a checkout with Python 3.9 or later and your original VSB. The builder refuses a different source or an existing output. All tests are offline.

```sh
cd firmware/rev3
python3 src/build_r3.py original.vsb --output rebuilt.vsb
python3 src/test_r3.py original.vsb rebuilt.vsb
python3 src/make_patch.py original.vsb rebuilt-patches
cmp NTS1-Rev3-vsb.bps rebuilt-patches/NTS1-Rev3-vsb.bps
cmp NTS1-Rev3-raw.bps rebuilt-patches/NTS1-Rev3-raw.bps
```

The [technical report](firmware/rev3/Verifica.md) explains the Thumb-2 checks and sector simulation. The [Italian guide](firmware/rev3/LEGGIMI.md) includes Mac packaging and editor tests.

| Raw image | SHA-256 |
|---|---|
| Korg 1.3 | `b63df176d3dc739e0e24aa66dcbe77a2edceec1d0cc4d02b3e2035dd6e9e3bbd` |
| Rev 3 | `0003cd2a886954541638cfb21c295e36deaa8ba1726367dcee062c1eebbdbde0` |

## Earlier work

The [analysis notes](docs/analysis-it.md), [Rev 2 patch notes](docs/patch-notes.md), [Ghidra script](ghidra/PatchArpFirmware.java), IPS file and root scripts document the earlier experiments. The legacy filename ending in `_experimental.VSB` is **Rev 2**, SHA-256 prefix `197dbf51`. It changes 22 bytes in sector 0. Discard the withdrawn first build with prefix `0d6dcb05` because of its playback and selector errors.

Independent research project, unaffiliated with Korg.

## Editor references

- [Korg MIDI implementation chart for the mkII](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/6-2_environment-2.htm) for parameter assignments.
- [NTS-1 Web Controller](https://github.com/directions4/nts1-web-controller) for its approach to the keyboard and local patch library on the original NTS-1.
- [Korg KONTROL Editor for the mkII](https://www.korg.com/in/products/synthesizers/nts_1_mk2/editor.php) for state management and custom oscillators and effects.
