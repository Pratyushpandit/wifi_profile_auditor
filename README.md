# WiFi Profile Auditor

A Windows desktop + CLI tool that audits every WiFi profile saved on your
machine and flags weak or open security configurations, built with Python
and Tkinter.

Windows caches the credentials for every network you've ever connected to.
Most people never check what's actually saved there, or whether any of it
is still using outdated, easily-cracked security. This tool surfaces that
information in one place: SSID, authentication type, cipher, saved
password, and a plain-English security rating, in a sortable, color-coded
table you can export to CSV/JSON for a written report.

## Features

- **GUI mode** - a Tkinter table view with rows color-coded by risk (red =
  open network, amber = WEP, green = WPA2/WPA3), a toggle to hide/reveal
  saved passwords, and one-click export.
- **CLI mode** - the same scan and rating logic, usable in scripts or over
  SSH/RDP with no GUI (`--no-gui`).
- **Export** - save results as CSV or JSON for record-keeping or further
  analysis.
- **Security rating engine** - classifies every profile as `STRONG`
  (WPA3), `GOOD` (WPA2), `WEAK` (WEP - crackable in minutes), or
  `INSECURE` (open network).
- **Graceful failure** - detects non-Windows platforms and unreadable
  profiles without crashing the whole scan.

## Sample output

The table view after a scan (sample data shown - rows are colour-coded
red/amber/green by security rating):

![WiFi Profile Auditor GUI](screenshots/gui_scan_results.png)

## How it works

The tool wraps the built-in Windows `netsh wlan` command line utility
(the same one that powers "Network & Internet Settings"), parses its
plain-text output into structured Python objects, and layers a rating
system, table UI, and exporters on top. No admin rights beyond what
`netsh` itself already requires, no external services, no data leaves
your machine.

## Project structure

```
wifi-profile-auditor/
├── src/
│   └── wifi_auditor/
│       ├── __init__.py
│       ├── __main__.py     # `python -m wifi_auditor`
│       ├── core.py         # netsh wrapper + parsing + WifiProfile model
│       ├── exporter.py     # CSV / JSON export
│       ├── cli.py          # argparse entry point
│       └── gui.py          # Tkinter table UI
├── tests/
│   └── test_core.py        # unit tests for parsing/rating logic
├── requirements.txt
├── setup.py
└── README.md
```

## Requirements

- Windows 10/11 (relies on `netsh`, which is Windows-only)
- Python 3.9+
- No third-party packages required to run (standard library only)

## Installation

```bash
git clone <your-repo-url>
cd wifi-profile-auditor
pip install -r requirements.txt   # only needed to run the test suite
```

## Usage

**GUI (default):**

```bash
python -m wifi_auditor
```

Click **Scan**, review the table, toggle **Reveal passwords** if needed,
and click **Export...** to save a CSV/JSON report.

**CLI:**

```bash
# Print a table of all saved profiles to the terminal
python -m wifi_auditor --no-gui

# Don't reveal saved passwords, just security ratings
python -m wifi_auditor --no-gui --hide-passwords

# Export results without printing (still prints a summary)
python -m wifi_auditor --no-gui --export report.csv
```

**As an installed command** (after `pip install -e .`):

```bash
wifi-auditor --no-gui --export report.json
```

## Running the tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Responsible use

This tool only reads WiFi profiles that are already saved **on the
machine you run it on** - it does not scan, attack, or capture
credentials from any other device or network. Only run it on computers
you own or are authorized to administer, and treat any exported
CSV/JSON report as sensitive (it contains plaintext WiFi passwords).

## Possible extensions

- Signal-strength history logging over time
- A "rotate weak passwords" reminder/checklist
- Cross-platform support via `nmcli` (Linux) / `airport` (macOS)
