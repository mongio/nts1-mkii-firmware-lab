# MTXT-1 6.2 · NTS-1 mkII

**Versione ufficiale del progetto · ID 062**  
Firmware indipendente basato su Korg 1.03, provato su NTS-1 mkII fisico. Il file HTML contiene l’editor bilingue, l’installer USB e il firmware 6.2.

[Scarica l’editor con firmware incluso](https://github.com/mongio/nts1-mkii-firmware-lab/raw/refs/heads/main/web/MTXT-1-Editor.html) · [VSB separato](firmware/rev5/MTXT-1-v6.2.vsb) · [Guida e installazione](firmware/rev5/MTXT-1-v6.2.md) · [Backup](web/LIBRARIAN.md)

**English** · MTXT-1 6.2 has been tested on a physical NTS-1 mkII. Download the HTML file, open it in Chrome and select KNOB for input and SOUND for output. Back up your data before installing. The firmware is identical to 6.2 RC2. If you already installed RC2, just use the new editor.

## Uso

- **Editor MIDI → SEQ** modifica gli otto passi e controlla la riproduzione sul synth con Avvia e Ferma.
- **Librarian** raccoglie Logue Units e Preset.
- **Global** apre le sole impostazioni generali dello strumento.
- **Installer USB** include il firmware 6.2. Se hai installato la RC2, basta scaricare l’editor aggiornato. Chi ha già la RC1 deve scegliere Reinstalla per usare il comando diretto di avvio a freddo. Entrambe riportano ID 062.

Scarica [MTXT-1-Editor.html](web/MTXT-1-Editor.html) con **Download raw file** e aprilo in Chrome. Collega un solo NTS-1 mkII e scegli KNOB in ingresso e SOUND in uscita. Il firmware è già incluso nel file HTML. Prima di installarlo leggi la guida ed esegui un [backup](web/LIBRARIAN.md).

## Sviluppo

Il codice della versione attuale e i test sono in [src62](firmware/rev5/src62). Le cartelle rev3 e rev4 contengono le dipendenze condivise necessarie per compilare e provare la 6.2. Le istruzioni per generare il VSB partendo da Korg 1.03 sono nella [guida](firmware/rev5/MTXT-1-v6.2.md). Le impronte dei file sono in [SHA256SUMS.txt](SHA256SUMS.txt).

Independent research project, unaffiliated with Korg.

## Editor references

- [Korg MIDI implementation chart for the mkII](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/6-2_environment-2.htm) for parameter assignments.
- [NTS-1 Web Controller](https://github.com/directions4/nts1-web-controller) for its approach to the keyboard and local patch library on the original NTS-1.
- [Korg KONTROL Editor for the mkII](https://www.korg.com/in/products/synthesizers/nts_1_mk2/editor.php) for state management and custom oscillators and effects.
