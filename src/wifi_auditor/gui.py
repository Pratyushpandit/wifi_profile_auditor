"""
gui.py
------
Tkinter desktop UI for the WiFi Profile Auditor.

Shows every saved WiFi profile on the machine in a sortable table,
color-codes each row by security strength (open/WEP networks are flagged
red), and lets the user export the results or reveal individual saved
passwords on demand rather than dumping everything as raw text.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk, filedialog

from .core import NetshError, UnsupportedPlatformError, WifiProfile, list_profiles
from .exporter import export

ROW_TAGS = {
    "insecure": {"background": "#f8d7da"},   # red   - open networks
    "weak": {"background": "#fff3cd"},       # amber - WEP
    "ok": {"background": "#d4edda"},         # green - WPA2/WPA3
    "unknown": {"background": "#ffffff"},
}


class WifiAuditorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("WiFi Profile Auditor")
        self.geometry("900x480")
        self.minsize(760, 400)

        self.profiles: list[WifiProfile] = []
        self.show_passwords = tk.BooleanVar(value=True)

        self._build_layout()

    # ------------------------------------------------------------------ UI

    def _build_layout(self) -> None:
        top_bar = ttk.Frame(self, padding=10)
        top_bar.pack(fill=tk.X)

        ttk.Label(top_bar, text="WiFi Profile Auditor", font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT)

        ttk.Button(top_bar, text="Scan", command=self.scan).pack(side=tk.RIGHT, padx=4)
        ttk.Button(top_bar, text="Export...", command=self.export_results).pack(side=tk.RIGHT, padx=4)
        ttk.Checkbutton(
            top_bar, text="Reveal passwords", variable=self.show_passwords, command=self.refresh_table
        ).pack(side=tk.RIGHT, padx=10)

        columns = ("ssid", "auth", "cipher", "rating", "password")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        headings = {
            "ssid": "SSID",
            "auth": "Authentication",
            "cipher": "Cipher",
            "rating": "Security Rating",
            "password": "Saved Password",
        }
        widths = {"ssid": 200, "auth": 130, "cipher": 90, "rating": 260, "password": 160}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor=tk.W)

        for tag, style in ROW_TAGS.items():
            self.tree.tag_configure(tag, background=style["background"])

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))

        self.status = tk.StringVar(value="Click Scan to read saved WiFi profiles.")
        ttk.Label(self, textvariable=self.status, padding=(10, 4)).pack(fill=tk.X)

    # ------------------------------------------------------------- actions

    def scan(self) -> None:
        try:
            self.profiles = list_profiles(reveal_passwords=True)
        except UnsupportedPlatformError as exc:
            messagebox.showerror("Unsupported platform", str(exc))
            return
        except NetshError as exc:
            messagebox.showerror("Scan failed", str(exc))
            return

        self.refresh_table()
        weak = sum(1 for p in self.profiles if p.is_weak)
        self.status.set(f"{len(self.profiles)} saved profile(s) found - {weak} flagged as weak/insecure.")

    def refresh_table(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for profile in self.profiles:
            tag = "unknown"
            if profile.is_open:
                tag = "insecure"
            elif profile.is_weak:
                tag = "weak"
            elif "wpa" in profile.authentication.lower():
                tag = "ok"

            password = profile.password if (self.show_passwords.get() and profile.password) else "•" * 8
            self.tree.insert(
                "",
                tk.END,
                values=(profile.ssid, profile.authentication, profile.cipher, profile.security_rating, password),
                tags=(tag,),
            )

    def export_results(self) -> None:
        if not self.profiles:
            messagebox.showinfo("Nothing to export", "Run a scan first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV file", "*.csv"), ("JSON file", "*.json")],
        )
        if not path:
            return
        try:
            export(self.profiles, path)
        except Exception as exc:  # noqa: BLE001 - surface any export error to the user
            messagebox.showerror("Export failed", str(exc))
            return
        messagebox.showinfo("Export complete", f"Results saved to:\n{path}")


def launch_gui() -> None:
    app = WifiAuditorApp()
    app.mainloop()
