# Arbeitsanweisung für Agenten

Dieses Repository enthält die Landing Page für Richard Levys Besuch: eine Begrüßung, drei Kacheln zu den Projektseiten, die Vorstellung der Gastgeber, die Agenda und eine Kalenderdatei. Es wird als GitHub Page veröffentlicht und ist deshalb öffentlich lesbar.

## Regeln

- Inhalte stehen nur in `content.json`, das Layout in `src/template.html`. `index.html` und `visit-<datum>.ics` werden gebaut und nie von Hand bearbeitet.
- Nach jeder Änderung: `python tools/build.py`, dann `python tools/build.py --check` und `python -m unittest discover -s tests`. Gebaute Dateien mit committen.
- Nichts Vertrauliches: keine Profile, Gesprächsnotizen, Kontaktdaten oder Strategie zu Richard, keine lokalen Pfade. Personenangaben nur, soweit sie auf den verlinkten Projektseiten bereits öffentlich stehen oder Philip sie für diese Seite freigegeben hat.
- Uhrzeit und Ort erst mit `time_confirmed` bzw. `location_confirmed` auf `true` setzen, wenn Philip sie bestätigt hat. Vorher zeigt die Seite „to be confirmed“ und die Kalenderdatei ist `TENTATIVE`.
- Sichtbarkeit des Repositories und GitHub Pages schaltet nur Philip Döbler oder ein Agent auf seinen ausdrücklichen Auftrag. Jeder Push auf `main` ist dann sofort online.
- Commits klein, englisch, im Imperativ; nur eigene Dateien mit Pfadangabe stagen. Autor ist die GitHub-Noreply-Adresse (lokal eingestellt), keine persönliche Mailadresse.
- Die Projektseiten verlinken hierher zurück. Wer die Adresse dieser Seite ändert, zieht die Links in `pdoeble/TimeAttackrFiles` (`src/canvas/document.html`), `pdoeble/Load-Encode-AI` (`src/document.html`) und auf der Microtubes-Seite nach.
