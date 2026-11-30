# Cisco Packet Tracer builder

Paket skill dari PRD versi 0.1 untuk mengubah deskripsi jaringan melalui agent menjadi YAML, XML, dan `.pkt`. Paket ini menghasilkan lab LAN, VLAN/trunk, routing statis, OSPF, eBGP dasar melalui serial, DHCP router, serta wireless WRT300N/Laptop-PT berbasis SSID. **Status: kandidat MVP; pembukaan LAN/BGP terverifikasi pada PT 9.0.0 Windows; konektivitas dan asosiasi wireless belum.**

## Menjalankan

Perintah chat singkat sekarang tersedia: `/pkt help`, `/pkt lan`, `/pkt vlan`, `/pkt ospf`, `/pkt bgp`, `/pkt buat <deskripsi>`, `/pkt edit <spec> <perubahan>`, `/pkt build`, `/pkt validate`, `/pkt decode`, dan `/pkt encode`. Lihat [daftar perintah](COMMANDS.md). Ini protokol agent setelah skill dimuat, bukan menu slash native yang terpasang otomatis.

Untuk alur hemat token, gunakan `--preset lan|vlan|ospf|bgp --json-report` tanpa argumen spec. AI tidak perlu menulis ulang contoh atau membaca XML. Untuk kustomisasi, gunakan spec seperti biasa. Detail: [metode hemat token](TOKEN_EFFICIENCY.md).

Python 3.10 atau lebih baru dan instalasi Cisco Packet Tracer dengan folder contoh `saves/`. Pengguna cukup menjelaskan topologi ke agent; build pertama mencari instalasi PT dan menyiapkan struktur perangkat otomatis. Tidak perlu mencari atau memasukkan template secara manual. Codec dan parser YAML disertakan sehingga proses tidak memerlukan jaringan, compiler, atau pip. Parser memakai SafeLoader.

Struktur perangkat diekstrak dari contoh bawaan aplikasi ke `.cisco-pkt-cache/` di workspace, bukan diunduh atau disertakan dalam repository. Cache diverifikasi dengan SHA-256 sebelum dipakai kembali. Jika PT tidak ditemukan otomatis, agent dapat memakai `--pt-install "C:/Program Files/Cisco Packet Tracer 9.0.0"`. Instalasi tanpa contoh yang mencakup empat model MVP akan ditolak dengan pesan model yang kurang. Penyiapan pertama dibatasi 500 file/sekitar 120 detik (batas dicek antarfile); build berikutnya memakai cache. Windows diuji; deteksi `/opt/pt` dan path aplikasi macOS belum diuji.

Dari direktori yang memuat folder `cisco-pkt-builder`:

```sh
python cisco-pkt-builder/scripts/validate.py cisco-pkt-builder/examples/lan.yaml
python cisco-pkt-builder/scripts/build_topology.py cisco-pkt-builder/examples/lan.yaml --out hasil/lan
python cisco-pkt-builder/scripts/pkt_codec.py decode hasil/lan/lab-lan.pkt hasil/decoded.xml
python cisco-pkt-builder/scripts/pkt_codec.py encode hasil/decoded.xml hasil/rebuilt.pkt
python -m unittest discover -s cisco-pkt-builder/tests -v
```

Gunakan `--workspace PATH` untuk menentukan akar input/output selain direktori aktif. Path relatif dihitung dari akar tersebut. Input/output lab di luar akar ditolak. Bootstrap secara khusus membaca contoh dari direktori instalasi PT dan menulis cache di workspace; kode dibaca dari paket. Output lab lama tidak ditimpa. Tidak ada permintaan jaringan atau pembacaan folder lab pribadi/Downloads. Jangan unggah cache atau output lab tanpa meninjau isinya.

Output build: `.pkt`, XML, spesifikasi normalisasi `topology.json`, ringkasan perangkat/IP/link `summary.md`, dan `configs/<hostname>.txt`. Untuk fallback CLI, masuk `enable`, kemudian `configure terminal`, tempel konfigurasi, dan simpan dengan `copy running-config startup-config`. Baris `version` merupakan metadata running-config dan dapat diabaikan saat ditempel manual.

