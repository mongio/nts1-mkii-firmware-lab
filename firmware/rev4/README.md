# NTS-1 mkII · archivio di sviluppo 4, 4b e 4c

La Rev. 4 ha i sorgenti C originali della modifica, il linker script, il builder Python e i test ARM in [src](src). Dipende da [rev3/src](../rev3/src). VERIFICA.txt è il registro storico del laboratorio Rev. 4, inclusi test della vecchia pagina web.

Per [4b](../rev4b/src/patch.mjs) e [4c](../rev4c/src/patch.mjs) sono disponibili i moduli JavaScript estratti dai rispettivi file NTS1-Rev4b-Genera-VSB.html e NTS1-Rev4c-Genera-VSB.html, con esportazioni ES aggiunte. Contengono le differenze XOR e i controlli SHA-256. Mancano i sorgenti C specifici di queste due revisioni. Le patch funzionano solo sulle immagini esatte di riferimento con scala USER predefinita. Cambiando arp.c occorrerà riportare le modifiche successive nel codice.

## Recupero offline senza compilazione

Usare Node 22 o successivo dalla radice del progetto. Nel pacchetto ZIP dei sorgenti procurarsi separatamente il [VSB 4c](https://github.com/mongio/nts1-mkii-firmware-lab/tree/main/firmware/rev4c) e copiarlo in firmware/rev4c/.

```sh
node firmware/rev4/recover.mjs firmware/rev4c/NTS-1_mkII_v1_3_Rev4c_KEYS.vsb recuperati
```

La cartella di destinazione deve essere nuova. Lo script accetta anche la 4 o la 4b di riferimento. Verifica gli hash in entrambe le direzioni e salva v4.vsb, v4b.vsb e v4c.vsb. Nessun accesso MIDI o USB.

## Test sulle immagini recuperate

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r firmware/rev4/requirements-arm.txt
python firmware/rev4/src/test_recovered.py recuperati
```

Unicorn esegue il codice ARM con periferiche simulate. Il test copre i 128 valori di ciascuno dei CC 85, 117, 118 e 119, la selezione dal pannello e, sulla 4c, il messaggio KEYS e il giro di Do–Mi–Sol su una, due, tre e quattro ottave. Lampeggio, display fisico e installazione richiedono prove sullo strumento.

## Compilazione facoltativa della sola Rev. 4

Con lo stesso ambiente e il VSB Korg 1.03 originale, eseguire i seguenti comandi sostituendo originale.vsb con il percorso locale.

```sh
python firmware/rev4/src/build4.py originale.vsb --out nuova4.vsb
python firmware/rev4/src/test4.py originale.vsb nuova4.vsb
```

L’[editor USB](../../web/NTS1-Editor-USB.html) rimane separato da questi strumenti.
