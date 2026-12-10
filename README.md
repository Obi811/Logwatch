# LogWatch – Logüberwachung mit Dashboard-Anbindung (Windows-Desktop-Client)

LogWatch überwacht eine Logdatei, erkennt Fehlereinträge und meldet sie an das
zentrale Web-Dashboard (`logwatch-dashboard`). Dort laufen alle Maschinen
zusammen; die zentrale Fehler-Benachrichtigung (z. B. per E-Mail) wird vom
Dashboard übernommen – **der Client selbst verschickt keine E-Mails mehr**. Das
Programm läuft im Hintergrund mit System-Tray-Icon und kann automatisch mit
Windows starten.

---

## 1. Was die Software macht

- **Logdatei überwachen:** Eine konfigurierbare Logdatei wird in einem
  einstellbaren Intervall (Standard: 30 s) neu ausgelesen. Es werden nur die
  **neu hinzugekommenen Zeilen** seit der letzten Prüfung verarbeitet (die
  Leseposition/der Offset wird gemerkt).
- **Logrotation/Trunkierung:** Wird die Datei rotiert (ersetzt), geleert oder
  gekürzt, erkennt LogWatch das zuverlässig (über Dateigröße, Inode/Device und
  einen Fingerprint des Dateianfangs) und liest sauber ab Dateianfang weiter.
- **Zwei Fehlermodi (in der UI umschaltbar):**
  1. **Alle Fehler:** generische Fehler anhand von Standard-Stichwörtern
     (`ERROR`, `FEHLER`, `Exception`, `FATAL` – konfigurierbar, case-insensitive).
  2. **Nur bestimmte Fehler:** Du trägst eigene Muster **oder komplette
     Logzeilen** ein (eine pro Zeile). Nur dazu passende Zeilen lösen eine
     Meldung aus. Die Erkennung ist ein case-insensitiver Teilstring-Vergleich:
     Eine eingetragene Zeile „trifft", sobald sie als Textabschnitt in einer
     neuen Logzeile vorkommt.
     > **Tipp:** Wenn deine Logzeilen am Anfang einen wechselnden Zeitstempel
     > haben, trage den **stabilen Teil** der Zeile ein (die eigentliche
     > Fehlermeldung), nicht den Zeitstempel – sonst passt die Zeile wegen der
     > wechselnden Uhrzeit nie wieder.
- **Dashboard-Meldung:** Bei einem Fehler wird ein Fehlerbericht (inkl. der
  auslösenden Fehlerzeilen und optional der Logdatei) an das zentrale Dashboard
  übertragen. Die zentrale Benachrichtigung (z. B. E-Mail) übernimmt das
  Dashboard – siehe Abschnitt 8a.
- **Anti-Spam / Throttling:** Nach einem Upload gilt ein **Cooldown**
  (Standard 300 s). In dieser Zeit auftretende Fehler werden **gesammelt** und
  mit dem nächsten Upload nach Ablauf des Cooldowns gebündelt übertragen – so
  entstehen keine hunderten Einzelmeldungen.
- **Maschinen-Identität:** Maschinen-ID und Firma/Kunde werden pro Gerät
  gesetzt, damit im Dashboard sofort klar ist, von welcher Maschine/Firma der
  Fehler stammt.
- **Autostart mit Windows** (pro Benutzer, kein Admin nötig) per Checkbox.
- **System-Tray:** Fenster schließen minimiert in den Tray; Rechtsklick-Menü
  mit **Öffnen / Jetzt prüfen / Beenden**.
- **Verschlüsselte Konfiguration:** Die Einstellungen werden **nicht im
  Klartext** gespeichert (siehe Abschnitt 6).
- **Export/Import:** Eine einmal erstellte Konfiguration (inkl. deiner
  Fehlerzeilen-Liste) lässt sich als portable, verschlüsselte Datei exportieren
  und auf **beliebig vielen weiteren PCs** importieren.

---

## 2. Technische Architektur

