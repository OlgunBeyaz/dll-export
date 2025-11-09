#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DLL Export Viewer (minimal GUI)
- Select a DLL and list all exported symbols (name, ordinal, RVA, forwarded)
- Filter by text
- Export to CSV
Requires: pefile (pip install pefile)
Tested with Python 3.9+ on Windows 10/11

Author: Kemal Akçocuk
License: Freeware (see LICENSE_FREEWARE.txt)
"""

import sys
import os
import csv
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import List, Tuple

try:
    import pefile
except ImportError:
    pefile = None

# Author / branding
AUTHOR = "Kemal Akçocuk"
APP_NAME = "Mira-Dll / DLL Export Viewer"
FREEWARE_NOTICE = (
    f"{APP_NAME}\n" 
    f"Author: {AUTHOR}\n\n"
    "This software is provided as Freeware (free of charge).\n"
    "See LICENSE_FREEWARE.txt for details."
)


class ExportRow:
    __slots__ = ("name", "ordinal", "rva", "is_forwarded", "forwarder")

    def __init__(self, name: str, ordinal: int, rva: int, is_forwarded: bool, forwarder: str):
        self.name = name
        self.ordinal = ordinal
        self.rva = rva
        self.is_forwarded = is_forwarded
        self.forwarder = forwarder


class DllExportViewer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DLL Export Viewer (pefile)")
        self.geometry("900x560")
        self.minsize(720, 420)

        # State
        self.current_path = None
        self.rows: List[ExportRow] = []
        self.filtered_rows: List[ExportRow] = []

        # Top bar
        top = ttk.Frame(self, padding=(10, 8))
        top.pack(side=tk.TOP, fill=tk.X)

        self.path_var = tk.StringVar(value="(keine Datei geöffnet)")
        self.path_lbl = ttk.Label(top, textvariable=self.path_var, width=80)
        self.path_lbl.pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(top, text="DLL öffnen…", command=self.on_open).pack(side=tk.LEFT)
        ttk.Button(top, text="CSV exportieren…", command=self.on_export_csv).pack(side=tk.LEFT, padx=(6, 0))

        # Filter bar
        filt = ttk.Frame(self, padding=(10, 0))
        filt.pack(side=tk.TOP, fill=tk.X, pady=(4, 0))
        ttk.Label(filt, text="Filter:").pack(side=tk.LEFT)
        self.filter_var = tk.StringVar()
        ent = ttk.Entry(filt, textvariable=self.filter_var)
        ent.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))
        ent.bind("<KeyRelease>", self.on_filter_change)
        ttk.Button(filt, text="Leeren", command=lambda: self.filter_var.set("")).pack(side=tk.LEFT, padx=(6, 0))

        # Treeview
        cols = ("name", "ordinal", "rva", "forwarded")
        self.tree = ttk.Treeview(self, columns=cols, show="headings")
        self.tree.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=8)

        self.tree.heading("name", text="Name")
        self.tree.heading("ordinal", text="Ordinal")
        self.tree.heading("rva", text="RVA (hex)")
        self.tree.heading("forwarded", text="Weitergeleitet (Forwarder)")

        self.tree.column("name", width=320, anchor=tk.W)
        self.tree.column("ordinal", width=80, anchor=tk.E)
        self.tree.column("rva", width=120, anchor=tk.E)
        self.tree.column("forwarded", width=320, anchor=tk.W)

        # Status bar
        status = ttk.Frame(self, padding=(10, 0))
        status.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 10))
        self.count_var = tk.StringVar(value="0 Symbole")
        ttk.Label(status, textvariable=self.count_var).pack(side=tk.LEFT)

        # Menu (optional)
        self._init_menu()

        # Show a brief startup info / splash-like dialog
        try:
            # Non-modal info shown at startup so user sees author and license note
            messagebox.showinfo(f"{APP_NAME} — Info", FREEWARE_NOTICE)
        except Exception:
            # If GUI not available, silently continue
            pass

        # Quick tip if pefile missing
        if pefile is None:
            messagebox.showinfo(
                "Hinweis",
                "Das Modul 'pefile' ist nicht installiert.\n\n"
                "Installiere es mit:\n    pip install pefile"
            )

    def _init_menu(self):
        mbar = tk.Menu(self)
        file_m = tk.Menu(mbar, tearoff=0)
        file_m.add_command(label="DLL öffnen…", command=self.on_open, accelerator="Ctrl+O")
        file_m.add_command(label="CSV exportieren…", command=self.on_export_csv, state=tk.DISABLED)
        file_m.add_separator()
        file_m.add_command(label="Beenden", command=self.destroy, accelerator="Alt+F4")
        mbar.add_cascade(label="Datei", menu=file_m)

        help_m = tk.Menu(mbar, tearoff=0)
        help_m.add_command(label="Über", command=self.on_about)
        mbar.add_cascade(label="Hilfe", menu=help_m)

        self.config(menu=mbar)
        # Store for later enable/disable
        self._menu_file = file_m

        # Bindings
        self.bind_all("<Control-o>", lambda e: self.on_open())

    def on_about(self):
        messagebox.showinfo(
            "Über",
            f"{APP_NAME}\n"
            "Listet exportierte Symbole aus PE/DLL.\n"
            "Benötigt: pefile\n\n"
            f"Author: {AUTHOR}\n"
            "This software is provided as Freeware. See LICENSE_FREEWARE.txt for details.\n"
            "© 2025"
        )

    def on_open(self):
        path = filedialog.askopenfilename(
            title="DLL-Datei auswählen",
            filetypes=[("DLL/EXE", "*.dll *.DLL *.exe *.EXE"), ("Alle Dateien", "*.*")],
        )
        if not path:
            return
        self.load_exports(path)

    def load_exports(self, path: str):
        global pefile
        if pefile is None:
            try:
                import pefile as _pe
                pefile = _pe
            except Exception as e:
                messagebox.showerror("Fehler", f"pefile konnte nicht importiert werden:\n{e}")
                return

        try:
            pe = pefile.PE(path, fast_load=True)
            # Load export directory explicitly if fast_load
            pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_EXPORT']])
        except Exception as e:
            messagebox.showerror("Fehler", f"Datei kann nicht als PE geladen werden:\n{e}")
            return

        self.current_path = path
        self.path_var.set(path)

        self.rows.clear()
        if hasattr(pe, "DIRECTORY_ENTRY_EXPORT") and pe.DIRECTORY_ENTRY_EXPORT:
            for sym in pe.DIRECTORY_ENTRY_EXPORT.symbols:
                try:
                    name = sym.name.decode("utf-8", errors="replace") if sym.name else ""
                except Exception:
                    name = ""
                ordinal = int(getattr(sym, "ordinal", 0))
                rva = int(getattr(sym, "address", 0))
                # Forwarder detection
                forwarder = ""
                is_forwarded = False
                try:
                    fwd = getattr(sym, "forwarder", None)
                    if fwd:
                        if isinstance(fwd, (bytes, bytearray)):
                            forwarder = fwd.decode("utf-8", errors="replace")
                        else:
                            forwarder = str(fwd)
                        is_forwarded = True
                except Exception:
                    pass

                self.rows.append(ExportRow(name=name, ordinal=ordinal, rva=rva,
                                           is_forwarded=is_forwarded, forwarder=forwarder))
        else:
            messagebox.showinfo("Info", "Keine Exporttabelle gefunden.")

        self.apply_filter()
        # Enable CSV in menu if we have rows
        try:
            self._menu_file.entryconfig("CSV exportieren…", state=(tk.NORMAL if self.rows else tk.DISABLED))
        except Exception:
            pass

    def apply_filter(self):
        q = self.filter_var.get().strip().lower()
        if not q:
            self.filtered_rows = list(self.rows)
        else:
            self.filtered_rows = [
                r for r in self.rows
                if q in (r.name or "").lower() or q in (r.forwarder or "").lower()
                or q == str(r.ordinal)
            ]
        self.refresh_tree()

    def refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        for r in self.filtered_rows:
            fwd_text = r.forwarder if r.is_forwarded and r.forwarder else ""
            self.tree.insert(
                "", "end",
                values=(r.name or "(unnamed)",
                        r.ordinal,
                        f"0x{r.rva:08X}",
                        fwd_text)
            )
        self.count_var.set(f"{len(self.filtered_rows)} von {len(self.rows)} Symbolen")

    def on_filter_change(self, _event=None):
        self.apply_filter()

    def on_export_csv(self):
        if not self.rows:
            messagebox.showinfo("Info", "Keine Daten zum Exportieren.")
            return

        default_name = "exports.csv"
        if self.current_path:
            base = os.path.splitext(os.path.basename(self.current_path))[0]
            default_name = f"{base}_exports.csv"

        out_path = filedialog.asksaveasfilename(
            title="CSV speichern",
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("CSV", "*.csv"), ("Alle Dateien", "*.*")],
        )
        if not out_path:
            return

        try:
            with open(out_path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Name", "Ordinal", "RVA_hex", "Forwarder"])
                for r in self.filtered_rows:
                    w.writerow([r.name or "", r.ordinal, f"0x{r.rva:08X}", r.forwarder or ""])
            messagebox.showinfo("OK", f"CSV exportiert:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Fehler", f"CSV konnte nicht gespeichert werden:\n{e}")


def main():
    # Ensure on Windows for best compatibility, but allow other OS for inspection
    if os.name != "nt":
        # Not fatal — only a warning
        print("Warnung: Dieses Tool ist primär für Windows gedacht.", file=sys.stderr)

    app = DllExportViewer()
    app.mainloop()


if __name__ == "__main__":
    main()
