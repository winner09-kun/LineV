import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common import load_spec
from validate import normalize
from build_topology import build
from check_topology import audit


SPEC = {
    "name": "wireless-unit",
    "devices": [
        {"id": "WRT1", "type": "wireless_router",
         "wireless": {"ssid": "LabWifi", "lan": "192.168.1.2/26", "dhcp": False}},
        {"id": "LAP1", "type": "laptop", "ip": "192.168.1.10/26",
         "gateway": "192.168.1.1", "dns": "192.168.1.53",
         "wireless": {"ssid": "LabWifi"}},
    ],
    "links": [],
}


class WirelessTests(unittest.TestCase):
    def test_normalize_is_idempotent(self):
        once = normalize(SPEC)
        self.assertEqual(normalize(once), once)
        self.assertEqual(once["devices"][0]["model"], "Linksys-WRT300N")
        self.assertEqual(once["devices"][1]["model"], "Laptop-PT")
        self.assertFalse(once["devices"][0]["wireless"]["dhcp"])
        self.assertFalse(once["devices"][1]["wireless"]["dhcp"])

    def test_rejects_foreign_field_and_bad_ssid(self):
        bad = {"name": "bad", "devices": [{"id": "AP1", "type": "wireless_router",
                "wireless": {"ssid": "x" * 33, "lan": "10.0.0.1/24"}}], "links": []}
        with self.assertRaises(ValueError):
            normalize(bad)

    def test_build_applies_gui_fields_and_audit_clean(self):
        s, xml, configs = build(SPEC)
        root = ET.fromstring(xml)
        devs = {d.findtext("ENGINE/NAME"): d for d in root.findall("NETWORK/DEVICES/DEVICE")}
        wrt = devs["WRT1"]
        self.assertEqual(wrt.findtext("ENGINE/LAN_IP_ADDRESS"), "192.168.1.2")
        self.assertEqual(wrt.findtext("ENGINE/WIRELESS_SERVER/WIRELESS_COMMON/SSID"), "LabWifi")
        self.assertEqual(wrt.findtext("ENGINE/DHCP_SERVER/ENABLED"), "0")
        lap = devs["LAP1"]
        profile = lap.find("ENGINE/WIRELESS_CLIENT/CURRENT_PROFILE/WIRELESS_PROFILE")
        self.assertEqual(profile.findtext("SSID"), "LabWifi")
        self.assertEqual(profile.findtext("IP_ADDRESS"), "192.168.1.10")
        self.assertNotIn("WRT1", configs)
        self.assertNotIn("LAP1", configs)
        report = audit(s, xml, configs)
        self.assertEqual(report["errors"], [])


if __name__ == "__main__":
    unittest.main()
