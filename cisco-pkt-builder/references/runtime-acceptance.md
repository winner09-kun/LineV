# Pembuktian konektivitas di Packet Tracer

Checklist ini adalah prosedur pengujian, bukan hasil tes. Seluruh skenario berstatus **belum diuji** sampai bukti aplikasi dicatat. Audit `passed_static` dan `predicted_reachable` tidak mengubah status runtime.

## Identitas pengujian

Catat tanggal, penguji, OS, versi Packet Tracer, versi Python, commit sumber, spesifikasi yang digunakan, dan SHA-256 `.pkt` sebelum dibuka. Jika file disimpan kembali oleh PT, catat hash baru dan simpan terpisah. Bukti lama tidak berlaku otomatis pada hasil rebuild. Simpan artefak lokal; jangan unggah cache/template Cisco atau konfigurasi pribadi.

## Matriks minimum

| Skenario | Pemeriksaan | Kriteria lulus | Status |
| --- | --- | --- | --- |
| LAN | Interface, gateway, ping antar-PC dua arah | Interface relevan up/up; ping berulang setelah ARP berhasil di kedua arah | Belum diuji |
| VLAN | Ping host satu VLAN melewati trunk | VLAN dan allowed VLAN sesuai; ping dua arah berhasil | Belum diuji |
| Isolasi VLAN | Ping antar-VLAN pada preset tanpa routing | Tidak ada konektivitas antar-VLAN; kontrol positif satu VLAN tetap berhasil | Belum diuji |
| OSPF | Neighbor, route, ping antar-LAN | Adjacency yang diharapkan FULL, route OSPF tersedia, ping dua arah berhasil | Belum diuji |
| eBGP serial | Clock, interface, neighbor, route, ping antar-AS | Interface up/up, sesi Established, prefix remote tersedia dan ping dua arah berhasil | Belum diuji |
| Static route | Route next-hop melalui subinterface | Interface/subinterface aktif, route sesuai, ping target dan jalur balik berhasil | Belum diuji |
| DHCP | Aktifkan klien DHCP manual pada lab khusus | Lease, mask, gateway sesuai; alamat statis termasuk subinterface tidak diberikan | Belum diuji |
| DNS/HTTP | Resolusi A-record dan browser PC pada lab khusus | Nama mengarah ke IP yang diharapkan dan halaman HTTP dapat dibuka | Belum diuji |
| Kabel salah | Salinan lab dengan host di interface router yang salah | Ping gagal; diagnosis tidak menyatakan predicted_reachable untuk jalur salah | Belum diuji |

Skenario di luar empat preset memerlukan spec khusus beserta ekspektasinya. Jangan menganggap preset VLAN menyediakan routing antar-VLAN. Ubah hanya salinan lab untuk skenario negatif; jangan mengubah file asli pengguna.

## Bukti yang disimpan

1. Bangun ke folder baru, simpan `topology.json`, `check-report.json` dan identitas artefak.
2. Buka `.pkt`, catat apakah loading selesai dan apakah muncul peringatan.
3. Rekam `show ip interface brief`, `show ip route`, serta konfigurasi interface terkait.
4. Untuk switch rekam `show vlan brief` dan `show interfaces trunk`; untuk OSPF `show ip ospf neighbor`; untuk BGP `show ip bgp summary` dan `show ip bgp`.
5. Catat sumber, tujuan, perintah ping, percobaan awal, percobaan setelah ARP/konvergensi, dan hasil masing-masing arah. Jangan menghilangkan hasil gagal awal.
6. Untuk DHCP rekam konfigurasi IP klien serta `show ip dhcp binding` dan `show ip dhcp pool`. Untuk DNS/HTTP simpan bukti resolusi dan halaman yang benar-benar dibuka.
7. Simpan output CLI atau screenshot asli dengan path bukti. Jika perintah tidak didukung versi PT, catat batasnya; jangan mengarang output pengganti.

## Format catatan per skenario

- ID skenario dan hash artefak:
- Versi aplikasi/OS dan penguji:
- Ekspektasi:
- Langkah yang benar-benar dijalankan:
- Hasil observasi:
- Path bukti CLI/screenshot:
- Status: belum diuji / lulus / gagal / terhalang
- Batas pengujian atau penyimpangan dari spec:

Status lulus hanya berlaku pada skenario, versi, dan artefak yang diuji. Tes negatif lulus bila kegagalan yang diharapkan terbukti, bukan karena alat uji tidak berjalan.
