# TODO / Aufgabenliste – LogWatch

Hier können offene Aufgaben, Ideen und Fehler eingetragen werden.
Zum Abhaken einfach `[ ]` in `[x]` ändern. Neue Punkte unten anhängen.

---

## 🔧 Offen

- [ ] Code-Signierung der `.exe` (Zertifikat besorgen, damit kein SmartScreen-Hinweis erscheint)
- [ ] Auf echtem Windows-PC testen (Autostart, Tray, Dashboard-Upload)
- [ ] 
- [ ] 
- [ ] 

## 💡 Ideen / Verbesserungen

- [ ] Optional: zentrale Benachrichtigung im Dashboard auch per anderem Kanal (z. B. Teams/Slack)
- [ ] 
- [ ] 
- [ ] 

## 🐞 Fehler / Bugs

- [ ] 
- [ ] 
- [ ] 

---

## ✅ Erledigt

- [x] TeamViewer-ID (feste Geräte-ID aus der Registry) auch bei Werkzeug-/Spindel-Upload mitsenden; `upload_tool_runtimes` sendet jetzt zusätzlich `machine_id`/`company` (Vertrag wie Spindel-Upload). Leere ID überschreibt am Dashboard nichts.
- [x] Eigenen E-Mail-Versand aus dem Client entfernt (SMTP, `mailer.py`, Empfängerverwaltung); zentrale Fehler-Benachrichtigung läuft jetzt ausschließlich über das Dashboard (v0.5.0)
- [x] Spindel-Laufzeiten aus `Spindle.LOG` einlesen und ans Dashboard übertragen (`POST /api/v1/spindle-runtimes`), mit Checkbox, Pfadauswahl und Upload-Intervall (Standard 60 Min.)
- [x] Werkzeug-Laufzeiten aus `ToolProperties.INI` einlesen und ans Dashboard übertragen (`POST /api/v1/tool-runtimes`), mit Checkbox, Pfadauswahl und Upload-Intervall (Standard 60 Min.)
- [x] Windows-Client mit einfacher UI erstellt
- [x] Log-Überwachung + Fehlererkennung (alle / nur bestimmte Zeilen)
- [x] E-Mail-Versand per SMTP inkl. Logdatei-Anhang, Firma/Maschine
- [x] Bis zu 5 Empfänger konfigurierbar
- [x] Verschlüsselte Konfiguration + Export/Import für mehrere PCs
- [x] Autostart mit Windows
- [x] GitHub-Release mit automatischem Windows-Build (v0.1.0)
- [x] TeamViewer-ID auslesen und in E-Mail + Dashboard-Upload mitsenden (v0.2.0)
- [x] Hardware-ID (PC-Fingerprint) für Wiedererkennung/Kopier-Erkennung (v0.2.0)
- [x] Maschinen-ID und Firma/Kunde in Client-Config und UI (v0.2.0)
- [x] Upload von Fehlerberichten + Logdatei an das zentrale Dashboard (v0.2.0)
- [x] Automatisierte Doku-Pflege: Release-Skript `scripts/release.py` + CI-Doku-Check
- [x] Automatisierte Abhängigkeits-Updates per Dependabot (Python + GitHub-Actions, wöchentliche PRs)
- [x] Automatische Sicherheits-Updates bei bekannten Schwachstellen (Dependabot Security)
- [x] Sicherheits-Audit der Abhängigkeiten per `pip-audit` (CI-Workflow `Security-Audit`)
- [x] Update-Funktion: Prüfung/Download/Installation neuer Releases über GitHub, optionales verschlüsseltes PAT, Auto-Check beim Start (Code-Signierung bleibt offen)
