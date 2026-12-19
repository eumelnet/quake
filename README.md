# Quake 1.01 im Browser

Die registrierte DOS-Version von 1996 läuft mit [WebQuake](https://github.com/Triang3l/WebQuake/tree/917617ffdfe42fa9dca41bf1762f16a2e71f2d7b) in JavaScript und WebGL. Die vier Episoden, die Startkarte und das Finale stammen aus den beiden eigenen PAK-Dateien. Die separate CD-Musik ist nicht im Installationsarchiv enthalten.

## Lokal spielen

Bei bereits importierten Daten genügt `python3 start.py` im Projektverzeichnis. Öffne [http://127.0.0.1:8083/](http://127.0.0.1:8083/) in Firefox oder Chromium. Wähle die Halle der Portale für den klassischen Start oder eine Episode und einen Schwierigkeitsgrad für den Direkteinstieg. Klicke nach dem Laden ins Spiel, um die Maus zu erfassen.

### Neuinstallation unter Ubuntu/WSL

```bash
sudo apt install python3 lhasa
python3 import_quake.py ../Quake101
python3 build.py
python3 start.py
```

`import_quake.py` fügt `Q101_INT.1` und `Q101_INT.2` temporär zusammen und extrahiert nur `id1/pak0.pak` und `id1/pak1.pak`. Die DOS-Programme werden nicht ausgeführt. Der Unterordner `SW` enthält die separate Shareware und wird nicht benötigt. Wer die beiden PAKs schon besitzt, kann sie stattdessen direkt unter `id1/` ablegen (Kleinschreibung) oder im Browser gemeinsam auswählen. Die Dateiauswahl lädt nichts auf den Server hoch.

`build.py` lädt und prüft den festgelegten WebQuake-Quellstand. Beim ersten Start ohne `dist/index.html` passiert das automatisch. Nach Änderungen an `game.js` oder `launcher.html` den Build erneut starten. Danach funktioniert der lokale Server offline. `game.js` ersetzt die synchronen HTTP-Zugriffe durch einen Index im Speicher. Die Registrierungsprüfung der Engine bleibt aktiv.

## Steuerung und Spielstände

| Taste | Aktion |
| --- | --- |
| WASD | Bewegen |
| Maus / linke Maustaste | Umsehen / feuern |
| Leertaste | Springen |
| 1–8 | Waffe wählen |
| Esc | Maus freigeben / Menü |
| F2 / F3 | Speichern / Laden |
| F4 | [Konsole und Cheats](CHEAT.md) |

Spielstände werden im `localStorage` des Browserprofils gespeichert und sind an Protokoll, Host und Port gebunden. Das Löschen der Website-Daten entfernt auch die Spielstände.

## Docker und Kubernetes

```bash
docker build -t quake-web:local .
docker run --rm -p 127.0.0.1:8083:8080 \
  --mount "type=bind,src=$PWD/id1,dst=/usr/share/nginx/html/id1,readonly" quake-web:local
```

Der Python-Server und der Container können nicht gleichzeitig denselben Port belegen. Ohne Mount erscheint die Dateiauswahl. Nur Spieldaten in `id1/` ablegen, da Nginx das gesamte Verzeichnis ausliefert.

Der [Workflow](.github/workflows/docker.yml) baut bei Pull Requests und manuellen Starts und veröffentlicht bei Pushes auf `main` und `v*`-Tags unter `ghcr.io/<owner>/<repository>`. Die PAK-Dateien sind vom Build ausgeschlossen.

Das [Manifest](k8s/deployment.yaml) erwartet `ghcr.io/eumelnet/quake:latest`, Namespace `spiele`, StorageClass `local-path`, Nginx-Ingress, OAuth und den ClusterIssuer `letsencrypt`. Nach Veröffentlichung des Images und Einrichtung von DNS für `quake.b.eumel.de`:

```bash
kubectl apply -f k8s/deployment.yaml
kubectl -n spiele rollout status deployment/quake-web
```

Für automatisches Laden `pak0.pak` und `pak1.pak` direkt ins Stammverzeichnis des PVC `quake-data` kopieren. Das Deployment mountet ihn schreibgeschützt. Bei leerem PVC die Dateien im Browser auswählen.

## Lizenz

WebQuake und die Browseranpassung stehen unter der GPL v2. Die ausgelieferte Seite enthält die lesbaren Quellen unter `/WebQuake/` und `/game.js`, die Lizenz unter `/GNU.md`. Der Build passt die Startseite und die Behandlung abgebrochener Audiowiedergabe in `S.js` an. Die Originalspieldaten sind separat erforderlich.
