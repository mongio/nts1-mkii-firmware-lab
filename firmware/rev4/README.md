# NTS-1 mkII · sorgenti delle modifiche al firmware Korg 1.03

| Revisione | Codice C | Funzione |
|---|---|---|
| 4 | [arp.c originale](src/arp.c) | Scale, FREE, HOLD e ADD |
| 4b | [arp.c ricostruito](../rev4b/src/arp.c) | Continuità del giro e gestione di ARP al rilascio |
| 4c | [arp.c ricostruito](../rev4c/src/arp.c) | KEYS, etichette al rilascio e lampeggio ADD |

Le versioni 4b e 4c derivano dal C della 4 e dal confronto con il codice Thumb-2 delle due immagini di riferimento. I nomi e i commenti sono ricostruiti. Per ciascuna revisione, con la scala USER predefinita, la compilazione ha prodotto un VSB identico byte per byte al riferimento. Il codice C copre le nostre modifiche. La parte Korg proviene dal VSB originale.

## Compilazione diretta

Dalla radice del progetto, con Python 3.12 e il VSB Korg 1.03 originale, sostituire originale.vsb con il percorso locale. Il suo SHA-256 è `f49601e5addacbeab2ef9741dff6640d4914fefb5fd200115ddee761d276c1fd`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r firmware/rev4/requirements-arm.txt
python firmware/rev4/src/build4.py originale.vsb --revision 4c --out nuova4c.vsb
```

Per le altre versioni usare `--revision 4b` o `--revision 4` e scegliere un nome di uscita nuovo. Senza opzione viene compilata la 4 per compatibilità con gli script storici.

Il [builder](src/build4.py) richiama [la base Rev. 3](../rev3/src/build_r3.py), compila il file C selezionato con Zig 0.13.0 e usa [arp.ld](src/arp.ld) per il collegamento. I brevi blocchi assembly conservano i registri e i flag necessari al rientro nel firmware. Il processo non richiede altre revisioni del VSB, Node o patch XOR.

## Verifica riproducibile

```sh
python firmware/rev4/src/test_rebuild.py originale.vsb
```

Il test ricompila tutte e tre le revisioni in una cartella temporanea e confronta gli SHA-256 completi con i valori fissati in [test_rebuild.py](src/test_rebuild.py). Una modifica intenzionale del firmware cambia l’impronta.

Unicorn esegue il codice ARM con periferiche simulate. I test coprono i CC 85, 117, 118 e 119, la selezione dal pannello, HOLD con ingresso locale e MIDI, ADD e il cambio scala mentre ARP è premuto. Per la 4c verificano anche le richieste al display, il periodo di lampeggio, KEYS su una–quattro ottave e il limite di 96 passi. La 4c attende ancora la prova fisica. VERIFICA.txt è il registro storico della sola Rev. 4.

## Recupero alternativo senza compilazione

Con Node 22 o successivo e il [VSB 4c pubblicato](https://github.com/mongio/nts1-mkii-firmware-lab/tree/main/firmware/rev4c) si possono ottenere anche le due immagini precedenti. Nello ZIP dei sorgenti il VSB va scaricato separatamente per questa sola procedura.

```sh
node firmware/rev4/recover.mjs firmware/rev4c/NTS-1_mkII_v1_3_Rev4c_KEYS.vsb recuperati
python firmware/rev4/src/test_recovered.py recuperati
```

La cartella di destinazione deve essere nuova. Le patch [4b](../rev4b/src/patch.mjs) e [4c](../rev4c/src/patch.mjs) provengono dai generatori storici e richiedono le immagini esatte. L’[editor USB](../../web/NTS1-Editor-USB.html) è separato. Nessuno dei comandi qui indicati comunica con lo strumento.
