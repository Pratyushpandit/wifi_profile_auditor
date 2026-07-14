"""
core.py
-------
Platform layer for the WiFi Profile Auditor.

Wraps the Windows `netsh wlan` command line tool and turns its plain-text
output into structured Python objects (`WifiProfile`) that the rest of the
application (CLI / GUI / exporters) can work with, instead of every caller
having to re-parse raw text.

Only Windows is supported because `netsh` is a Windows-only utility. On any
other OS, `list_profiles()` raises `UnsupportedPlatformError` so callers can
fail loudly instead of returning empty/garbage data.
"""

from __future__ import annotations

import platform
import subprocess
from dataclasses import dataclass, field
from typing import List, Optional


class UnsupportedPlatformError(RuntimeError):
    """Raised when running on a non-Windows OS, where netsh is unavailable."""


class NetshError(RuntimeError):
    """Raised when the underlying `netsh` command fails unexpectedly."""


# Security types considered weak/insecure for the purposes of the audit.
INSECURE_AUTH_TYPES = {"open", "wep", "wpa-personal", "wpa-enterprise"}


@dataclass
class WifiProfile:
    """A single saved WiFi profile with its security details."""

    ssid: str
    authentication: str = "Unknown"
    cipher: str = "Unknown"
    password: Optional[str] = None
    connected: bool = False
    signal: Optional[str] = None
    raw: str = field(default="", repr=False)

    @property
    def is_open(self) -> bool:
        return self.authentication.strip().lower() in ("open", "none")

    @property
    def is_weak(self) -> bool:
        auth = self.authentication.strip().lower()
        return self.is_open or auth in ("wep",)

    @property
    def security_rating(self) -> str:
        """Human readable rating used by the GUI/CLI to flag risky networks."""
        if self.is_open:
            return "INSECURE (Open network)"
        if self.is_weak:
            return "WEAK (WEP is broken, crackable in minutes)"
        auth = self.authentication.strip().lower()
        if "wpa3" in auth:
            return "STRONG"
        if "wpa2" in auth:
            return "GOOD"
        return "UNKNOWN"


def _ensure_windows() -> None:
    if platform.system() != "Windows":
        raise UnsupportedPlatformError(
            "wifi-profile-auditor relies on the Windows 'netsh' command and "
            "only works on Windows. Detected OS: " + platform.system()
        )


def _run_netsh(args: List[str]) -> str:
    try:
        result = subprocess.run(
            ["netsh"] + args,
            capture_output=True,
            text=True,
            timeout=15,
        )
    except FileNotFoundError as exc:
        raise NetshError("'netsh' executable was not found on this system.") from exc
    except subprocess.TimeoutExpired as exc:
        raise NetshError("'netsh' command timed out.") from exc

    if result.returncode != 0 and not result.stdout:
        raise NetshError(result.stderr.strip() or "Unknown netsh error")
    return result.stdout


def _parse_kv_block(text: str) -> dict:
    """Parse a `netsh` colon-delimited output block into a dict of key: value."""
    data = {}
    for line in text.splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        data[key.strip()] = value.strip()
    return data


def list_saved_ssids() -> List[str]:
    """Return the names of every WiFi profile saved on this machine."""
    _ensure_windows()
    output = _run_netsh(["wlan", "show", "profiles"])
    ssids = []
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("All User Profile"):
            ssid = line.split(":", 1)[1].strip()
            ssids.append(ssid)
    return ssids


def get_current_connection_ssid() -> Optional[str]:
    """Return the SSID currently connected to, or None if not connected."""
    _ensure_windows()
    output = _run_netsh(["wlan", "show", "interfaces"])
    info = _parse_kv_block(output)
    return info.get("SSID") or None


def get_profile_details(ssid: str, reveal_password: bool = True) -> WifiProfile:
    """Fetch security details (and optionally the saved password) for one SSID."""
    _ensure_windows()
    args = ["wlan", "show", "profile", ssid]
    if reveal_password:
        args += ["key=clear"]
    output = _run_netsh(args)
    info = _parse_kv_block(output)

    password = info.get("Key Content") if reveal_password else None
    auth = info.get("Authentication", "Unknown")
    cipher = info.get("Cipher", "Unknown")

    current_ssid = get_current_connection_ssid()

    return WifiProfile(
        ssid=ssid,
        authentication=auth,
        cipher=cipher,
        password=password,
        connected=(ssid == current_ssid),
        raw=output,
    )


def list_profiles(reveal_passwords: bool = True) -> List[WifiProfile]:
    """
    Return full details (security + password) for every saved WiFi profile.

    This is the main entry point used by both the CLI and the GUI.
    """
    _ensure_windows()
    profiles = []
    for ssid in list_saved_ssids():
        try:
            profiles.append(get_profile_details(ssid, reveal_password=reveal_passwords))
        except NetshError:
            # Skip a single broken profile rather than aborting the whole scan.
            profiles.append(WifiProfile(ssid=ssid, authentication="Error reading profile"))
    return profiles
