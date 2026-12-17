#!/usr/bin/env python3
import subprocess
import time

IFACE = "wlan0"
CON_NAME = "pi-hotspot"
SSID = "Pi3-Network"
PASSWORD = "ChangeMe1234"  # At least 8 characters for WPA2
IP_CIDR = "192.168.1.1/24"


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, text=True, capture_output=True, check=check)


def configure_and_start_ap() -> None:
    """Configure NetworkManager hotspot at 192.168.1.1/24 and activate it."""
    run_cmd(["rfkill", "unblock", "wifi"], check=False)

    existing = run_cmd(["nmcli", "-t", "-f", "NAME", "connection", "show"], check=False)
    profiles = existing.stdout.splitlines() if existing.returncode == 0 else []

    nm_params = [
        "connection.autoconnect", "yes",
        "802-11-wireless.mode", "ap",
        "802-11-wireless-security.key-mgmt", "wpa-psk",
        "802-11-wireless-security.psk", PASSWORD,
        "ipv4.method", "shared",
        "ipv4.addresses", IP_CIDR,
        "ipv6.method", "ignore",
    ]

    if CON_NAME not in profiles:
        run_cmd([
            "nmcli", "connection", "add",
            "type", "wifi",
            "ifname", IFACE,
            "con-name", CON_NAME,
            "ssid", SSID,
            *nm_params,
        ])
    else:
        run_cmd([
            "nmcli", "connection", "modify", CON_NAME,
            *nm_params,
        ])

    for _ in range(5):
        res = run_cmd(["nmcli", "connection", "up", CON_NAME], check=False)
        if res.returncode == 0:
            break
        time.sleep(2)


if __name__ == "__main__":
    configure_and_start_ap()