## Instalasi agent

### Persiapan bersama

1. Siapkan Python 3.10+ dan Cisco Packet Tracer dengan contoh bawaan pada mesin yang akan menjalankan agent. Cek `python --version`; jika perintah itu tidak tersedia, gunakan interpreter yang sesuai seperti `py -3` pada Windows atau `python3` pada Linux/macOS dalam seluruh perintah berikut.
2. Unduh `cisco-pkt-builder.zip` dari repository LineV menggunakan **Download raw file**, lalu ekstrak. Gunakan ZIP rilis atau checkout Git bersih; jangan menyalin cache/template lokal dari instalasi lama.
3. Buka folder proyek tempat Anda ingin menyimpan lab sebagai workspace agent. Buat direktori `.agents/skills` di dalam proyek tersebut.
4. Salin seluruh folder `cisco-pkt-builder` hasil ekstraksi ke `.agents/skills/`. Jangan menyalin hanya SKILL.md dan jangan membuat folder bersarang dua kali.

Struktur akhirnya:

```text
proyek-jaringan/
  .agents/skills/cisco-pkt-builder/
    SKILL.md
    COMMANDS.md
    agents/openai.yaml
    references/codex-gpt.md
    references/antigravity-gemini.md
    scripts/pkt.py
    scripts/bootstrap.py
    examples/
    vendor/
```

### Codex dengan GPT

1. Pasang di lokasi workspace di atas, lalu buka proyek tersebut di Codex. Gunakan model GPT yang tersedia di akun Anda; paket tidak mengganti model atau reasoning effort.
2. Mulai chat baru. Pilih skill melalui pemilih skill host, ketik `$cisco-pkt-builder` pada permukaan yang mendukungnya, atau sebutkan nama skill. Jika belum muncul, pastikan path benar dan mulai ulang Codex.
3. Kirim prompt:

   ```text
   Gunakan skill cisco-pkt-builder. /pkt mode codex-gpt
   /pkt lan
   ```

4. Agent membaca profil Codex, menjalankan script, lalu memberikan `.pkt` dan ringkasan IP. Izinkan akses file/terminal yang memang dibutuhkan melalui mekanisme host, tanpa mematikan sandbox.

