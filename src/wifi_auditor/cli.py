"""
cli.py
------
Headless / scriptable entry point for the WiFi Profile Auditor.

Examples
--------
    python -m wifi_auditor --no-gui
    python -m wifi_auditor --no-gui --export report.csv
    python -m wifi_auditor --no-gui --hide-passwords --export report.json
"""

from __future__ import annotations

import argparse
import sys

from .core import NetshError, UnsupportedPlatformError, list_profiles
from .exporter import export


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wifi-auditor",
        description="Audit saved Windows WiFi profiles for weak/open security.",
    )
    parser.add_argument(
        "--no-gui",
        action="store_true",
        help="Run in the terminal instead of launching the Tkinter GUI.",
    )
    parser.add_argument(
        "--hide-passwords",
        action="store_true",
        help="Do not reveal saved WiFi passwords, only show security metadata.",
    )
    parser.add_argument(
        "--export",
        metavar="PATH",
        help="Write results to a .csv or .json file.",
    )
    return parser


def run_cli(hide_passwords: bool = False, export_path: str | None = None) -> int:
    try:
        profiles = list_profiles(reveal_passwords=not hide_passwords)
    except UnsupportedPlatformError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except NetshError as exc:
        print(f"Error talking to netsh: {exc}", file=sys.stderr)
        return 1

    if not profiles:
        print("No saved WiFi profiles found on this machine.")
        return 0

    header = f"{'SSID':30} {'AUTH':15} {'CIPHER':10} {'RATING':35} {'PASSWORD'}"
    print(header)
    print("-" * len(header))
    for p in profiles:
        pw = p.password if (p.password and not hide_passwords) else "-"
        print(f"{p.ssid[:30]:30} {p.authentication[:15]:15} {p.cipher[:10]:10} {p.security_rating[:35]:35} {pw}")

    weak = [p for p in profiles if p.is_weak]
    print(f"\n{len(profiles)} profile(s) scanned, {len(weak)} flagged as insecure/weak.")

    if export_path:
        export(profiles, export_path)
        print(f"Results written to {export_path}")

    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if not args.no_gui:
        from .gui import launch_gui

        launch_gui()
        return 0

    return run_cli(hide_passwords=args.hide_passwords, export_path=args.export)


if __name__ == "__main__":
    sys.exit(main())