Die **Kernlogik ist strikt vom UI getrennt** und damit ohne GUI testbar:

| Datei                     | Aufgabe                                                        |
|---------------------------|---------------------------------------------------------------|
| `logwatch/config.py`      | Konfiguration (Datenmodell, Laden/Speichern, Export/Import)   |
| `logwatch/crypto.py`      | Verschlüsselung der Konfiguration (Fernet, optional PBKDF2)   |
| `logwatch/log_reader.py`  | Inkrementelles Lesen, Offset, Rotations-/Trunkierungserkennung |
| `logwatch/detector.py`    | Fehlererkennung (beide Modi)                                   |
| `logwatch/uploader.py`    | Upload an das Dashboard (Fehlerberichte, Werkzeug-/Spindel-Laufzeiten) |
| `logwatch/monitor.py`     | Orchestrierung: lesen → erkennen → ans Dashboard melden (mit Cooldown) |
| `logwatch/autostart.py`   | Windows-Autostart (Registry-Run-Key, pro Benutzer)            |
| `logwatch/app_logging.py` | App-eigenes Logging (eigene Logdatei)                         |
| `logwatch/worker.py`      | Hintergrund-Thread für die Überwachung (QThread)              |
| `logwatch/ui.py`          | PySide6-GUI inkl. System-Tray                                 |
| `main.py`                 | Einstiegspunkt                                                 |

**Warum PySide6?** PySide6 bringt mit `QSystemTrayIcon` nativen Tray-Support
mit, ist gut mit PyInstaller paketierbar und braucht keine zusätzliche
Tray-Bibliothek (wie z.B. Tkinter + `pystray`). Dadurch ist das Projekt
einfacher und robuster zu paketieren.

---

## 3. Build-Anleitung für Windows (Schritt für Schritt)

> Diese Software läuft auf **Windows**. Die `.exe` muss **auf einem
> Windows-PC** gebaut werden (auf Linux/Mac kann keine Windows-.exe erzeugt
> werden).

1. **Python installieren** (3.10 oder neuer) von <https://www.python.org/downloads/>.
   Bei der Installation **„Add Python to PATH"** anhaken.
2. **Projekt entpacken/kopieren**, z.B. nach `C:\LogWatch`.
3. **Eingabeaufforderung (cmd)** im Projektordner öffnen.
4. **Automatisch bauen** – einfach das mitgelieferte Skript starten:
   ```bat
   build_windows.bat
   ```
   Das Skript legt eine virtuelle Umgebung an, installiert die
   Abhängigkeiten, führt die Tests aus und baut die EXE.
5. **Fertig:** Die Datei liegt unter **`dist\LogWatch.exe`**.

### Alternativ: manuell bauen
```bat
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
pip install pyinstaller
pyinstaller logwatch.spec --noconfirm
```
Ergebnis: `dist\LogWatch.exe`.

### Ohne Build einfach starten (zum Testen)
```bat
pip install -r requirements.txt
python main.py
```

---

## 4. Installation & Autostart

