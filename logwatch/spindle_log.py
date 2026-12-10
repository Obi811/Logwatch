"""Einlesen der CNC-Spindel-Laufzeitdatei ``Spindle.LOG``.

Die Steuerung legt je Spindel einen INI-artigen Abschnitt
``[WorkTime_Spindle_N]`` an (N = Spindel-Nummer). Darin steht die
Gesamtlaufzeit ``Total`` sowie je verwendeter Drehzahl ein Schlüssel
``ToolNNNNN`` (NNNNN = Drehzahl/RPM) mit der Laufzeit bei dieser Drehzahl.
``Tool_Unknown`` steht für eine unbekannte Drehzahl.

Alle Zeiten liegen im Format ``HH:MM:SS`` vor (Stunden können > 24 sein).

Besonderheiten der Datei (wichtig für robustes Parsen):
- Zeichenkodierung ist latin-1/ASCII (NICHT UTF-8), Zeilenenden CRLF.
- Werte können fehlen/leer sein -> werden übersprungen bzw. zu 0.

Das Modul ist bewusst UI-/Netzwerk-unabhängig und damit leicht testbar.
``parse_hms_to_seconds`` wird aus ``tool_properties`` wiederverwendet.
"""
from __future__ import annotations

import configparser
import logging
import os
import re
from typing import Any, Dict, List, Optional

from .tool_properties import parse_hms_to_seconds

logger = logging.getLogger("logwatch")

# Abschnittsname -> Spindel-Nummer, z.B. "WorkTime_Spindle_1" -> 1
_SECTION_RE = re.compile(r"^WorkTime_Spindle(?:_(\d+))?$", re.IGNORECASE)

# Drehzahl-Label aus einem Schlüssel, z.B. "Tool6000" -> "6000",
# "Tool_Unknown" -> "Unknown".
_TOOL_KEY_RE = re.compile(r"^Tool_?(.+)$", re.IGNORECASE)


def _speed_label(key: str) -> Optional[str]:
    """Ermittelt das Drehzahl-Label aus einem Schlüsselnamen.

    - ``Tool6000`` -> ``"6000"``
    - ``Tool_Unknown`` -> ``"Unknown"``
    - alles andere -> ``None`` (wird übersprungen)
    """
    m = _TOOL_KEY_RE.match(key.strip())
    if not m:
        return None
    rest = m.group(1).strip()
    if not rest:
        return None
    if rest.lower() == "unknown":
        return "Unknown"
    return rest


def parse_spindle_log(path: str) -> List[Dict[str, Any]]:
    """Liest die Spindle.LOG und liefert eine Liste von Spindel-Dicts.

    Jedes Dict: ``spindle_no`` (int), ``total_runtime_s`` (int|None) und
    ``speeds`` (Liste von ``{"label": str, "runtime_s": int}``).

    Robust: fehlende Datei -> leere Liste (+ Log), fehlerhafte Werte -> 0/None
    bzw. werden übersprungen; es wird nie eine Exception nach außen geworfen.
    """
    if not path or not os.path.isfile(path):
        logger.info("Spindle.LOG nicht gefunden: %s", path)
        return []

    cp = configparser.ConfigParser(strict=False, interpolation=None)
    try:
        # latin-1: die Steuerung schreibt keine UTF-8-Datei.
        with open(path, "r", encoding="latin-1") as f:
            cp.read_file(f)
    except (OSError, configparser.Error) as exc:
        logger.warning("Spindle.LOG konnte nicht gelesen werden (%s): %s", path, exc)
        return []

    spindles: List[Dict[str, Any]] = []
    for section in cp.sections():
        m = _SECTION_RE.match(section.strip())
        if not m:
            continue
        # Spindel-Nummer aus dem Namen; ohne Suffix -> 1.
        try:
            spindle_no = int(m.group(1)) if m.group(1) else 1
        except (TypeError, ValueError):
            spindle_no = 1

        total_runtime_s: Optional[int] = None
        speeds: List[Dict[str, Any]] = []
        for key, value in cp.items(section):
            if key.strip().lower() == "total":
                total_runtime_s = parse_hms_to_seconds(value)
                continue
            label = _speed_label(key)
            if label is None:
                continue
            runtime_s = parse_hms_to_seconds(value)
            if runtime_s is None:
                continue
            speeds.append({"label": label, "runtime_s": runtime_s})

        spindles.append({
            "spindle_no": spindle_no,
            "total_runtime_s": total_runtime_s,
            "speeds": speeds,
        })

    spindles.sort(key=lambda s: s["spindle_no"])
    logger.info("Spindle.LOG gelesen: %d Spindel(n) (%s)", len(spindles), path)
    return spindles
