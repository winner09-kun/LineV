# Graph Report - LineV  (2026-11-30)

## Corpus Check
- 25 files · ~28,731 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 2)

## Summary
- 315 nodes · 709 edges · 14 communities (13 shown, 1 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 114 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2b2cde77`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- check_topology.py
- BuilderTests
- verify_install.py
- normalize
- devices
- devices
- audit
- devices
- analyze_xml
- devices
- CommandTests
- interface
- devices
- make_pdf_specs.py

## God Nodes (most connected - your core abstractions)
1. `BuilderTests` - 42 edges
2. `build()` - 40 edges
3. `normalize()` - 39 edges
4. `load_spec()` - 33 edges
5. `validate_xml()` - 23 edges
6. `audit()` - 22 edges
7. `local_path()` - 19 edges
8. `prepare()` - 15 edges
9. `OfflineCheckTests` - 15 edges
10. `analyze_xml()` - 14 edges

## Surprising Connections (you probably didn't know these)
- `server_spec()` --calls--> `load_spec()`  [INFERRED]
  cisco-pkt-builder/tests/test_builder.py → cisco-pkt-builder/scripts/common.py
- `router_spec()` --calls--> `load_spec()`  [INFERRED]
  cisco-pkt-builder/tests/test_builder.py → cisco-pkt-builder/scripts/common.py
- `build()` --calls--> `compatible_seed()`  [EXTRACTED]
  cisco-pkt-builder/scripts/build_topology.py → cisco-pkt-builder/scripts/bootstrap.py
- `build()` --calls--> `prepare()`  [EXTRACTED]
  cisco-pkt-builder/scripts/build_topology.py → cisco-pkt-builder/scripts/bootstrap.py
- `build()` --calls--> `address()`  [EXTRACTED]
  cisco-pkt-builder/scripts/build_topology.py → cisco-pkt-builder/scripts/validate.py

## Import Cycles
- None detected.

## Communities (14 total, 1 thin omitted)

### Community 0 - "check_topology.py"
Cohesion: 0.16
Nodes (13): analyze_file(), main(), cached(), compatible_seed(), installation(), main(), prepare(), main() (+5 more)

### Community 1 - "BuilderTests"
Cohesion: 0.09
Nodes (8): build(), clean_seed(), summary(), load_spec(), validate_xml(), BuilderTests, server_spec(), router_spec()

### Community 2 - "verify_install.py"
Cohesion: 0.10
Nodes (11): main(), release_files(), command_args(), main(), next_output(), parser(), main(), run_checks() (+3 more)

### Community 3 - "normalize"
Cohesion: 0.09
Nodes (21): clean_model(), configure_services(), configure_wireless(), device_addresses(), ios_config(), set_text(), parse_cli(), predict_paths() (+13 more)

### Community 4 - "devices"
Cohesion: 0.08
Nodes (25): asn, neighbors, networks, bgp, devices, config, gateway, id (+17 more)

### Community 5 - "devices"
Cohesion: 0.10
Nodes (20): devices, id, ip, ports, position, type, vlans, mode (+12 more)

### Community 6 - "audit"
Cohesion: 0.17
Nodes (3): audit(), OfflineCheckTests, WirelessTests

### Community 7 - "devices"
Cohesion: 0.12
Nodes (16): ospf, devices, config, gateway, id, interfaces, ip, position (+8 more)

### Community 8 - "analyze_xml"
Cohesion: 0.25
Nodes (7): analyze_xml(), address(), finding(), port_name(), AnalyzeTests, with_subinterface(), fixture()

### Community 9 - "devices"
Cohesion: 0.18
Nodes (10): devices, gateway, id, interfaces, ip, position, type, Gi0/0 (+2 more)

### Community 11 - "interface"
Cohesion: 0.29
Nodes (6): interface, default_prompt, display_name, short_description, policy, allow_implicit_invocation

### Community 12 - "devices"
Cohesion: 0.12
Nodes (16): devices, gateway, id, interfaces, ip, position, type, wireless (+8 more)

### Community 13 - "make_pdf_specs.py"
Cohesion: 0.60
Nodes (4): host(), router(), scenario_a(), scenario_b()

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `normalize()` connect `normalize` to `check_topology.py`, `BuilderTests`, `verify_install.py`, `audit`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `build()` (e.g. with `.test_bgp_serial_config_and_hardware()` and `.test_cli_and_gateway()`) actually correct?**
  _`build()` has 26 INFERRED edges - model-reasoned connections that need verification._
- **Should `BuilderTests` be split into smaller, more focused modules?**
  _Cohesion score 0.09494949494949495 - nodes in this community are weakly interconnected._
- **Why does `load_spec()` connect `BuilderTests` to `check_topology.py`, `verify_install.py`, `normalize`, `audit`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `normalize()` (e.g. with `.test_bgp_invalid_peer_and_network()` and `.test_duplicate_ip()`) actually correct?**
  _`normalize()` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `verify_install.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09936575052854123 - nodes in this community are weakly interconnected._
- **Why does `build()` connect `BuilderTests` to `check_topology.py`, `normalize`, `audit`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._