- **Installation:** Es ist keine klassische Installation nötig. Kopiere
  `LogWatch.exe` an einen festen Ort, z.B. `C:\Program Files\LogWatch\` oder
  `C:\LogWatch\`.
- **Autostart:** In der App die Checkbox **„Mit Windows starten"** aktivieren
  und **Speichern** klicken. LogWatch trägt sich dann im Registry-Run-Key
  `HKEY_CURRENT_USER\...\Run` ein (pro Benutzer, **kein Admin nötig**). Beim
  nächsten Login startet LogWatch automatisch. Checkbox deaktivieren + Speichern
  entfernt den Eintrag wieder.
- **Hintergrund/Tray:** Das Schließen des Fensters (X) beendet LogWatch **nicht**,
  sondern minimiert es in den System-Tray (Symbol unten rechts). Über
  Rechtsklick auf das Tray-Icon: **Öffnen / Jetzt prüfen / Beenden**.
- **Config/Logs:** Konfiguration und App-Logdatei liegen unter
  `%APPDATA%\LogWatch\` (`config.dat`, `logwatch_app.log`).

---

## 5. Dashboard-Anbindung einrichten

Der Client verschickt **keine E-Mails mehr selbst**. Stattdessen meldet er
Fehler an das zentrale Dashboard; die Benachrichtigung (z. B. per E-Mail)
erfolgt dort zentral.

In der App unter **„Zentrales Dashboard"** die Dashboard-URL und das
**Upload-Token** eintragen sowie unter **„Maschinen-Identität"** die
Maschinen-ID und Firma/Kunde setzen. Die vollständige Anleitung inkl.
API-Vertrag steht in **Abschnitt 8a**.

---

## 6. Verschlüsselung der Konfiguration

Die Konfiguration wird **verschlüsselt** gespeichert (`config.dat`, kein
Klartext, keine `.ini`). Verwendet wird `cryptography`/Fernet (AES-128-CBC +
HMAC).

- **Ohne Master-Passwort:** Es wird ein in der App eingebetteter Schlüssel
  verwendet. Das verhindert beiläufiges Mitlesen der Datei, ist aber
  naturgemäß **schwächer**, weil der Schlüssel in der Anwendung steckt.
- **Mit Master-Passwort (empfohlen):** Unter „Optionen" → **„Master-Passwort
  setzen/ändern…"** ein Passwort vergeben und **Speichern**. Der Schlüssel wird
  dann per **PBKDF2-HMAC-SHA256** aus dem Passwort abgeleitet. Die Datei ist
  anschließend nur mit diesem Passwort entschlüsselbar; beim Start fragt
  LogWatch danach.

---

## 7. Konfiguration auf mehrere PCs ausrollen

1. Auf einem PC alles einrichten (Fehlermodus, Fehlerzeilen, Dashboard-URL und
   Upload-Token …).
2. **„Konfiguration exportieren…"** → es entsteht eine portable, verschlüsselte
   Datei (`logwatch_profil.dat`). Optional mit Master-Passwort schützen.
3. Diese Datei auf die anderen PCs kopieren.
4. Dort LogWatch starten → **„Konfiguration importieren…"** → Datei wählen
   (ggf. Master-Passwort eingeben).
5. **Maschinen-ID/Firma pro PC anpassen** (damit im Dashboard die richtige
   Maschine steht) und **Speichern**.

So erstellst du die (Fehler-)Konfiguration **einmal** und spielst sie auf allen
Maschinen ein.

---

## 8. Tests (Kernlogik)

Die plattformunabhängige Kernlogik ist mit Unit-Tests abgedeckt
(Fehlererkennung in beiden Modi, inkrementelles Lesen mit Offset, Logrotation,
Config-Roundtrip & Verschlüsselung, Dashboard-Upload-Verträge,
Throttling/Cooldown).

```bash
pip install pytest
python -m pytest -q
```

---

## 8a. Zentrales Dashboard (Fehlerberichte)

Der Client meldet jeden erkannten Fehler an das zentrale Web-Dashboard
(eigenes Projekt `logwatch-dashboard`). Dort laufen alle Maschinen zusammen,
und die zentrale Fehler-Benachrichtigung (z. B. per E-Mail) wird vom Dashboard
übernommen – der Client selbst verschickt keine E-Mails.

- **Aktivierung in der GUI:** Gruppe „Zentrales Dashboard“ → Haken setzen,
  Dashboard-URL (z.B. `https://logwatch-dash.abacusai.cloud`) und das
  **Upload-Token** eintragen (muss mit dem Token des Dashboards übereinstimmen).
- **Maschinen-Identität:** Gruppe „Maschinen-Identität“ → `Maschinen-ID` und
  `Firma/Kunde` setzen. Die Maschinen-ID identifiziert das Gerät im Dashboard.
