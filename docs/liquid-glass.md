# Rubrum · Liquid Glass / Burnt Orange

Basis: die schlanke Pages-Version, nicht das alte Uni-Dashboard. Gesetze und Markierungen sind die einzigen Hauptbereiche. Planer, Lernen, Skripte und ihre Anmerkungen bleiben im unveränderten Archiv unter dem bisherigen Pfad. Der Startlink bleibt gleich.

- Dunkel ist der Standard ohne gespeicherte Wahl. Hell, Dunkel und Auto sind weiterhin wählbar. Das frühere Navy wird im schlanken Rubrum dunkel dargestellt, ohne den gespeicherten Wert umzuschreiben. Archiv und Archiv-Theme bleiben eigenständig.
- Die Lesespalte ist bis 700 CSS px breit und hat keine Glaskarte. Bookmark und Inhaltsverzeichnis sitzen in den Lesewerkzeugen. Das Inhaltsverzeichnis nutzt die vorhandene filterbare Liste; Escape stellt den Auslöser wieder her, die Auswahl übergibt den Fokus an die Norm. Die eigene Pencil-Leiste erscheint nur im Markiermodus. Der ursprüngliche normale Text, die Markierbereiche, der Split-View auf breiten Fenstern und die Tastaturübergabe bleiben erhalten.
- Auf schmalen Fenstern liegen die zwei Tabs unten mit Safe Area; oben bleiben Suche und Einstellungen. Aktionen werden nicht auf unter 44 CSS px verkleinert. Überschriften dürfen bei stark vergrößertem Text umbrechen.
- Die fünfte Standardfarbe wechselt von Orange zu Violett. Es ist weiterhin Farbindex 4. Gespeicherte Bereiche, individuelle Bedeutungen und bewusst gewählte Sonderfarben werden nicht verändert. Das Backup-Format und die Datenbank bleiben gleich.
- Glas gehört nur zu den Werkzeugen. Material, Lichtkanten, Schatten, kontrollierter Untergrund und Fallbacks stehen in `rubrum-design.css`. Safari/WebKit verwendet den Blur statt der optionalen SVG-Brechkante in Chromium. Das ist eine Web-Annäherung, kein natives Apple-Material. Bei erhöhtem Kontrastbedarf oder reduzierter Transparenz (Systemoption oder Rubrum-Schalter) werden die Kontrollflächen deckend.
- Die [Apple HIG zu Materialien](https://developer.apple.com/design/human-interface-guidelines/materials) geben die Trennung von Inhalt und Steuerung vor. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) ist die Grundlage für die Kontrastmessung; 44 CSS px ist Rubrums Ziel für zentrale Bedienelemente, keine Aussage über native Apple-Punkte.

## Tests und Weitergabe

Für die lokale Kopie `index.html`, `rubrum-design.css` und das unveränderte `archiv.html` im selben Ordner lassen. Kein automatischer Datentransfer zwischen einer lokalen Kopie und GitHub Pages; dafür den Vollexport verwenden. Der Pages-Service-Worker lädt das Stylesheet offline mit und übernimmt ein bereits zwischengespeichertes Archiv in den neuen Cache.

- `tests/law_focus.py`: Browser-Regressionstest für Suche, Tastaturfokus, Markieren/Filtern, Links, Offline, Archiv sowie Vollsicherung mit PDF/Pencil-Testdaten.
- `tests/design_qa.py`: Layoutmatrix, Hell/Dunkel, Kontrast-Stichprobe, 200 % Text, deckender Modus und Wechsel vom vorherigen Cache inklusive Archiv.
- `tests/glass_reader.py`: direkter Ablauf für TOC, Merken, Pencil-Palette, Farbindex 4 und Markierungsansicht.
- Ausstehend: echtes iPad im kleinstmöglichen Fenster neben OneNote, mit Apple Pencil und VoiceOver. Der Browser-Test mit WebKit ersetzt kein iPadOS-Gerät.
