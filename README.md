# NTS-1 mkII firmware lab

## MTXT-1 6.1 RC2 · ID 061 · Experimental

[Editor 6.1](https://raw.githubusercontent.com/mongio/nts1-mkii-firmware-lab/main/web/MTXT-1-Editor.html) · [Sorgenti e test](firmware/rev5/src61) · [Guida e compilazione locale](firmware/rev5/MTXT-1-v6.1.md)

La 6.1 RC2 è incorporata nell’editor ed è disponibile anche come [VSB separato](firmware/rev5/MTXT-1-v6.1-rc2.vsb). L’editor mostra la versione rilevata in accensione normale su KNOB e SOUND. Con la RC2 puoi scrivere gli otto passi a sequencer fermo e inviare swing e ratchet di ARP e SEQ dalla schermata normale. Installazione USB della 6.1 RC2 confermata su NTS-1 mkII fisico.

## Uso

Scarica [MTXT-1-Editor.html](web/MTXT-1-Editor.html) con **Download raw file** e aprilo in Chrome. Collega un solo NTS-1 mkII e scegli KNOB in ingresso e SOUND in uscita. Il firmware è già incluso nel file HTML. Prima di installarlo leggi la guida ed esegui un [backup](web/LIBRARIAN.md).

## Sviluppo

Il codice della versione attuale e i test sono in [src61](firmware/rev5/src61). Le cartelle rev3 e rev4 contengono le dipendenze condivise necessarie per compilare e provare la 6.1. Le istruzioni per generare il VSB partendo da Korg 1.03 sono nella [guida](firmware/rev5/MTXT-1-v6.1.md). Le impronte dei file sono in [SHA256SUMS.txt](SHA256SUMS.txt).

## Archivio

[Versioni precedenti, strumenti e note di ricerca](https://github.com/mongio/nts1-mkii-firmware-lab/tree/archive/pre-cleanup-6.1)

Independent research project, unaffiliated with Korg.

## Editor references

- [Korg MIDI implementation chart for the mkII](https://www.korg.com/download/global/html_manual/nts_1mk2/us/Topics/6-2_environment-2.htm) for parameter assignments.
- [NTS-1 Web Controller](https://github.com/directions4/nts1-web-controller) for its approach to the keyboard and local patch library on the original NTS-1.
- [Korg KONTROL Editor for the mkII](https://www.korg.com/in/products/synthesizers/nts_1_mk2/editor.php) for state management and custom oscillators and effects.