- **Automatisch ermittelt:** TeamViewer-ID (für die Fernwartung) und ein
  Hardware-Fingerprint (für die Kopier-Erkennung im Dashboard) werden mit dem
  Fehlerbericht übertragen.
- **Robustheit:** Schlägt der Upload fehl (offline, Timeout, Serverfehler), wird
  das nur protokolliert – die App läuft weiter und versucht es beim nächsten
  Zyklus erneut.

**Upload-API-Vertrag** (Feldnamen müssen zum Dashboard passen):

```
POST {dashboard-url}/api/v1/reports
Header:  X-Upload-Token: <Token>
Body:    multipart/form-data
  - Feld  "payload"  : JSON (machine_id, company, hardware_id, teamviewer_id,
                       hostname, timestamp, error_count, error_lines[], log_filename)
  - Datei "logfile"  : die Logdatei (optional)
```

Details siehe `README.md` im Projekt `logwatch-dashboard`.

### Werkzeug-Laufzeiten übertragen (ToolProperties.INI)

Zusätzlich zu den Fehlerberichten kann der Client die Laufzeiten der Werkzeuge
aus der CNC-Datei `ToolProperties.INI` an das Dashboard übertragen.

- **Aktivierung in der GUI:** in der Gruppe „Zentrales Dashboard" den Haken
  **„Werkzeug-Laufzeiten ans Dashboard übertragen"** setzen, den Pfad zur
  `ToolProperties.INI` wählen (Standard
  `C:\CNCWorkbench\Control\Toolchange\TchUni\ToolProperties.INI`) und das
  **Upload-Intervall (Minuten)** festlegen (Standard **60**, Minimum 5).
- **Ablauf:** Der Upload erfolgt einmal kurz nach dem Start der Überwachung und
  danach periodisch im eingestellten Intervall. Das zentrale Dashboard muss dafür
  aktiviert und die URL/der Upload-Token gesetzt sein.
- **Einlesen:** Die Datei wird als latin-1 gelesen (`configparser`). Jeder
  Abschnitt `[ToolProperties_ToolNNN]` ergibt ein Werkzeug (NNN = Werkzeugnummer).
  Zeiten im Format `HH:MM:SS` werden in Sekunden umgerechnet – Stunden > 24 sind
  erlaubt (z. B. `27:10:22` → 97822 s). Fehlende/fehlerhafte Werte werden zu
  `0`/`None`; eine fehlende Datei führt zu keinem Absturz, nur zu einem
  Log-Eintrag.
- **Robustheit:** wie beim Fehlerbericht-Upload „best effort" – Fehler
  beeinträchtigen die Überwachung nicht.

**Upload-API-Vertrag** (Werkzeug-Laufzeiten):

```
POST {dashboard-url}/api/v1/tool-runtimes
Header:  X-Upload-Token: <Token>
Body:    application/json
  {"machine_id": "...", "company": "...", "teamviewer_id": "...",
   "tools": [
     {"tool_no": 14, "type": 14, "act_runtime_s": 97822,
      "max_runtime_s": 36000, "avg_time_per_unit_s": 0, "diameter": 12.0},
     ...
  ]}
```

Das Dashboard legt die Werte pro (Maschine, Werkzeugnummer) als UPSERT ab und
registriert unbekannte Maschinen – wie beim Fehlerbericht-Upload – automatisch.
`teamviewer_id` ist **optional**: Ist sie gesetzt, wird sie an der Maschine
gespeichert; ein leerer/fehlender Wert überschreibt eine am Dashboard vorhandene
TeamViewer-ID nie.

### Spindel-Laufzeiten übertragen (Spindle.LOG)

Ebenfalls optional kann der Client die Spindel-Laufzeiten aus der CNC-Datei
`Spindle.LOG` an das Dashboard übertragen.

