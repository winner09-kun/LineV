import copy
import json
import subprocess
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from common import load_spec, local_path, write_new
from validate import normalize, validate_xml
from build_topology import build, summary
from pkt_core import encode_bytes, decode_bytes
from pkt_core.errors import PacketTracerError

class BuilderTests(unittest.TestCase):
    def setUp(self):
        self.spec = load_spec(ROOT / "examples/lan.yaml")
        (ROOT.parent / "qa").mkdir(exist_ok=True)

    def test_three_examples_roundtrip(self):
        for name, count in (("lan", 4), ("vlan", 6), ("ospf", 8), ("bgp", 13)):
            with self.subTest(name=name):
                s, xml, _ = build(load_spec(ROOT / f"examples/{name}.yaml"))
                root = validate_xml(xml)
                self.assertEqual(len(root.findall("NETWORK/DEVICES/DEVICE")), count)
                self.assertEqual(len(root.findall("NETWORK/LINKS/LINK")), len(s["links"]))
                self.assertEqual(decode_bytes(encode_bytes(xml, "pkt"), "pkt").xml, xml)

    def test_deterministic(self):
        a, b = build(self.spec)[1], build(self.spec)[1]
        self.assertEqual(a, b)
        self.assertEqual(encode_bytes(a, "pkt"), encode_bytes(b, "pkt"))

    def test_bgp_serial_config_and_hardware(self):
        spec = load_spec(ROOT / "examples/bgp.yaml")
        s, xml, configs = build(spec)
        self.assertEqual(xml, build(s)[1])
        root = validate_xml(xml)
        devices = {d.findtext("ENGINE/SAVE_REF_ID"): d for d in root.findall("NETWORK/DEVICES/DEVICE")}
        self.assertIn("router bgp 200", configs["R2"])
        self.assertIn(" neighbor 10.10.10.1 remote-as 100", configs["R2"])
        self.assertIn(" network 192.168.30.0 mask 255.255.255.0", configs["R3"])
        serial_links = [l for l in root.findall("NETWORK/LINKS/LINK") if l.findtext("TYPE") == "eSerial"]
        self.assertEqual(len(serial_links), 2)
        for link in serial_links:
            c = link.find("CABLE")
            for side, port in zip(("FROM", "TO"), c.findall("PORT")):
                d = devices[c.findtext(side)]
                bays = [sl for sl in d.iter("SLOT") if sl.findtext("TYPE") == "eInterfaceCard"]
                self.assertEqual(bays[0].findtext("MODULE/MODEL"), "HWIC-2T")
                p = bays[0].findall("MODULE/PORT")[int(port.text[-1])]
                self.assertEqual(p.findtext("POWER"), "true")
                self.assertEqual(p.findtext("CLOCKRATE"), "64000" if c.findtext(side) == c.findtext("DCEDEV") else "0")
        for d in devices.values():
            name = d.findtext("ENGINE/NAME")
            if name in configs:
                running = [n.text for n in d.findall("ENGINE/RUNNINGCONFIG/LINE")]
                self.assertEqual(running, [n.text for n in d.findall("ENGINE/STARTUPCONFIG/LINE")])
                self.assertEqual("\n".join(running) + "\n", configs[name])
        self.assertIn(" clock rate 64000", configs["R1"])
        self.assertNotIn(" clock rate", configs["R3"])

    def test_bgp_invalid_peer_and_network(self):
        for field, value, message in (("asn", 0, "ASN"), ("networks", ["172.16.0.0/24"], "subnet interface"), ("neighbors", [{"ip": "10.10.10.9", "remote_as": 200}], "terhubung langsung"), ("neighbors", [{"ip": "10.10.10.2", "remote_as": 300}], "timbal balik")):
            with self.subTest(field=field, value=value):
                spec = load_spec(ROOT / "examples/bgp.yaml")
                spec["devices"][0]["config"]["bgp"][field] = value
                with self.assertRaisesRegex(ValueError, message):
                    normalize(spec)

    def test_serial_requires_module(self):
        spec = load_spec(ROOT / "examples/bgp.yaml")
        del spec["devices"][0]["module"]
        with self.assertRaisesRegex(ValueError, "port interface"):
            normalize(spec)

    def test_serial_clock_and_cable_rejected(self):
        for field, value in (("clock_rate", 123), ("dce", "R9"), ("cable", "straight")):
            spec = load_spec(ROOT / "examples/bgp.yaml")
            spec["links"][0][field] = value
            with self.assertRaises(ValueError):
                normalize(spec)

    def test_serial_dce_to_and_xml_rejection(self):
        spec = load_spec(ROOT / "examples/bgp.yaml")
        spec["links"][0]["dce"] = "to"
        root = ET.fromstring(build(spec)[1])
        cable = root.find("NETWORK/LINKS/LINK/CABLE")
        self.assertEqual(cable.findtext("DCEDEV"), cable.findtext("TO"))
        cable.find("DCEPORT").text = "Serial9/9/9"
        with self.assertRaisesRegex(ValueError, "DCE"):
            validate_xml(ET.tostring(root))

    def test_duplicate_device_memory_rejected(self):
        root = ET.fromstring(build(self.spec)[1])
        devices = root.findall("NETWORK/DEVICES/DEVICE")
        devices[-1].find("WORKSPACE/LOGICAL/MEM_ADDR").text = devices[-2].findtext("WORKSPACE/LOGICAL/MEM_ADDR")
        with self.assertRaisesRegex(ValueError, "memori perangkat"):
            validate_xml(ET.tostring(root))

    def test_mismatched_cable_memory_rejected(self):
        root = ET.fromstring(build(self.spec)[1])
        root.find("NETWORK/LINKS/LINK/CABLE/FROM_DEVICE_MEM_ADDR").text = "1"
        with self.assertRaisesRegex(ValueError, "memori kabel"):
            validate_xml(ET.tostring(root))

    def test_seed_reference_schema_not_version(self):
        from bootstrap import compatible_seed
        root = ET.fromstring('<PACKETTRACER5><VERSION>7.1.0.0000</VERSION><NETWORK><DEVICES><DEVICE><ENGINE><SAVE_REF_ID>save-ref-id:1</SAVE_REF_ID></ENGINE></DEVICE></DEVICES><LINKS><LINK><CABLE><FROM>save-ref-id:1</FROM><TO>save-ref-id:1</TO></CABLE></LINK></LINKS></NETWORK></PACKETTRACER5>')
        self.assertTrue(compatible_seed(root))
        root.find("NETWORK/LINKS/LINK/CABLE/FROM").text = "0"
        self.assertFalse(compatible_seed(root))

    def test_clean_seed_preserves_physical_identity(self):
        from build_topology import clean_seed
        root = ET.fromstring('<PACKETTRACER5><PHYSICALWORKSPACE><UUID>keep</UUID><ENVIRONMENT><TIME_IN_SECONDS>50</TIME_IN_SECONDS><ENVIRONMENT_OPTIONS><VALUE>changed</VALUE></ENVIRONMENT_OPTIONS><KEYFRAMES><FRAME><TIME>0</TIME><ENVIRONMENT_OPTIONS><VALUE>initial</VALUE></ENVIRONMENT_OPTIONS></FRAME><FRAME><TIME>50</TIME></FRAME></KEYFRAMES></ENVIRONMENT></PHYSICALWORKSPACE></PACKETTRACER5>')
        clean_seed(root)
        self.assertEqual(root.findtext("PHYSICALWORKSPACE/UUID"), "keep")
        env = root.find("PHYSICALWORKSPACE/ENVIRONMENT")
        self.assertEqual(env.findtext("TIME_IN_SECONDS"), "0")
        self.assertEqual(len(env.find("KEYFRAMES")), 1)
        self.assertEqual(env.findtext("ENVIRONMENT_OPTIONS/VALUE"), "initial")

    def test_clean_seed_keeps_default_scenario_without_donor_pdus(self):
        from build_topology import clean_seed
        root = ET.fromstring('<PACKETTRACER5><SCENARIOSET><SCENARIO><NAME>Old scenario</NAME><PDU><SOURCE>old-device</SOURCE></PDU></SCENARIO></SCENARIOSET></PACKETTRACER5>')
        clean_seed(root)
        self.assertEqual(root.findtext("SCENARIOSET/SCENARIO/NAME"), "Scenario 0")
        self.assertEqual(len(root.findall("SCENARIOSET/SCENARIO")), 1)
        self.assertEqual(list(root.iter("PDU")), [])
        clean_seed(root)
        self.assertEqual(len(root.findall("SCENARIOSET/SCENARIO")), 1)

    def test_empty_scenario_rejected(self):
        root = ET.fromstring(build(self.spec)[1])
        root.find("SCENARIOSET").clear()
        with self.assertRaisesRegex(ValueError, "Skenario simulasi"):
            validate_xml(ET.tostring(root))

    def test_clean_seed_preserves_script_loader_record(self):
        from build_topology import clean_seed
        root = ET.fromstring('<PACKETTRACER5><SCRIPT_MODULE><PT_APP_META><LOADING>ON_STARTUP</LOADING><SAVING>NEVER</SAVING><INSTANCES>1</INSTANCES></PT_APP_META><SCRIPTS><SCRIPT_DATA_STORES /></SCRIPTS><INTERFACES /></SCRIPT_MODULE></PACKETTRACER5>')
        before = ET.tostring(root.find("SCRIPT_MODULE"))
        clean_seed(root)
        self.assertEqual(before, ET.tostring(root.find("SCRIPT_MODULE")))

    def test_empty_script_loader_rejected(self):
        root = ET.fromstring(build(self.spec)[1])
        root.find("SCRIPT_MODULE").clear()
        with self.assertRaisesRegex(ValueError, "SCRIPT_MODULE"):
            validate_xml(ET.tostring(root))

    def test_duplicate_ip(self):
        self.spec["devices"][3]["ip"] = self.spec["devices"][2]["ip"]
        with self.assertRaisesRegex(ValueError, "IP ganda"):
            normalize(self.spec)

    def test_duplicate_port_alias(self):
        self.spec["links"].append(["SW1:FastEthernet0/1", "PC2:Fa0"])
        with self.assertRaisesRegex(ValueError, "Port bentrok"):
            normalize(self.spec)

    def test_orphan(self):
        self.spec["links"][0][0] = "R9:Gi0/0"
        with self.assertRaisesRegex(ValueError, "Link yatim"):
            normalize(self.spec)

    def test_nonexistent_port(self):
        self.spec["links"][0][0] = "R1:Gi0/9"
        with self.assertRaisesRegex(ValueError, "Port tidak tersedia"):
            normalize(self.spec)

    def test_gateway(self):
        self.spec["devices"][2]["gateway"] = "10.0.0.1"
        with self.assertRaisesRegex(ValueError, "gateway"):
            normalize(self.spec)

    def test_unknown_feature(self):
        self.spec["devices"][0]["config"] = {"nat": {}}
        with self.assertRaisesRegex(ValueError, "tidak didukung"):
            normalize(self.spec)

    def test_cli_and_gateway(self):
        _, xml, configs = build(self.spec)
        self.assertIn(" ip address 192.168.10.1 255.255.255.0", configs["R1"])
        root = ET.fromstring(xml)
        pc = [d for d in root.findall("NETWORK/DEVICES/DEVICE") if d.findtext("ENGINE/NAME") == "PC1"][0]
        self.assertEqual(pc.findtext("ENGINE/GATEWAY"), "192.168.10.1")
        self.assertEqual(pc.findtext(".//PORT/IP"), "192.168.10.10")
        self.assertEqual(root.findall("COMMAND_LOGS/*"), [])

    def test_vlan_and_crossover(self):
        _, xml, configs = build(load_spec(ROOT / "examples/vlan.yaml"))
        self.assertIn(" switchport trunk allowed vlan 10,20", configs["SW1"])
        self.assertIn(b"eCrossOver", xml)

    def test_router_subinterface_8021q(self):
        spec = load_spec(ROOT / "examples/lan.yaml")
        r1 = next(d for d in spec["devices"] if d["id"] == "R1")
        r1["subinterfaces"] = {
            "Gi0/1.10": "192.168.20.1/24",
            "Gi0/1.20": {"ip": "192.168.30.1/24", "native": True},
        }
        s, xml, configs = build(spec)
        validate_xml(xml)
        self.assertIn("interface GigabitEthernet0/1\n no shutdown\n exit", configs["R1"])
        self.assertIn("interface GigabitEthernet0/1.10\n encapsulation dot1Q 10\n"
                      " ip address 192.168.20.1 255.255.255.0\n no shutdown\n exit", configs["R1"])
        self.assertIn(" encapsulation dot1Q 20 native", configs["R1"])
        self.assertEqual(s["devices"][0]["subinterfaces"]["GigabitEthernet0/1.10"],
                         {"ip": "192.168.20.1/24", "vlan": 10, "native": False})
        self.assertIn("## Subinterface 802.1Q", summary(s))

    def test_subinterface_validation(self):
        def router_spec(subs):
            spec = load_spec(ROOT / "examples/lan.yaml")
            spec["devices"][0]["subinterfaces"] = subs
            return spec

        with self.assertRaisesRegex(ValueError, "hanya untuk router"):
            spec = load_spec(ROOT / "examples/lan.yaml")
            spec["devices"][2]["subinterfaces"] = {"Fa0.10": "192.168.20.1/24"}
            normalize(spec)
        with self.assertRaisesRegex(ValueError, "VLAN subinterface"):
            normalize(router_spec({"Gi0/1.5000": "192.168.20.1/24"}))
        with self.assertRaisesRegex(ValueError, "parent subinterface"):
            normalize(router_spec({"Gi0/9.10": "192.168.20.1/24"}))
        with self.assertRaisesRegex(ValueError, "port Ethernet"):
            normalize(router_spec({"Se0/0/0.10": "192.168.20.1/24"}))
        with self.assertRaisesRegex(ValueError, "satu subinterface native"):
            normalize(router_spec({
                "Gi0/1.10": {"ip": "192.168.20.1/24", "native": True},
                "Gi0/1.20": {"ip": "192.168.30.1/24", "native": True}}))
        with self.assertRaisesRegex(ValueError, "IP ganda"):
            normalize(router_spec({"Gi0/1.10": "192.168.10.1/24"}))
        with self.assertRaisesRegex(ValueError, "tidak cocok"):
            normalize(router_spec({"Gi0/1.10": {"ip": "192.168.20.1/24", "vlan": 20}}))
        normalized = normalize(router_spec({"Gi0/1.10": {"ip": "192.168.20.1/24", "vlan": 10}}))
        self.assertEqual(normalize(normalized), normalized)

    def test_server_services_default_and_custom(self):
        s, xml, _ = build(load_spec(ROOT / "examples/vlan.yaml"))
        root = validate_xml(xml)
        server = next(d for d in root.findall("NETWORK/DEVICES/DEVICE")
                      if d.findtext("ENGINE/NAME") == "SRV1")
        self.assertEqual(server.findtext("ENGINE/HTTP_SERVER/ENABLED"), "1")
        self.assertEqual(server.findtext("ENGINE/HTTPS_SERVER/HTTPSENABLED"), "1")
        self.assertEqual(server.findtext("ENGINE/DNS_SERVER/ENABLED"), "0")
        self.assertEqual(list(server.findall("ENGINE/DNS_SERVER/NAMESERVER-DATABASE/RESOURCE-RECORD")), [])

        spec = load_spec(ROOT / "examples/vlan.yaml")
        srv = next(d for d in spec["devices"] if d["type"] == "server")
        srv["services"] = {"http": False, "https": False,
                           "dns": {"srv1.lab": "192.168.20.11", "intranet.lab": "192.168.20.12"}}
        next(d for d in spec["devices"] if d["id"] == "PC2")["dns"] = "192.168.20.11"
        s, xml, _ = build(spec)
        root = validate_xml(xml)
        server = next(d for d in root.findall("NETWORK/DEVICES/DEVICE")
                      if d.findtext("ENGINE/NAME") == "SRV1")
        pc = next(d for d in root.findall("NETWORK/DEVICES/DEVICE")
                  if d.findtext("ENGINE/NAME") == "PC2")
        self.assertEqual(server.findtext("ENGINE/HTTP_SERVER/ENABLED"), "0")
        self.assertEqual(server.findtext("ENGINE/HTTPS_SERVER/HTTPSENABLED"), "0")
        self.assertEqual(server.findtext("ENGINE/DNS_SERVER/ENABLED"), "1")
        records = {r.findtext("NAME"): r.findtext("IPADDRESS")
                   for r in server.findall("ENGINE/DNS_SERVER/NAMESERVER-DATABASE/RESOURCE-RECORD")}
        self.assertEqual(records, {"srv1.lab": "192.168.20.11", "intranet.lab": "192.168.20.12"})
        self.assertTrue(all(r.findtext("TYPE") == "A-REC" for r in
                            server.findall("ENGINE/DNS_SERVER/NAMESERVER-DATABASE/RESOURCE-RECORD")))
        port = pc.find(".//PORT")
        self.assertEqual(port.findtext("PORT_DNS"), "192.168.20.11")
        self.assertEqual(pc.findtext("ENGINE/DNS_CLIENT/SERVER_IP"), "192.168.20.11")
        self.assertIn("| SRV1 | tidak | tidak | 2 |", summary(s))
        self.assertEqual(normalize(normalize(spec)), normalize(spec))

    def test_server_services_validation(self):
        def server_spec(services=None, dns=None):
            spec = load_spec(ROOT / "examples/vlan.yaml")
            srv = next(d for d in spec["devices"] if d["type"] == "server")
            if services is not None:
                srv["services"] = services
            if dns is not None:
                srv["dns"] = dns
            return spec

        with self.assertRaisesRegex(ValueError, "hanya untuk server"):
            spec = load_spec(ROOT / "examples/vlan.yaml")
            spec["devices"][0]["services"] = {}
            normalize(spec)
        with self.assertRaisesRegex(ValueError, "http harus boolean"):
            normalize(server_spec({"http": "yes"}))
        with self.assertRaisesRegex(ValueError, "nama DNS"):
            normalize(server_spec({"dns": {"bad name": "192.168.20.11"}}))
        with self.assertRaisesRegex(ValueError, "IP record"):
            normalize(server_spec({"dns": {"srv1.lab": "999.1.1.1"}}))
        with self.assertRaisesRegex(ValueError, "dns memerlukan ip"):
            spec = load_spec(ROOT / "examples/vlan.yaml")
            del spec["devices"][2]["ip"]
            spec["devices"][2]["dns"] = "192.168.20.11"
            normalize(spec)
        with self.assertRaisesRegex(ValueError, "dns hanya untuk"):
            spec = load_spec(ROOT / "examples/lan.yaml")
            spec["devices"][0]["dns"] = "192.168.10.53"
            normalize(spec)

    def test_ospf_wildcards(self):
        _, _, configs = build(load_spec(ROOT / "examples/ospf.yaml"))
        self.assertIn(" network 10.0.12.0 0.0.0.3 area 0", configs["R1"])

    def test_static_route_via_subinterface(self):
        for sub in ("192.168.20.1/24", {"ip": "192.168.20.1/24", "native": True}):
            with self.subTest(sub=sub):
                spec = {"name": "route", "devices": [{"id": "R1", "type": "router",
                    "subinterfaces": {"Gi0/1.10": sub},
                    "config": {"static_routes": [{"network": "0.0.0.0/0",
                                                  "next_hop": "192.168.20.2"}]}}]}
                normalized, xml, configs = build(spec)
                self.assertIn("ip route 0.0.0.0 0.0.0.0 192.168.20.2", configs["R1"])
                self.assertEqual(build(normalized)[1], xml)
                for hop in ("192.168.20.1", "192.168.30.2"):
                    spec["devices"][0]["config"]["static_routes"][0]["next_hop"] = hop
                    with self.assertRaisesRegex(ValueError, "next hop tidak terhubung langsung"):
                        normalize(spec)

    def test_dhcp_excludes_static_subinterface_addresses(self):
        self.spec["devices"][0]["config"] = {"dhcp": [{
            "name": "LAN", "network": "192.168.10.0/24", "gateway": "192.168.10.1",
            "excluded": ["192.168.10.20", "192.168.10.100"]}]}
        self.spec["devices"].append({"id": "R2", "type": "router", "subinterfaces": {
            "Gi0/1.10": "192.168.10.20/24",
            "Gi0/1.20": {"ip": "192.168.10.30/24", "native": True},
            "Gi0/1.30": "192.168.30.1/24"}})
        _, _, configs = build(self.spec)
        excluded = [line for line in configs["R1"].splitlines()
                    if line.startswith("ip dhcp excluded-address ")]
        self.assertEqual(excluded, [f"ip dhcp excluded-address 192.168.10.{host}"
                                   for host in (1, 10, 11, 20, 30, 100)])

    def test_static_and_dhcp(self):
        self.spec["devices"][0]["config"] = {
            "static_routes": [{"network": "0.0.0.0/0", "next_hop": "192.168.10.254"}],
            "dhcp": [{"name": "LAN", "network": "192.168.10.0/24", "gateway": "192.168.10.1"}]}
        _, _, configs = build(self.spec)
        self.assertIn("ip route 0.0.0.0 0.0.0.0 192.168.10.254", configs["R1"])
        self.assertIn("ip dhcp excluded-address 192.168.10.10", configs["R1"])
        self.assertIn("ip dhcp excluded-address 192.168.10.1\n", configs["R1"])

    def test_tamper(self):
        pkt = bytearray(encode_bytes(build(self.spec)[1], "pkt"))
        pkt[len(pkt)//2] ^= 1
        with self.assertRaises(PacketTracerError):
            decode_bytes(bytes(pkt), "pkt")

    def test_xml_duplicate_ip(self):
        xml = build(self.spec)[1].replace(b"192.168.10.11", b"192.168.10.10")
        with self.assertRaisesRegex(ValueError, "IP XML ganda"):
            validate_xml(xml)

    def test_paths_and_no_overwrite(self):
        with tempfile.TemporaryDirectory(dir=ROOT.parent / "qa") as tmp:
            with self.assertRaisesRegex(ValueError, "di luar"):
                local_path("../escape.pkt", tmp)
            f = local_path("ok.pkt", tmp)
            write_new(f, b"original")
            with self.assertRaises(FileExistsError):
                write_new(f, b"replaced")
            self.assertEqual(f.read_bytes(), b"original")

    def test_json_duplicate_keys_rejected(self):
        documents = (
            '{"name": "one", "name": "two"}',
            '{"devices": [{"interfaces": {"Gi0/0": "10.0.0.1/24", "Gi0/0": "10.0.1.1/24"}}]}',
            '{"devices": [{"config": {"dhcp": [{"name": "one", "name": "two"}]}}]}',
        )
        with tempfile.TemporaryDirectory(dir=ROOT.parent / "qa") as tmp:
            p = Path(tmp) / "spec.json"
            for document in documents:
                with self.subTest(document=document):
                    p.write_text(document, encoding="utf-8-sig")
                    with self.assertRaisesRegex(ValueError, "Kunci JSON ganda"):
                        load_spec(p)
            valid = {"devices": [{"id": "R1"}, {"id": "R2"}], "empty": {}}
            p.write_text(json.dumps(valid), encoding="utf-8-sig")
            self.assertEqual(load_spec(p), valid)

    def test_yaml_duplicate_key(self):
        with tempfile.TemporaryDirectory(dir=ROOT.parent / "qa") as tmp:
            p = Path(tmp) / "bad.yaml"
            p.write_text("name: one\nname: two\n")
            with self.assertRaisesRegex(ValueError, "Kunci YAML ganda"):
                load_spec(p)

    def test_preset_report_matches_spec(self):
        with tempfile.TemporaryDirectory(dir=ROOT.parent / "qa") as tmp:
            from bootstrap import prepare
            shutil.copytree(prepare(), Path(tmp) / ".cisco-pkt-cache")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/build_topology.py"),
                "--preset", "lan", "--workspace", tmp, "--out", "lab", "--json-report"],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual((report["devices"], report["links"]), (4, 3))
            self.assertEqual(report["pt_gui"], "not_tested")
            self.assertEqual(Path(report["pkt"]).read_bytes(), encode_bytes(build(self.spec)[1], "pkt"))
            self.assertTrue(Path(report["summary"]).is_file())

    def test_preset_and_spec_conflict(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/build_topology.py"),
            "spec.yaml", "--preset", "lan", "--out", "unused"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Pilih tepat satu", result.stderr)

    def test_normalized_spec_rebuild(self):
        self.assertEqual(build(self.spec)[1], build(normalize(self.spec))[1])

    def test_bootstrap_cache_integrity(self):
        from bootstrap import prepare, cached
        with tempfile.TemporaryDirectory(dir=ROOT.parent / "qa") as tmp:
            target = Path(tmp) / ".cisco-pkt-cache"
            shutil.copytree(prepare(), target)
            self.assertTrue(cached(target))
            (target / "2911.xml").write_bytes(b"corrupt")
            self.assertFalse(cached(target))

if __name__ == "__main__":
    unittest.main()