Lokasi dan pemanggilan eksplisit mengikuti [OpenAI Build skills](https://learn.chatgpt.com/docs/build-skills), diperiksa 26 Oktober 2026. Metadata `agents/openai.yaml` menyediakan nama tampilan/prompt awal; tidak berisi API key atau pengaturan model.

### Antigravity dengan Gemini

1. Pasang di lokasi workspace yang sama, buka proyek di Antigravity, dan gunakan model Gemini yang tersedia di aplikasi/akun Anda.
2. Mulai chat baru. Pada IDE, periksa skill aktif melalui **Customizations** bila perlu. Pada App/CLI yang mendukung slash skill, nama skill ini dipanggil sebagai `/cisco-pkt-builder`; `/pkt` tetap protokol paket setelah skill dimuat.
3. Prompt yang dapat digunakan tanpa bergantung pada dropdown:

   ```text
   Gunakan skill cisco-pkt-builder. /pkt mode antigravity-gemini
   /pkt lan
   ```

4. Jika mode host meminta review rencana/terminal, ikuti alur itu. Agent memakai script yang sama dan memberikan file nyata, bukan hanya deskripsi topologi atau walkthrough.

Lokasi dan aktivasi mengikuti [Antigravity Agent skills](https://antigravity.google/docs/skills), diperiksa 26 Oktober 2026. Paket tidak mengubah konfigurasi Gemini, allowlist terminal, atau aturan workspace Anda.

### Pilihan pemasangan global

Untuk pemakaian di banyak proyek, salin folder hasil ekstraksi ke **salah satu** lokasi global berikut. Hindari memasang duplikat workspace/global dengan nama sama jika tidak diperlukan.

| Host | Lokasi global folder skill |
|---|---|
| Codex | `~/.agents/skills/cisco-pkt-builder/` |
| Antigravity App/IDE | `~/.gemini/config/skills/cisco-pkt-builder/` |
| Antigravity CLI | `~/.gemini/antigravity-cli/skills/cisco-pkt-builder/` |

`~` berarti folder pengguna; pada Windows biasanya `C:\Users\<nama>`. Antigravity versi lama dapat memakai lokasi legacy; utamakan lokasi workspace bersama jika ragu. Rujukan resmi ada pada masing-masing bagian di atas. Script tetap menerima `--workspace` proyek pengguna meski paket dipasang global.

### Tes setelah instalasi

Dari direktori `proyek-jaringan`, jalankan:

```sh
python .agents/skills/cisco-pkt-builder/scripts/pkt.py help
python .agents/skills/cisco-pkt-builder/scripts/pkt.py validate .agents/skills/cisco-pkt-builder/examples/lan.yaml --workspace .
python .agents/skills/cisco-pkt-builder/scripts/pkt.py lan --workspace .
```

Dua perintah pertama tidak membutuhkan Packet Tracer. Perintah terakhir menyiapkan cache otomatis dan menghasilkan JSON dengan path `.pkt`. Buka hasilnya di PT untuk memeriksa tampilan dan konfigurasi. Jika lokasi aplikasi tidak terdeteksi, tambahkan `--pt-install "C:/Program Files/Cisco Packet Tracer 9.0.0"` sesuai lokasi sebenarnya.

Skill tidak ditemukan: periksa path SKILL.md, mulai chat baru, lalu minta agent membaca file itu secara eksplisit. `/pkt` dicegat aplikasi: gunakan awalan `Gunakan skill cisco-pkt-builder:`. Python tidak ditemukan: pilih interpreter yang terpasang. Error izin: gunakan persetujuan host yang berlaku. Jangan meminta pengguna membuat template manual.

### Penyesuaian profil

| Profil | Panduan yang dimuat |
|---|---|
| `codex-gpt` | Aktivasi skill Codex, edit spec melalui tool file/patch, penanganan proses terminal dan batas sandbox |
| `antigravity-gemini` | Aktivasi Antigravity, penggunaan script tanpa membaca source besar, penyesuaian dengan review rencana/terminal dan artifact hasil |
| `auto` | Memilih dari host yang diketahui; jika tidak diketahui, memakai alur umum |

Pilih dengan `/pkt mode <profil>` di chat. Ini panduan untuk agent, bukan flag model/API pada Python. Hanya satu profil dibaca agar konteks tetap kecil. Generator/validator sama untuk semua profil, sehingga pilihan model tidak mengubah aturan validasi. Perbedaan perilaku antarversi model belum diuji secara empiris; tidak ada klaim satu keluarga model selalu lebih baik. Uji instalasi lengkap oleh pengguna pada kedua aplikasi masih diperlukan.

## Pemeriksaan otomatis tanpa membuka Packet Tracer

Setiap build menjalankan audit konfigurasi dan menyimpan `check-report.json`. Error audit menghentikan build sebelum menulis hasil. Untuk memeriksa ulang folder hasil yang sudah ada:

```text
/pkt check hasil/bgp-loader-fixed
```

```sh
python cisco-pkt-builder/scripts/pkt.py check hasil/bgp-loader-fixed --workspace .
```

Pemeriksa membaca `.pkt` aktual, `topology.json` dan `configs/*.txt`. XML samping tidak dipercaya sebagai keadaan file terbaru. Tidak ada kontrol mouse/keyboard, login, API key, jaringan atau proses Packet Tracer. Command `check` hanya membaca dan mengeluarkan laporan JSON ke stdout, disertai SHA-256 file. Folder harus berisi paket hasil generator; audit sembarang `.pkt` tanpa spec belum tersedia.

- Pemeriksaan: perangkat/kabel/power, hostname, IP/mask/gateway, interface `no shutdown`, subinterface `encapsulation dot1Q`, ASN/neighbor/network BGP, DCE dan clock hardware/CLI, serta kesamaan running/startup/fallback CLI.
- `passed_static`: pemeriksaan dalam cakupan lolos. `failed`: error ditemukan, exit code 2. `partial`: ada peringatan/fitur di luar cakupan; exit code 0 berarti audit selesai, bukan bukti simulasi sukses.
- Prediksi dua arah antarhost hanya untuk flat LAN dan eBGP langsung dengan AS unik. VLAN, subinterface 802.1Q, OSPF, static route, DHCP, AS berulang atau CLI asing menghasilkan `unknown` untuk jalur terkait, secara konservatif dapat mencakup seluruh lab. Parser ini bukan emulator IOS atau pemeriksa semua sintaks IOS.
- `predicted_reachable` tidak berarti ping sudah dijalankan. Bagian `runtime` selalu `not_tested` untuk pemeriksaan ini, walaupun ada laporan GUI terpisah. Tidak menyimpulkan konvergensi atau BGP Established. File yang disimpan ulang oleh PT dapat memiliki default CLI tambahan dan menghasilkan peringatan/perbedaan; tinjau sebelum mengubah konfigurasi.

## Skema input

Top-level: `name`, `devices`, `links`. Nama memakai huruf awal, lalu huruf/angka/underscore/hyphen, maksimum 63 karakter. Field asing ditolak agar fitur tidak hilang diam-diam. Input JSON juga didukung.

Perangkat memerlukan `id`, `type`; `model` dan `position: [x, y]` opsional. Model MVP: router `2911`, switch `2960` atau `2960-24TT`, pc `PC-PT`, server `Server-PT`, wireless router `Linksys-WRT300N`, laptop `Laptop-PT`. Koordinat 0–3800. Default posisi grid dengan jarak 220 × 200. Maksimum 100 perangkat.

- Router: `interfaces: {Gi0/0: 192.168.10.1/24}`. Port Gi0/0 sampai Gi0/2. Tambahkan `module: HWIC-2T` untuk Se0/0/0 dan Se0/0/1 pada slot 0 router 2911. Bootstrap mengambil modul dari sampel lokal jika diperlukan; jika tidak ditemukan, build berhenti dengan pesan yang jelas.
- Subinterface 802.1Q: `subinterfaces: {Gi0/1.10: 192.168.20.1/24, Gi0/1.20: {ip: 192.168.30.1/24, native: true}}`. Hanya router dan port Ethernet; nomor VLAN diambil dari angka setelah titik. Maksimum satu subinterface `native` per parent. Parent otomatis mendapat `no shutdown`. Ini routing antar-VLAN; port switch di sisi lain tetap harus trunk yang membawa VLAN terkait. Jalur antar-VLAN belum diprediksi oleh audit.
- PC/server: `ip: 192.168.10.10/24`, `gateway: 192.168.10.1`, dan `dns: 192.168.10.53` untuk resolver. Jika IP tidak ditentukan, NIC tidak diberi alamat; agent sebaiknya mengisi alamat sesuai kebutuhan pengguna. Server menerima `services: {http: true, https: true, dns: {srv.lab: 192.168.10.10}}`. HTTP/HTTPS aktif secara default; DNS hanya aktif bila record A diisi. Layanan lain tidak diwarisi dari template donor.
- Switch: `vlans: {10: DATA}` dan `ports: {Fa0/1: {mode: access, vlan: 10}}`. Port Fa0/1–Fa0/24 serta Gi0/1–Gi0/2. Trunk memakai `{mode: trunk, allowed_vlans: [10, 20], native_vlan: 1}`. VLAN selain 1 harus didefinisikan. Trunk hanya membawa VLAN yang disebut.
- Link ringkas: `[R1:Gi0/0, SW1:Gi0/1]`; bentuk lengkap: `{from: R1:Gi0/0, to: SW1:Gi0/1, cable: straight}`. Kabel otomatis cross untuk switch–switch atau pasangan endpoint non-switch, straight untuk switch–endpoint. Nama port panjang juga diterima.

Konfigurasi router opsional:

```yaml
config:
  ospf:
    process: 1
    area: 0
    networks: [10.0.12.0/30, 192.168.10.0/24]
  static_routes:
    - {network: 0.0.0.0/0, next_hop: 10.0.12.2}
  dhcp:
    - name: LAN
      network: 192.168.10.0/24
      gateway: 192.168.10.1
      dns: 192.168.10.53
      excluded: [192.168.10.2, 192.168.10.3]
```

OSPF mengonversi CIDR menjadi wildcard mask. Next hop statis harus berada di subnet interface router. DHCP MVP hanya pool lokal dengan gateway pada interface router; gateway dan seluruh alamat statis dalam spec otomatis dikecualikan. `excluded` berisi alamat individual, bukan rentang. Klien DHCP harus diaktifkan manual di PT; tidak ada DHCP relay otomatis.

Contoh subinterface 802.1Q pada router:

```yaml
- id: R1
  type: router
  interfaces: {Gi0/0: 10.0.0.1/30}
  subinterfaces:
    Gi0/1.10: 192.168.10.1/24
    Gi0/1.20: {ip: 192.168.20.1/24, native: true}
```

Build menghasilkan `encapsulation dot1Q 10`/`20` sebelum `ip address`, menambahkan `native` bila diminta, dan `no shutdown` pada parent. Audit memeriksa IP, VLAN, flag native dan shutdown; kesalahan menghasilkan status `failed`. Status jalur tetap `unknown` karena forwarding antar-VLAN tidak disimulasikan.

Contoh server dengan layanan eksplisit:

```yaml
- id: SRV1
  type: server
  ip: 192.168.20.11/24
  gateway: 192.168.20.1
  dns: 192.168.20.11
  services:
    http: true
    https: true
    dns:
      srv1.lab: 192.168.20.11
      intranet.lab: 192.168.20.12
```

Build menyalakan `HTTP_SERVER`/`HTTPS_SERVER`, menulis record `A-REC` ke `NAMESERVER-DATABASE`, dan mengisi DNS resolver pada NIC host. PC dapat membuka `http://192.168.20.11` atau `http://srv1.lab` bila rutenya tersedia. Audit memeriksa status HTTP/HTTPS/DNS dan record A; DNS TTL memakai 86400. Pengaktifan layanan diverifikasi pada XML dan audit, bukan dengan membuka browser di PT; uji GUI tetap diperlukan. Layanan email/FTP/TFTP/AAA dan record CNAME/AAAA/NS/SOA belum didukung.

Contoh WRT300N sebagai access point (kabel ke port `Ethernet 1`, klien berasosiasi lewat SSID), dan laptop klien statis:

```yaml
- id: AP1
  type: wireless_router
  wireless:
    ssid: LabWifi
    lan: 192.168.1.2/26
    dhcp: false
    channel: 6
- id: LAP1
  type: laptop
  ip: 192.168.1.10/26
  gateway: 192.168.1.1
  dns: 192.168.1.53
  wireless: {ssid: LabWifi, channel: 6, dhcp: false}
```

`wireless.lan` menetapkan `LAN_IP_ADDRESS`/mask; `wireless.internet` + `wireless.gateway` menetapkan sisi WAN statis bila WRT dipakai sebagai router, bukan AP. Port WRT yang tersedia: `Internet`, `Ethernet 1`–`Ethernet 4`. Klien wireless tidak memakai entri `links`; Packet Tracer mengasosiasikannya saat runtime berdasarkan SSID. Audit tidak memprediksi jalur wireless dan build tidak membuktikan asosiasi/GUI.

## Contoh

### eBGP dan serial

Jalankan `/pkt bgp` atau `python cisco-pkt-builder/scripts/pkt.py bgp`. Preset mengikuti diagram tiga AS: 100/200/300, LAN 192.168.10.0/24, 192.168.20.0/24, 192.168.30.0/24, transit 10.10.10.0/30 dan 20.20.20.0/30. Ada 3 router, 3 switch, 7 PC dan 12 link. Router 2911 + HWIC-2T menggantikan Router-PT pada gambar; nama port berbeda. IP PC mulai .10 dan gateway .1 merupakan asumsi desain; posisi mengikuti pengelompokan gambar, tanpa ellipse berwarna.

```yaml
# Pada device router dengan module: HWIC-2T dan interfaces yang sesuai:
config:
  bgp:
    asn: 100
    networks: [192.168.10.0/24]
    neighbors: [{ip: 10.10.10.2, remote_as: 200}]
# Di links:
# - {from: 'R1:Se0/0/0', to: 'R2:Se0/0/0', cable: serial, dce: from, clock_rate: 64000}
```

eBGP terbatas pada IPv4, ASN 1–65535, neighbor yang terhubung langsung melalui link dalam spec, pasangan ASN/neighbor timbal balik, dan network yang persis sama dengan subnet interface lokal. iBGP, multihop, redistribution dan policy/route-map belum tersedia. DCE dipilih dengan `from` atau `to` (default `from`); clock rate 64000 (default), 128000 atau 2000000. Port serial wajib di kedua ujung; clock juga disimpan di running/startup config dan CLI fallback. Contoh lengkap: [bgp.yaml](examples/bgp.yaml).

Sintaks CLI mengikuti [Cisco BGP Configuration Guide](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_bgp/configuration/15-mt/irg-15-mt-book/irg-basic-net.html). Referensi IOS tidak membuktikan penerapan di Packet Tracer. Setelah membuka file, periksa `show ip interface brief`, `show ip bgp summary`, `show ip route`, lalu ping antar-PC. Status Established, route BGP dan ping tetap **belum diuji** sampai ada bukti aplikasi.

### Preset lain

- `examples/lan.yaml`: 1 router, 1 switch, 2 PC, satu subnet.
- `examples/vlan.yaml`: 2 switch, VLAN 10/20, trunk, 3 PC dan 1 server. VLAN berbeda terisolasi; tidak ada routing antar-VLAN. Server dipakai sebagai endpoint IP dengan HTTP/HTTPS aktif; DNS opsional lewat `services`.
- `examples/ospf.yaml`: 2 router, 2 switch, 4 PC, dua LAN dan transit /30.

Repository menyediakan empat spesifikasi YAML. File `.pkt` dibuat lokal saat build; XML, cache dan contoh biner tidak didistribusikan dalam paket publik.

## Klarifikasi kebutuhan topologi

Untuk permintaan seperti "buat jaringan kantor", skill menanyakan bagian yang belum
jelas: jumlah perangkat/divisi, siapa perlu saling terhubung, serta IP/protokol atau
aturan tugas yang wajib. Pertanyaan dibatasi maksimal tiga per giliran dan jawaban
sebelumnya dipakai kembali. Setelah jelas, agent merangkum desain, menyimpan brief
untuk topologi khusus, dan mencocokkan spec/hasil dengan kebutuhan tersebut.

Preset eksplisit atau deskripsi lengkap tidak memerlukan wawancara tambahan.
"Atur aja" mengizinkan agent memilih default sambil menyatakan asumsi. Ini
[alur kerja percakapan](references/requirements.md), bukan jaminan pemahaman sempurna
atau parser kebutuhan otomatis pada CLI Python.

## Analisis file .pkt pengguna

Gunakan `/pkt analisa "jaringan.pkt"` (alias `/pkt analyze`) untuk mencari kemungkinan
kesalahan IP/mask, gateway, IP ganda, interface shutdown, kabel, subnet link dan ASN BGP.
Tidak membutuhkan spec hasil generator, instalasi PT atau kontrol desktop. File asli
tidak diubah; laporan menyertakan bukti dan saran. Detail penggunaan CLI serta batas
pemeriksaan ada di [panduan analisis](references/analysis.md).

Analisis tetap parsial: tanpa temuan tidak berarti jaringan pasti berfungsi.
Simulasi, routing runtime dan ping tetap belum diuji.

## Kompatibilitas dan batas penerimaan

Untuk memeriksa pemasangan ZIP tanpa cache/dependensi proyek lama, jalankan
[uji instalasi bersih](COMPATIBILITY.md). Laporan mencatat lingkungan dan hash ZIP;
dukungan komputer atau versi lain tidak disimpulkan dari keberhasilan uji lokal.

### Aturan anti-halusinasi

Kedua profil mengikuti aturan berbasis bukti di [SKILL.md](SKILL.md): memakai kemampuan generator yang tersedia, menyatakan asumsi, tidak mengarang file/hasil tool, dan memisahkan validasi struktur dari pengujian GUI, CLI dan ping. Dugaan penyebab bug harus diberi label; hasil pengujian file lama tidak otomatis berlaku setelah rebuild. Tahap tanpa bukti dilaporkan **belum diuji**. Aturan ini mengurangi risiko kesalahan, bukan menjamin AI selalu benar.

Jika hasil versi lama lambat pada **Opening file**, perbarui paket skill lalu build ulang dari spec atau preset ke folder hasil baru. Cache lama otomatis diperbarui untuk memakai referensi seed yang konsisten. Perbaikan 27 Oktober mempertahankan metadata loader SCRIPT_MODULE dan skenario simulasi default yang sebelumnya dikosongkan; file `.pkt` lama tidak berubah otomatis. Validasi struktur/codec tidak membuktikan kecepatan buka GUI. Lihat [bukti pengujian](ACCEPTANCE.md).

Bootstrap diuji memakai contoh bawaan instalasi **9.0.0**. Sampel dapat berasal dari versi PT lebih lama; versi sumber dicatat dalam manifest cache. Seed yang terpilih pada mesin pengujian bertag **7.2.0.0000**; angka ini bukan klaim kompatibilitas runtime. Pengujian GUI 27 Oktober berhasil membuka hasil LAN/BGP sampai dialog Opening file hilang tanpa crash. Penerapan seluruh CLI, sesi BGP Established dan ping belum diverifikasi. Jangan mengganti tag VERSION untuk memaksakan kompatibilitas. Runtime PT 7.x/8.x belum diuji.

Validasi mencakup XML well-formed, model/port, nama/ID, IP ganda, gateway, VLAN, link yatim, port ganda, field asing, integritas codec dan round-trip. Validasi ini tidak membuktikan konektivitas, route convergence, atau penerapan konfigurasi oleh PT. Lihat `ACCEPTANCE.md` untuk hasil terukur dan pekerjaan yang tersisa.

NAT, impor/modifikasi otomatis sembarang `.pkt`, IPv6, SVI pada switch, IoT/ASA, layanan server selain HTTP/HTTPS dan DNS A-record, dan `.pka` belum tersedia. Wireless dibatasi pada WRT300N + Laptop-PT (SSID/channel/DHCP dasar); WPA/WEP, RADIUS, dan verifikasi asosiasi runtime belum tersedia. Subinterface 802.1Q hanya untuk router 2911; SVI switch, NAT dan IPv6 tetap di luar cakupan. Untuk mengedit lab hasil skill, ubah YAML atau `topology.json`, lalu bangun ulang. Decode file lain dapat digunakan untuk inspeksi; encoder hanya menerima model MVP. Tidak ada fallback JavaScript yang diklaim bekerja tanpa uji API PT.

## Asal kode dan lisensi

Kode `pkt_core` dan `lab_api.py` berasal dari [packet-tracer-pkt-format](https://github.com/aacanadaa/packet-tracer-pkt-format), dipin ke commit `ce61cd619ccc34e593557b8e0820f671fdeb571d`. Tidak ada seed/template Cisco dalam distribusi publik. Struktur lokal berasal dari instalasi pengguna dan tetap tunduk pada ketentuan sumbernya; lisensi kode tidak memberi hak tambahan atas materi Cisco. Detail ada di `THIRD_PARTY.md`. Kode paket memakai GPL-3.0-or-later; PyYAML memakai MIT.