- **Aktivierung in der GUI:** in der Gruppe „Zentrales Dashboard" den Haken
  **„Spindel-Laufzeit übertragen"** setzen, den Pfad zur `Spindle.LOG` wählen
  (Standard `C:\CNCWorkbench\Bin\Spindle.LOG`) und das **Upload-Intervall
  (Minuten)** festlegen (Standard **60**, Minimum 5).
- **Ablauf:** Der Upload erfolgt einmal kurz nach dem Start der Überwachung und
  danach periodisch im eingestellten Intervall. Das zentrale Dashboard muss dafür
  aktiviert und die URL/der Upload-Token gesetzt sein.
- **Einlesen:** Die Datei wird als latin-1 gelesen (`configparser`). Jeder
  Abschnitt `[WorkTime_Spindle_N]` ergibt eine Spindel (N = Spindel-Nummer, ohne
  Suffix 1). `Total` ist die Gesamtlaufzeit; jeder Schlüssel `ToolNNNNN` trägt im
  Zahlteil die **Drehzahl** (z. B. `Tool6000` → Label `6000`), `Tool_Unknown` →
  Label `Unknown`. Zeiten `HH:MM:SS` werden in Sekunden umgerechnet (Stunden > 24
  erlaubt). Fehlende/fehlerhafte Werte werden übersprungen bzw. zu `None`.
- **Robustheit:** „best effort" – Fehler beeinträchtigen die Überwachung nicht.

**Upload-API-Vertrag** (Spindel-Laufzeiten):

```
POST {dashboard-url}/api/v1/spindle-runtimes
Header:  X-Upload-Token: <Token>
Body:    application/json
  {"machine_id": "...", "company": "...", "teamviewer_id": "...",
   "spindles": [
     {"spindle_no": 1, "total_runtime_s": 3010660,
      "speeds": [{"label": "6000", "runtime_s": 1953819},
                 {"label": "Unknown", "runtime_s": 909}]}
   ]}
```

`teamviewer_id` ist auch hier **optional** (siehe Werkzeug-Laufzeiten).

---

## 8b. Automatische Updates

Der Client kann sich selbst aktualisieren, indem er bei GitHub nachsieht, ob ein
neueres Release vorliegt.

**So funktioniert es**
- Im Hauptfenster gibt es die Gruppe **„Updates"** mit der aktuellen Version,
  der Option **„Beim Start nach Updates suchen"** und dem Button
  **„Nach Updates suchen"**.
- Beim Klick (oder beim Start, falls aktiviert) fragt der Client das neueste
  Release ab (`releases/latest`). Ist eine neuere Version verfügbar, erscheint
  ein Hinweis mit den Release-Notes und den Buttons **„Jetzt aktualisieren"** /
  **„Später"**. Bei „Jetzt aktualisieren" wird die neue `LogWatch.exe` mit
  Fortschrittsanzeige heruntergeladen, die laufende EXE ausgetauscht und die App
  neu gestartet. Ist bereits die neueste Version installiert, erscheint eine
  entsprechende Meldung.
- Der Auto-Check beim Start läuft im Hintergrund; Fehler (z. B. keine
  Internetverbindung) werden still behandelt und stören den Betrieb nicht.

**GitHub-Token (optional)**
- Bei **öffentlichem** Repo ist **kein Token nötig** – die Update-Prüfung
  funktioniert ohne weitere Einstellungen.
- Es kann aber schon **jetzt** ein persönliches Zugriffs-Token (PAT) im Feld
  **„GitHub-Token"** hinterlegt werden. Dann funktioniert alles nahtlos weiter,
  sobald das Repo später auf **privat** gestellt wird.
- Empfehlung für privaten Zugriff mit minimalen Rechten: ein **Fine-grained PAT**
  mit **Nur-Lese-Recht auf „Contents"** des Repos `Obi811/Logwatch`. Alternativ
  ein klassisches Token mit dem Scope **`repo`**.
- Das Token wird **verschlüsselt** in der lokalen Konfiguration gespeichert und
  erscheint **niemals im Klartext** in Export-Dateien oder Logs.

---

## 9. Releases & Lizenz

