# Rubrum · Papier & Bordeaux

**Aufgabe:** Neben einem Skript und eigenen Notizen in OneNote in einem möglichst schmalen iPad-Fenster eine Norm finden, lesen, gezielt markieren und später exakt wiederfinden. Erfolg heißt: weniger Platz für Werkzeuge, keine versteckten Kernaktionen, kein Verlust der Lesestelle oder lokaler Daten. Kein zusätzliches Dashboard und keine Wiederaufnahme des PDF-Readers in der Hauptansicht.

## Ist-Analyse und Entscheidung

Ausgangspunkt: Pages-Commit `8dfcec2`, zwei unabhängige KI-Reviews und das vorherige Workflow-/Designaudit. Der Benchmark dort zeigt vertraute Muster wie den Einstieg über ein Normzitat und kontextbezogene Navigation. Rubrum übernimmt das Muster, nicht die Gestaltung. Es lagen keine Nutzungsdaten, Supportmeldungen oder Interviews zur Auswertung vor.

| Oberfläche | Problem vorher | Entscheidung |
| --- | --- | --- |
| Kopf und Zitiernavigation | Zwei stark umrissene Werkzeug-Gruppen konkurrieren mit dem Gesetz | Ein gruppierter Kopf; Zitierleiste mit dünner Trennung statt weiterer Karte |
| Stift | Farbe, Modus und Rückgängig wichtig, aber ständig gleich stark | Eine zurückhaltende Werkzeugleiste; aktiver Modus per Wortlaut und Farbe; Palette auf Abruf |
| Norm | Dieselbe Flächenbehandlung wie für Werkzeuge | Deckendes Papier, ruhigere Metadaten, Serifenschrift nur für die Normkennung, vertraute Systemschrift für Lesetext |
| Suche | Norm wird geöffnet, verzögerte Fokus-Rückgabe holt Tastaturnutzer aber zur Lupe zurück | Bestätigung an Norm oder Folgedialog übergeben; Abbruch führt weiter zum Auslöser |
| Markierungen | Farbe und Rahmen können die eigentliche Fundstelle übertönen; fixer Rücksprungabstand | Zitat und Kategorietext mit schmaler Farbkante; Fokusfreiraum am realen Kopf messen |
| Einstellungen und Archiv | Komfortoptionen sollen nicht in den Leseweg geraten | Farbschema und deckende Leiste in Einstellungen; Archiv separat und unverändert |

Drei Richtungen: **Editorial** (Papier, Bordeaux, bibliografische Typografie), **Systemnah** (neutrales Grau, stärker Apple-nah), **Index** (fast monochrom, harte Trennlinien, kompakter). Editorial gibt dem Gesetz eine erkennbare eigene Identität neben OneNote und bleibt im kleinen Fenster ruhiger als der Index. Der Umbau ist evolutionär: Navigation, Daten und Route bleiben vertraut.

**Prinzipien:** 1. Gesetz vor Werkzeug. 2. Bordeaux zeigt Auswahl und wichtige Handlungen, keine Dekoration. 3. Zustand ist ohne Farbwahrnehmung verständlich. 4. Schmale Fenster sind Normalfall; nicht durch kleinere Trefferflächen retten. 5. Offline und Datenbestand gehören zur Abnahme jedes Releases.

**Kompakt-Wireflow:** `[Gesetze | Markierungen | Suche | Einstellungen]` → `[Bibliothek | Zurück | Fundstelle | Weiter | Mehr]` → `[Pencil-Modus | Farbe | Rückgängig]` → `[Inhaltsverzeichnis]` → **Norm**. Suche und Palette sind nur bei Bedarf offen. Von **Markierungen → Filter → Zitat → Norm** führt der Rückweg mit demselben Filter zum selben Eintrag.

## Designsystem im Code

`rubrum-design.css` enthält die wartbaren Tokens. Es ist auf die neue Hauptansicht und den Bildschirm begrenzt; das Archiv und der Druckstil werden nicht überschrieben.

