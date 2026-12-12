# Entwicklungsdateien (für Claude)

- `master_index.html` – arabische Hauptdatei (Quelle). Daraus erzeugt `build.py` mit `tr.json` die Dateien `de.html` und `en.html`.
- `build.py` erwartet die Dateien im selben Ordner: `index.html` (= master_index.html), `tr.json`. Ausgabe: `de.html`, `en.html`; fehlende Übersetzungen in `missing.json`.
- `site_src/make_site.py` baut aus den drei HTML-Dateien die Website (Manifest, Service Worker, Impressum, Datenschutz, noindex-Schalter in `site.json`). Pfade im Skript ggf. anpassen.
- Die Claude-Artefakt-Version (privat) ist die Arbeitskopie; diese Website wird daraus erzeugt.
