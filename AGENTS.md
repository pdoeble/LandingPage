# Arbeitsanweisung für Agenten

Dieses Repository enthält die Landing Page für Richard Levys Besuch: eine Begrüßung, drei Kacheln zu den Projektseiten, die beteiligten Personen mit Foto und Kontakt, den Tagesablauf und eine Kalenderdatei. Es ist öffentlich und wird als GitHub Page veröffentlicht; jeder Push auf `main` ist etwa eine Minute später online.

## Regeln

- Inhalte stehen nur in `content.json`, das Layout in `src/template.html`. `index.html` und `visit-<datum>.ics` werden gebaut und nie von Hand bearbeitet.
- Nach jeder Änderung: `python tools/build.py`, dann `python tools/build.py --check` und `python -m unittest discover -s tests`. Gebaute Dateien mit committen.
- Nichts Vertrauliches: keine Profile, Gesprächsnotizen oder Strategie zu Richard, keine lokalen Pfade. Personenangaben, Fotos und Kontaktdaten nur, soweit sie öffentlich stehen oder Philip sie für diese Seite freigegeben hat. Freigegeben am 3.12.2026: die Fotos aus dem Profilbildordner des BMFTR-Antrags und von Rennstall Esslingen, die Mailadressen in `content.json`, die Mobilnummern von Philip und Marc. Weitere Mobilnummern nur nach Freigabe durch Philip und Zustimmung der Person; das BMFTR-Kontaktregister selbst ist vertraulich und kein Build-Input.
- Uhrzeit und Ort erst mit `time_confirmed` bzw. `location_confirmed` auf `true` setzen, wenn Philip sie bestätigt hat. Bis zur bestätigten Uhrzeit zeigt die Seite „to be confirmed“ und die Kalenderdatei ist `TENTATIVE`. Ein Ort mit `location_confirmed: false` erscheint mit „exact meeting point to follow“. Bei jeder Änderung von Zeit oder Ort `meeting.sequence` um eins erhöhen.
- Sichtbarkeit des Repositories und GitHub Pages schaltet nur Philip Döbler oder ein Agent auf seinen ausdrücklichen Auftrag. Gepusht wird nur, was Philip für die Seite beauftragt hat.
- Commits klein, englisch, im Imperativ; nur eigene Dateien mit Pfadangabe stagen. Autor ist die GitHub-Noreply-Adresse (lokal eingestellt), keine persönliche Mailadresse.
- Die Projektseiten verlinken hierher zurück. Wer die Adresse dieser Seite ändert, zieht die Links in `pdoeble/TimeAttackrFiles` (`src/canvas/document.html`), `pdoeble/Load-Encode-AI` (`src/document.html`) und auf der Microtubes-Seite nach.
