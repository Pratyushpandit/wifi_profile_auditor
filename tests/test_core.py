"""
Unit tests for the parsing / rating logic in wifi_auditor.core.

These tests don't touch the network or spawn netsh - they only test the
pure-Python parsing and classification logic so they run on any OS.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from wifi_auditor.core import WifiProfile, _parse_kv_block  # noqa: E402


def test_parse_kv_block_basic():
    text = "SSID                   : HomeNetwork\nSignal                 : 80%\n"
    parsed = _parse_kv_block(text)
    assert parsed["SSID"] == "HomeNetwork"
    assert parsed["Signal"] == "80%"


def test_parse_kv_block_ignores_lines_without_colon():
    text = "Not a key value line\nKey : Value\n"
    parsed = _parse_kv_block(text)
    assert parsed == {"Key": "Value"}


def test_open_network_is_flagged_insecure():
    profile = WifiProfile(ssid="Cafe", authentication="Open")
    assert profile.is_open is True
    assert profile.is_weak is True
    assert "INSECURE" in profile.security_rating


def test_wep_network_is_flagged_weak():
    profile = WifiProfile(ssid="OldRouter", authentication="WEP")
    assert profile.is_open is False
    assert profile.is_weak is True
    assert "WEAK" in profile.security_rating


def test_wpa2_network_is_rated_good():
    profile = WifiProfile(ssid="Home", authentication="WPA2-Personal")
    assert profile.is_weak is False
    assert profile.security_rating == "GOOD"


def test_wpa3_network_is_rated_strong():
    profile = WifiProfile(ssid="Office", authentication="WPA3-SAE")
    assert profile.security_rating == "STRONG"
