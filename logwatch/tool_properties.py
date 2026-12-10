"""Einlesen der CNC-Werkzeugdatei ``ToolProperties.INI``.

Die Steuerung legt pro Werkzeug einen INI-Abschnitt ``[ToolProperties_ToolNNN]``
an (NNN = Werkzeugnummer, 000..128). Relevant sind u.a. ``Type``, die Laufzeiten
``ActRunTime``/``MaxRunTime``/``AvgTimePerUnit`` (Format HH:MM:SS, Stunden können
> 24 sein) sowie ``Diameter``.

Besonderheiten der Datei (wichtig für robustes Parsen):
- Zeichenkodierung ist latin-1/ASCII (NICHT UTF-8), Zeilenenden CRLF.
- Werte können fehlen/leer sein -> werden zu 0 bzw. None.

Das Modul ist bewusst UI-/Netzwerk-unabhängig und damit leicht testbar.
"""
from __future__ import annotations

import configparser
import logging
import os
import re
from typing import Any, Dict, List, Optional

logger = logging.getLogger("logwatch")

# Abschnittsname -> Werkzeugnummer, z.B. "ToolProperties_Tool014" -> 14
_SECTION_RE = re.compile(r"^ToolProperties_Tool(\d+)$", re.IGNORECASE)


def parse_hms_to_seconds(value: Optional[str]) -> Optional[int]:
    """Wandelt einen Zeitstring ``HH:MM:SS`` in Gesamtsekunden um.

    - Stunden dürfen > 24 sein (z.B. ``27:10:22`` -> 97822).
    - Leere/fehlende Werte ergeben ``None``.
    - Unlesbare Werte ergeben ``None`` (kein Absturz).
    """
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    parts = s.split(":")
    try:
        if len(parts) == 3:
            h, m, sec = parts
        elif len(parts) == 2:
            h, m, sec = "0", parts[0], parts[1]
        elif len(parts) == 1:
            h, m, sec = "0", "0", parts[0]
        else:
            return None
        total = int(h) * 3600 + int(m) * 60 + int(sec)
        return total if total >= 0 else None
    except (TypeError, ValueError):
        return None


def _to_int(value: Optional[str]) -> Optional[int]:
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    try:
        return int(float(s))  # tolerant, falls als Float geschrieben
    except (TypeError, ValueError):
        return None


def _to_float(value: Optional[str]) -> Optional[float]:
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    try:
        return float(s.replace(",", "."))
    except (TypeError, ValueError):
        return None


def parse_tool_properties(path: str) -> List[Dict[str, Any]]:
    """Liest die ToolProperties.INI und liefert eine Liste von Werkzeug-Dicts.

    Jedes Dict: ``tool_no``, ``type``, ``act_runtime_s``, ``max_runtime_s``,
    ``avg_time_per_unit_s``, ``diameter``.

    Robust: fehlende Datei -> leere Liste (+ Log), fehlerhafte Werte -> 0/None,
    es wird nie eine Exception nach außen geworfen.
    """
    if not path or not os.path.isfile(path):
        logger.info("ToolProperties.INI nicht gefunden: %s", path)
        return []

    cp = configparser.ConfigParser(strict=False, interpolation=None)
    try:
        # latin-1: die Steuerung schreibt keine UTF-8-Datei.
        with open(path, "r", encoding="latin-1") as f:
            cp.read_file(f)
    except (OSError, configparser.Error) as exc:
        logger.warning("ToolProperties.INI konnte nicht gelesen werden (%s): %s", path, exc)
        return []

    tools: List[Dict[str, Any]] = []
    for section in cp.sections():
        m = _SECTION_RE.match(section.strip())
        if not m:
            continue
        try:
            tool_no = int(m.group(1))
        except (TypeError, ValueError):
            continue

        def g(key: str) -> Optional[str]:
            try:
                return cp.get(section, key)
            except (configparser.NoOptionError, configparser.Error):
                return None

        tools.append({
            "tool_no": tool_no,
            "type": _to_int(g("Type")),
            "act_runtime_s": parse_hms_to_seconds(g("ActRunTime")),
            "max_runtime_s": parse_hms_to_seconds(g("MaxRunTime")),
            "avg_time_per_unit_s": parse_hms_to_seconds(g("AvgTimePerUnit")),
            "diameter": _to_float(g("Diameter")),
        })

    tools.sort(key=lambda t: t["tool_no"])
    logger.info("ToolProperties.INI gelesen: %d Werkzeuge (%s)", len(tools), path)
    return tools
