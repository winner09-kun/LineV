"""Generate specs for the two PDF assessment scenarios (x = 1 by default)."""
import json
from pathlib import Path

X = 1  # ganti dengan nomor bangku bila berbeda
OUT = Path(__file__).resolve().parent
BASE = f"192.168.{X}"
SSID = "LabSurabaya"
DNS = f"{BASE}.98"


def router(rid, position, interfaces, serial=False, subinterfaces=None, ospf=None, bgp=None):
    d = {"id": rid, "type": "router", "position": list(position),
         "interfaces": interfaces}
    if serial:
        d["module"] = "HWIC-2T"
    if subinterfaces:
        d["subinterfaces"] = subinterfaces
    d["config"] = {"bgp": bgp} if bgp else ({"ospf": {"process": 1, "area": 0, "networks": ospf}} if ospf else {})
    return d


def host(hid, htype, ip, gateway, position, dns=None, ssid=None):
    d = {"id": hid, "type": htype, "position": list(position),
         "ip": ip, "gateway": gateway}
    if dns:
        d["dns"] = dns
    if ssid:
        d["wireless"] = {"ssid": ssid, "channel": 6, "dhcp": False}
    return d


def scenario_a():
    devices = [
        router("R_JKT", (220, 300), {"Gi0/0": f"{BASE}.97/29", "Se0/0/0": f"{BASE}.105/30"},
               serial=True, ospf=[f"{BASE}.96/29", f"{BASE}.104/30"]),
        router("R_YOG", (1050, 300),
               {"Se0/0/0": f"{BASE}.106/30", "Se0/0/1": f"{BASE}.109/30"},
               serial=True,
               subinterfaces={"Gi0/0.10": f"{BASE}.65/28", "Gi0/0.20": f"{BASE}.81/28"},
               ospf=[f"{BASE}.64/28", f"{BASE}.80/28", f"{BASE}.104/30", f"{BASE}.108/30"]),
        router("R_SBY", (2050, 300), {"Gi0/0": f"{BASE}.1/26", "Se0/0/0": f"{BASE}.110/30"},
               serial=True, ospf=[f"{BASE}.0/26", f"{BASE}.108/30"]),
        {"id": "SW_JKT", "type": "switch", "position": [220, 550],
         "vlans": {"1": "default"},
         "ports": {"Gi0/1": {"mode": "access", "vlan": 1},
                   "Fa0/1": {"mode": "access", "vlan": 1}}},
        {"id": "SW_YOG", "type": "switch", "position": [1050, 550],
         "vlans": {"10": "Yogyakarta_VLAN10", "20": "Yogyakarta_VLAN20"},
         "ports": {"Gi0/1": {"mode": "trunk", "allowed_vlans": [10, 20], "native_vlan": 1},
                   **{f"Fa0/{i}": {"mode": "access", "vlan": 10} for i in range(1, 11)},
                   **{f"Fa0/{i}": {"mode": "access", "vlan": 20} for i in range(11, 21)}}},
        host("SRV_JKT", "server", f"{BASE}.98/29", f"{BASE}.97", (220, 780), dns=DNS),
        {"id": "WRT_SBY", "type": "wireless_router", "position": [2050, 550],
         "wireless": {"ssid": SSID, "lan": f"{BASE}.2/26", "dhcp": False, "channel": 6}},
    ]
    devices[-2]["services"] = {"http": True, "https": True,
                               "dns": {"www.isp-id.net": DNS}}

    links = [
        {"from": "R_JKT:Gi0/0", "to": "SW_JKT:Gi0/1", "cable": "straight"},
        {"from": "SW_JKT:Fa0/1", "to": "SRV_JKT:FastEthernet0", "cable": "straight"},
        {"from": "R_YOG:Gi0/0", "to": "SW_YOG:Gi0/1", "cable": "straight"},
        {"from": "R_SBY:Gi0/0", "to": "WRT_SBY:Ethernet 1", "cable": "straight"},
        {"from": "R_JKT:Se0/0/0", "to": "R_YOG:Se0/0/0", "cable": "serial",
         "dce": "from", "clock_rate": 64000},
        {"from": "R_YOG:Se0/0/1", "to": "R_SBY:Se0/0/0", "cable": "serial",
         "dce": "from", "clock_rate": 64000},
    ]
    for i in range(10):
        pc = f"PC_Y10_{i + 1:02d}"
        devices.append(host(pc, "pc", f"{BASE}.{66 + i}/28", f"{BASE}.65",
                            (820 + (i % 2) * 220, 800 + (i // 2) * 150), dns=DNS))
        links.append({"from": "SW_YOG:Fa0/%d" % (i + 1), "to": f"{pc}:FastEthernet0",
                      "cable": "straight"})
    for i in range(10):
        pc = f"PC_Y20_{i + 1:02d}"
        devices.append(host(pc, "pc", f"{BASE}.{82 + i}/28", f"{BASE}.81",
                            (820 + (i % 2) * 220, 1400 + (i // 2) * 150), dns=DNS))
        links.append({"from": "SW_YOG:Fa0/%d" % (i + 11), "to": f"{pc}:FastEthernet0",
                      "cable": "straight"})
    for i in range(50):
        lap = f"LAP_SBY_{i + 1:02d}"
        devices.append(host(lap, "laptop", f"{BASE}.{3 + i}/26", f"{BASE}.1",
                            (1650 + (i % 10) * 130, 800 + (i // 10) * 160),
                            dns=DNS, ssid=SSID))
    return {"name": "skenario-a", "devices": devices, "links": links}


def scenario_b():
    devices = [
        router("R_JAKARTA", (300, 300),
               {"Gi0/0": "192.168.10.1/24", "Se0/0/0": "10.10.10.1/30"},
               serial=True,
               bgp={"asn": 100, "networks": ["192.168.10.0/24"],
                    "neighbors": [{"ip": "10.10.10.2", "remote_as": 200}]}),
        router("R_SAMPIT", (1300, 300),
               {"Gi0/0": "192.168.20.1/24", "Se0/0/0": "10.10.10.2/30"},
               serial=True,
               bgp={"asn": 200, "networks": ["192.168.20.0/24"],
                    "neighbors": [{"ip": "10.10.10.1", "remote_as": 100}]}),
        {"id": "SW_JAKARTA", "type": "switch", "position": [300, 550],
         "vlans": {"1": "default"},
         "ports": {"Gi0/1": {"mode": "access", "vlan": 1},
                   "Fa0/2": {"mode": "access", "vlan": 1}}},
        {"id": "SW_SAMPIT", "type": "switch", "position": [1300, 550],
         "vlans": {"1": "default"},
         "ports": {"Gi0/1": {"mode": "access", "vlan": 1},
                   "Fa0/2": {"mode": "access", "vlan": 1}}},
        host("PC0", "pc", "192.168.10.10/24", "192.168.10.1", (300, 780)),
        host("PC1", "pc", "192.168.20.10/24", "192.168.20.1", (1300, 780)),
    ]
    links = [
        {"from": "R_JAKARTA:Gi0/0", "to": "SW_JAKARTA:Gi0/1", "cable": "straight"},
        {"from": "SW_JAKARTA:Fa0/2", "to": "PC0:FastEthernet0", "cable": "straight"},
        {"from": "R_SAMPIT:Gi0/0", "to": "SW_SAMPIT:Gi0/1", "cable": "straight"},
        {"from": "SW_SAMPIT:Fa0/2", "to": "PC1:FastEthernet0", "cable": "straight"},
        {"from": "R_JAKARTA:Se0/0/0", "to": "R_SAMPIT:Se0/0/0", "cable": "serial",
         "dce": "from", "clock_rate": 64000},
    ]
    return {"name": "skenario-b", "devices": devices, "links": links}


for name, spec in (("skenario-a", scenario_a()), ("skenario-b", scenario_b())):
    (OUT / (name + ".json")).write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(name, len(spec["devices"]), "devices", len(spec["links"]), "links")
