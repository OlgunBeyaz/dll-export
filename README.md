# Mira-Dll / DLL Export Viewer

Kleine Windows-GUI zum Auflisten der exportierten Symbole einer DLL/PE-Datei.

- Author: Kemal Akçocuk
- Lizenz: Freeware (siehe `LICENSE_FREEWARE.txt`)

Features
- Liste exportierter Symbole (Name, Ordinal, RVA, Forwarder)
- Filterfunktion
- CSV-Export

Abhängigkeiten
- Python 3.9+
- pefile (installierbar via `pip install pefile`)

Build (Erzeugen einer Einzeldatei-EXE mit PyInstaller)
```powershell
# im Projektverzeichnis
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r .\requirements.txt pyinstaller
.\.venv\Scripts\pyinstaller --onefile --noconsole --name Mira-Dll .\dll_export_viewer.py
```

GitHub
1. Erstelle ein neues Repository auf GitHub (z. B. `KemalAkcocuk/Mira-Dll`).
2. Verbinde Dein lokales Repo mit dem Remote und push:
```powershell
# lokal initialisieren (falls noch nicht geschehen)
git init
git add .
git commit -m "Initial import: Mira-Dll (DLL Export Viewer)"
# Beispiel Remote hinzufügen (ersetze URL)
git remote add origin https://github.com/<your-username>/<repo>.git
git branch -M main
git push -u origin main
```
Alternativ kannst du `gh repo create` (GitHub CLI) verwenden, um ein Remote automatisch zu erzeugen:
```powershell
# falls gh installiert und eingeloggt
gh repo create <your-username>/Mira-Dll --public --source=. --remote=origin --push
```

Kontakt
- Author: Kemal Akçocuk

## Installation
- Stelle sicher, dass `Python 3.9+` installiert ist (Windows 10/11).
- Optional: nutze eine virtuelle Umgebung.

```powershell
# im Projektordner
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r .\requirements.txt
# Falls 'pefile' fehlt: .\.venv\Scripts\python -m pip install pefile
```

## Verwendung
- Starte die Anwendung:

```powershell
.\.venv\Scripts\python .\dll_export_viewer.py
# oder (wenn Python global installiert ist)
python .\dll_export_viewer.py
```

- Klicke auf `DLL öffnen…` (oder drücke `Strg+O`) und wähle eine `DLL` oder `EXE`.
- Nutze das Eingabefeld „Filter“, um nach Symbolnamen, Ordinalen oder Forwardern zu suchen.
- Exportiere die aktuelle Ansicht über `CSV exportieren…` (Button oder Menü `Datei > CSV exportieren…`).

## Tastenkürzel
- `Strg+O`: Datei öffnen-Dialog.
- `Alt+F4`: Anwendung beenden.

## CSV-Export
- Exportiert die aktuell gefilterte Liste in eine CSV-Datei (`Name`, `Ordinal`, `RVA (hex)`, `Forwarder`).
- Wähle den Zielpfad über den Speicherdialog.

## Hinweise
- Unterstützt PE-Dateien (`.dll`, `.exe`); zeigt Forwarder (weitergeleitete Exporte) an.
- Keine Änderungen an der Quelldatei; die Anwendung ist read-only.
- Bei fehlendem `pefile` erscheint ein Hinweisdialog zur Installation.
- Für ungewöhnlich gepackte oder beschädigte Dateien kann das Auslesen fehlschlagen.