- **Release erstellen (mit automatischem Windows-Build):** siehe
  [`RELEASE.md`](RELEASE.md). Kurzfassung: `VERSION` + `CHANGELOG.md`
  aktualisieren, Tag `vX.Y.Z` pushen → GitHub Actions baut die `LogWatch.exe`
  und legt automatisch ein Release mit der EXE als Download an.
- **Änderungen:** siehe [`CHANGELOG.md`](CHANGELOG.md).
- **Lizenz:** MIT, siehe [`LICENSE`](LICENSE).
- **CI:** Bei jedem Push/PR laufen die Unit-Tests automatisch
  (`.github/workflows/tests.yml`), ein Sicherheits-Audit der Abhängigkeiten
  (`.github/workflows/security-audit.yml`) und der Doku-Check.

---

## 10. Hinweise / Grenzen

- Die GUI, der Autostart (Registry) und das finale PyInstaller-Build sind nur
  unter **Windows** lauffähig/testbar. Die Kernlogik wurde plattformunabhängig
  getestet.
- Die eingebettete Verschlüsselung (ohne Master-Passwort) schützt vor
  beiläufigem Mitlesen, nicht gegen gezielte Angreifer mit Zugriff auf die
  Anwendung. Für echten Schutz ein **Master-Passwort** verwenden.

## Projektpflege

- **Versionen/Änderungen:** siehe [`CHANGELOG.md`](CHANGELOG.md).
- **Offene Aufgaben/Ideen:** siehe [`TODO.md`](TODO.md).

Konvention: Bei jeder Änderung werden `CHANGELOG.md`, `TODO.md` und diese
`README.md` mitgepflegt.

### Automatisierte Doku-Pflege

- **Während der Entwicklung:** Änderungen einfach unter der Überschrift
  `## [Unveröffentlicht]` in `CHANGELOG.md` sammeln.
- **Release erstellen:** `python scripts/release.py X.Y.Z --push`
  - verschiebt den Block „Unveröffentlicht" in einen neuen Versionsabschnitt
    `## [X.Y.Z] – <Datum>`, aktualisiert `VERSION` und die Vergleichs-Links,
  - committet, setzt den Tag `vX.Y.Z` und pusht ihn → GitHub Actions baut
    automatisch die `LogWatch.exe` und legt das Release an.
  - Ohne `--push` werden nur die Doku-Dateien lokal aktualisiert.
- **CI-Prüfung `Doku-Check`:** schlägt fehl, wenn Code geändert wurde, ohne den
  `CHANGELOG.md` zu pflegen – so bleibt die Dokumentation verlässlich aktuell.

### Automatisierte Abhängigkeits- und Sicherheits-Pflege

- **Dependabot (`.github/dependabot.yml`):** prüft wöchentlich die
  Python-Pakete (`requirements.txt`) und die GitHub-Actions und schlägt
  Aktualisierungen als **gesammelte Pull-Requests** vor. Es wird nichts
  automatisch zusammengeführt – jeder Update-PR wird von dir geprüft und
  bestätigt. Bekannte Sicherheitslücken werden zusätzlich automatisch als
  PR gemeldet. Der Actions-Teil hält die Workflows aktuell (behebt u. a. die
  „Node 20"-Deprecation-Warnung).
- **Sicherheits-Audit (`.github/workflows/security-audit.yml`):** prüft die
  Abhängigkeiten bei jedem Push/PR und zusätzlich wöchentlich mit `pip-audit`
  auf bekannte Schwachstellen.
- **Tipp:** Die Tests als verpflichtende Merge-Bedingung lassen sich einmalig in
  GitHub aktivieren: *Settings → Branches → Add branch ruleset/Protection rule*
  für `main`, dort „Require status checks to pass" setzen und die Checks
  `Tests`, `Security-Audit` und `Doku-Check` auswählen. Dann kann ein PR nur
  gemergt werden, wenn alle Prüfungen grün sind.