| Gruppe | Projektwert / Anwendung |
| --- | --- |
| Flächen und Text | Hell: Grund `#f4efe9`, Papier `#fffdf9`, Text `#272128`; dunkel: Grund `#19151a`, Papier `#241e25`, Text `#f8eff5`; Nachtblau bleibt eigenständig |
| Akzent und semantische Rollen | Hell `#7c2845`, dunkel `#f3b4cd`; getrennt von Auswahlfläche, Fokus, Text auf Akzent und semantischen Fehlerfarben des bestehenden Systems |
| Typografie | Systemschrift; Serifenschrift nur für die Normkennung. Metadaten .8125 rem, Labels .875 rem, Titel 1.25 rem; Gesetzestext startet bei 18 CSS px und folgt der Lese-Skalierung |
| Abstände und Ecken | Raster 4/8/12/16 CSS px bei 16 px Basis; Kontrollen 10 px, Fläche 16 px, Dialog 20 px, jeweils in rem |
| Interaktion | 44 CSS px für Kernziele; sichtbarer 2-px-Fokus, deaktiviert ohne Bewegung; 160 ms für Farbwechsel, ohne Übergang bei reduzierter Bewegung |
| Material | Normen, Listen und Dialoge sind deckend. Nur der App-Kopf kann einen CSS-Blur von 16 px mit 95 % Tönung verwenden. Deckender Fallback, Systemeinstellungen und manuelle Option. Kein natives Liquid Glass. |

**Komponentenregeln:** Ein Primärbutton pro Entscheidungsgruppe. Iconbuttons brauchen einen zugänglichen Namen; Navigation zeigt Beschriftungen, Gewicht und Auswahlkante. Suche: editierbares Feld, Filter, sichtbarer Tastaturtreffer, Status für Treffer und Leerfall, Import als Wiederherstellung. Lesefläche: keine Filter oder Verläufe hinter dem Gesetz. Markierung: Farbkante plus Kategorie, Zitat als klares Ziel. Lade- und Fehlerzustände bleiben an der bestehenden Import-/Speicherlogik; CSS verschleiert keine Meldung.

**Referenzen:** [Apple HIG Materials](https://developer.apple.com/design/human-interface-guidelines/materials) für die Materialrollen; [Apple HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography) für die typografische Hierarchie; [WCAG 2.2](https://www.w3.org/TR/WCAG22/) für die Prüfkriterien (normaler Text 4,5:1; erforderliche visuelle Begrenzungen 3:1; 44 CSS px als Projektziel, nicht als Gleichsetzung mit nativen pt oder als allgemeines WCAG-AA-Minimum).

## Abnahme und Nachmessung

- `tests/law_focus.py`: Suche per Klick und Enter, Escape-Fokus, Markieren und Rücksprung, Tiefenlink, Offline und Datensicherung, simulierte Pencil- und Finger-Eingabe im Chromium-Test.
- `tests/design_qa.py`: 280–1440 CSS px, Kern-Zielflächen, zusätzliche 200 %-Prüfung, gerenderte Farbpaare in drei Farbschemata, deckende Leiste, Reduktion der Animationen. Mit Baseline-Verzeichnis: Wechsel von Cache 23 auf 24 bei gleicher Origin und zuvor geladenem Archiv.
- Offene **Hardware-Abnahme**: iPad neben OneNote im kleinsten tatsächlich verfügbaren Fenster; zuerst nach `EStG § 15` suchen oder das Gesetz importieren, dann in zwei Farben markieren und rückgängig machen, zuletzt filtern, Zitat öffnen, zurückspringen und offline neu öffnen. Mit Pencil, Touch sowie VoiceOver wiederholen. Keine Browseremulation als Geräteabnahme ausgeben.
- Für eine spätere kleine, moderierte Runde: Vorher/Nachher dieselben drei Aufgaben, Abschluss ohne Hilfe, Zeit und Fehlaktionen vergleichen. Für Navigation: ohne Vorgabe zeigen lassen, wo ein gespeichertes Zitat und die Sicherung vermutet werden. Erst danach über zusätzliche Messung oder einen A/B-Test entscheiden; kein Tracking eingebaut.
