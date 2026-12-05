# Rekap Evaluasi Sesi 1 (Dashboard v1)

Sumber: ekspor Google Sheets "Hasil Kuesioner SUS - Dashboard Garda" dan
"Hasil Heuristic Evaluation - Dashboard Garda" (diunduh 5 Desember 2026).

## 1. System Usability Scale (SUS)

Rumus per responden: item ganjil (skor - 1), item genap (5 - skor), jumlahkan, kalikan 2,5.

| Ukuran | Nilai |
|---|---|
| Jumlah responden | 25 |
| Rata-rata | **65,6** |
| Median | 65,0 |
| Simpangan baku | 14,26 |
| Minimum - maksimum | 35,0 - 97,5 |
| Responden di bawah 68 | 14 dari 25 |

Interpretasi (Bangor, Kortum & Miller, 2008): di bawah rata-rata 68, kategori kata sifat "OK",
penerimaan "marginal". Artinya dashboard dapat dipakai, tetapi masih perlu perbaikan.

Skor per responden:

| Kode | Skor | Kode | Skor | Kode | Skor |
|---|---|---|---|---|---|
| R01 | 70,0 | R10 | 70,0 | R20 | 62,5 |
| R02 | 60,0 | R11 | 85,0 | R23 | 62,5 |
| R03 | 97,5 | R12 | 47,5 | R24 | 70,0 |
| R04 | 80,0 | R13 | 65,0 | R25 | 35,0 |
| R05 | 72,5 | R14 | 67,5 | R26 | 60,0 |
| R06 | 65,0 | R15 | 42,5 | R29 | 75,0 |
| R07 | 60,0 | R16 | 60,0 | R30 | 72,5 |
| R08 | 72,5 | R17 | 62,5 | | |
| R09 | 85,0 | R18 | 40,0 | | |

Catatan untuk bagian keterbatasan:
- 6 responden membuka dashboard lewat ponsel (R03, R16, R18, R23, R25, R30), padahal petunjuk meminta laptop atau PC.
- 2 responden hanya mengerjakan sebagian tugas (R18, R23).

## 2. Heuristic Evaluation

7 evaluator (E1-E7), semuanya mahasiswa bidang IT/SI/Data:
- 3 berpengalaman dalam proyek atau pekerjaan.
- 4 pernah sebatas tugas kuliah.

Nama evaluator tidak dicantumkan di laporan.

Temuan yang sama dari beberapa evaluator digabung menjadi satu masalah. Keparahan dihitung
rata-rata dari evaluator yang menemukan masalah itu (skala 0-4, Nielsen).

| No | Masalah | Heuristik | Ditemukan oleh | Rata-rata keparahan |
|---|---|---|---|---|
| M1 | Warna vendor pada grafik donat mirip satu sama lain dan sulit dibedakan | H4 | 1 evaluator | 4,0 |
| M2 | Hasil pencarian muncul jauh di bawah halaman, tanpa pemberitahuan, sehingga pencarian terkesan tidak bekerja | H1, H3, H7 | 3 evaluator | 3,0 |
| M3 | Tinggi kartu tidak sejajar, ada ruang kosong, teks mepet dengan tepi kartu, huruf kapital tidak konsisten | H4, H8 | 3 evaluator | 2,7 |
| M4 | Warna pada grafik batang tidak punya arti dan tidak ada keterangan | H6 | 2 evaluator | 2,5 |
| M5 | Setelah reset filter, pindah halaman tidak bisa dan refresh menampilkan error | H3 | 1 evaluator | 2,0 |
| M6 | Istilah (KEV, EOL, ATT&CK, dll.) hanya dijelaskan di halaman Panduan, sehingga pengguna harus bolak-balik | H2, H10 | 3 evaluator | 1,7 |
| M7 | Saat ganti filter halaman menjadi buram tanpa tanda loading yang jelas | H7 | 1 evaluator | 1,0 |
| M8 | Kalimat peringatan "pola yang terlihat belum tentu bisa dipercaya" membingungkan | H5, H9 | 1 evaluator | 1,0 |
| M9 | Label insight ("Apa yang terjadi") abu-abu, kecil, dan tanpa tanda tanya | H6 | 1 evaluator | 1,0 |
| M10 | Saat pindah halaman, posisi scroll tidak kembali ke atas | H1 | 1 evaluator | 1,0 |
| M11 | Tidak ada penjelasan singkat tentang isi dan tujuan dashboard | H1 | 1 evaluator | 1,0 |
| M12 | Kata "Dipakai" kurang jelas (misalnya "Dipakai ransomware?") | H2 | 1 evaluator | 1,0 |
| M13 | Ikon tanda seru berwarna biru sehingga kurang menonjol sebagai peringatan | H5 | 1 evaluator | 1,0 |
| M14 | Informasi terlalu padat dan tidak ada urutan kepentingan visual | H8 | 1 evaluator | 1,0 |
| M18 | Halaman Panduan kurang detail untuk orang awam | H10 | 1 evaluator | 1,0 |

Satu evaluator memberi nilai 0 pada semua heuristik (tidak menemukan masalah).

## 3. Masukan tambahan dari responden SUS

| Masukan | Responden | Terkait |
|---|---|---|
| Tugas "produk yang tidak didukung vendor" sulit karena tidak jelas produk mana yang tidak didukung | R01, R06 | baru (M15) |
| Istilah teknis sulit bagi orang awam, butuh tooltip di tiap istilah | R15, R18, R25 | M6 |
| Indikator filter di halaman terlihat seperti tombol padahal hanya teks | R15 | baru (M16) |
| Visualisasi membingungkan bagi orang awam | R12 | M14 |
| Tambahkan penjelasan dashboard ini tentang apa | R08 | M11 |
| Tinggi kartu yang sejajar tidak sama | R07 | M3 |
| Animasi terasa patah-patah | R06 | M7 |
| Klik batang dua kali seharusnya membatalkan pilihan, tanpa tombol "Hapus pilihan" | R05 | baru (M17) |

## 4. Masukan tambahan evaluator (disampaikan langsung)

| No | Masukan | Terkait |
|---|---|---|
| T1 | Kolom data menyatu saat file CSV unduhan dibuka di Excel | baru |
| T2 | Kolom pencarian di paling atas, jauh dari tabel hasil | M2 |
| T3 | Kalimat kecil di bawah angka kartu harus diawali huruf kapital | M3 |
| T4 | Teks terlalu mepet dengan tepi kartu | M3 |
| T5 | Ruang kosong antar kartu, tinggi kartu harus sejajar | M3 |
| T6 | "Celah terbaru" tidak menyebut rentang waktunya | baru |
| T7 | Warna vendor perlu lebih bervariasi | M1 |
| T8 | Jumlah vendor yang bisa dipilih perlu dibatasi | baru |
| T9 | Scroll terasa lambat | M7 |
| T10 | Angka tahun pada slider Periode menimpa label | baru |
| T11 | "Rata-rata 42 hari" di Ringkasan tidak konsisten dengan "median 21 hari" di Celah Keamanan | baru |

## 5. Masalah dan perbaikan pada dashboard v2

Kode v1 tetap di folder `dashboard/`, kode v2 di folder `dashboard_v2/`.

| Masalah | Perbaikan di v2 | Halaman |
|---|---|---|
| M1, T7 Warna vendor mirip | Grafik donat memakai 7 warna berbeda per vendor; keterangan warna ditambahkan di Panduan | Ringkasan, Panduan |
| M2, T2 Hasil pencarian jauh di bawah | Kolom pencarian dipindah ke dalam kartu tabel; muncul pesan "Hasil pencarian ...: N celah ditemukan" | Ringkasan, Celah Keamanan |
| M3, T3, T4, T5 Kartu tidak sejajar, teks mepet, huruf kecil | Kartu yang berdampingan dibuat sama tinggi, ruang dalam kartu diperlebar, kalimat kecil di bawah angka KPI otomatis diawali huruf kapital | Semua |
| M4 Warna grafik batang tanpa arti dan tanpa penjelasan | Grafik batang yang warnanya tidak bermakna dibuat satu warna; label berwarna (Risiko dan status ransomware di tabel) menampilkan penjelasan saat kursor diarahkan; panel Arti warna di Panduan | Semua |
| M5 Error setelah reset lalu pindah halaman | Diuji ulang (reset lalu buka 6 halaman), tidak ada error | Semua |
| M6 Istilah hanya di Panduan | Tanda **?** di setiap KPI dan judul penting (penjelasan muncul saat kursor diarahkan), ditambah "Kamus istilah" di sidebar | Semua |
| M7, T9 Loading tidak jelas, scroll lambat | Tanda memuat berupa roda berputar dan tulisan "Memuat data..." di atas layar; efek blur dan animasi berat dihapus sehingga scroll lebih ringan | Semua |
| M8 Kalimat peringatan membingungkan | Diganti: "Jumlah ini terlalu sedikit untuk menarik kesimpulan tentang tren, jadi baca grafik sebagai gambaran kasar saja ..." | Semua |
| M9 Label insight kecil dan abu-abu | Label lebih besar, warna gelap, dan bertanda tanya ("Apa yang terjadi?") | Semua |
| M10 Posisi scroll tidak kembali ke atas | Setiap pindah menu, halaman kembali ke paling atas | Semua |
| M11 Tidak ada penjelasan dashboard | Kartu pembuka di atas Ringkasan berisi pertanyaan yang dijawab dashboard, jawabannya dalam satu paragraf, dan sumber data; Panduan juga dibuka dengan penjelasan dashboard | Ringkasan, Panduan |
| M12 Kata "Dipakai" kurang jelas | Diganti "Digunakan ransomware"; status "Known/Unknown" menjadi "Ya (Known)/Belum diketahui" | Semua |
| M13 Tanda seru biru | Ikon peringatan (!) diubah menjadi merah dengan latar kotak kemerahan; arti warna merah ditambahkan di Panduan | Semua |
| M14 Informasi terlalu padat; visualisasi membingungkan bagi orang awam (R12, R18) | Setiap halaman dibuka dengan satu angka sorotan dan jawaban singkat atas pertanyaan halaman itu; judul setiap grafik langsung menyebut temuan utamanya (contoh: "Microsoft memimpin dengan 389 celah"); angka ditulis langsung di ujung batang dan titik grafik; label teknis diterjemahkan ke bahasa Indonesia | Semua |
| M18 Panduan kurang detail | Panduan dibuka dengan penjelasan dashboard, lalu cara memakai 5 langkah (teks langkahnya sama dengan panduan singkat di Ringkasan), panel "Pertanyaan umum" berisi 6 tanya jawab untuk hal yang tidak terjawab di halaman lain (letak daftar produk EOL, arti "Belum diketahui", alasan batas 5 vendor, alasan memakai median, arti tulisan "Memuat data", cara memakai di ponsel) yang terbuka seketika saat diklik, arti warna, asal setiap angka (rumus dan tabel sumber), dan glosarium 16 istilah. Tooltip **?**, Kamus istilah di sidebar, dan glosarium memakai satu sumber definisi yang sama sehingga kalimatnya konsisten | Panduan |
| M15 Tugas "produk tidak didukung" membingungkan (R01, R06) | Kartu pembuka halaman Produk & EOL langsung menjawab berapa celah ada di produk yang tidak didukung vendor dan menyebut produknya (contoh: Apache Log4j 2.12, 2 celah); judul panel diganti "Produk yang sudah tidak didukung vendor (EOL)" | Produk & EOL |
| M16 Filter terkesan ganda: kontrol di sidebar dan indikator di halaman yang tampak seperti tombol (R15) | Filter hanya ada di satu tempat, yaitu tombol periode dan "Filter lain" di bar atas halaman; label tombol langsung menunjukkan nilai filter yang aktif, dan baris indikator terpisah dihapus | Ringkasan s.d. Teknik Serangan |
| M17 Membatalkan pilihan grafik (R05) | Klik batang yang sama sekali lagi membatalkan pilihan (sudah diuji); petunjuk "Klik ... Klik lagi untuk membatalkan" ditulis di bawah judul setiap grafik yang bisa diklik, dan kursor berubah menjadi tangan di atas grafik tersebut; tombol "Hapus pilihan" tetap ada sebagai alternatif | Ringkasan, Celah Keamanan, Teknik Serangan |
| T1 CSV menyatu di Excel | Unduhan diganti format Excel (.xlsx), kolom terpisah | Celah Keamanan, Produk & EOL |
| T6 Rentang "Celah terbaru" | Pilihan kurun waktu 7 / 30 / 90 hari terakhir; judul dan subjudul menyebut tanggal awal-akhir dan jumlah celah (contoh: "30 hari terakhir, 09/09/2026 sampai 08/10/2026: 40 celah") | Ringkasan |
| T8 Batas pilihan vendor | Maksimal 5 vendor, dengan penghitung "N dari 5 vendor dipilih" dan pesan berbahasa Indonesia bila melebihi batas | Sidebar |
| T10 Slider menimpa label | Jarak label dan slider ditambah | Sidebar |
| T11 Rata-rata vs median | Semua halaman memakai median (21 hari); definisi KPI di Panduan diperbarui | Ringkasan, Celah Keamanan, Panduan |
| R25 Bingung bagian mana yang harus diklik tanpa instruksi | Panduan 3 langkah (Atur filter, Klik grafik, Pahami istilah) di bawah kartu pembuka Ringkasan; grafik yang bisa diklik diberi petunjuk di bawah judulnya dan kursor berubah menjadi tangan | Ringkasan |
| R06 Animasi terasa patah-patah | Animasi grafik bawaan yang tersendat dihapus; diganti transisi halus (kartu muncul perlahan, tombol dan kartu bergerak lembut saat disentuh, tampilan lama meredup halus saat data dimuat) | Semua |
| T12 Sudut kotak filter "Digunakan ransomware?" tidak sama | Ketiga pilihan dibuat berbentuk kapsul yang sama, pilihan aktif berwarna navy | Sidebar |
| T13 Judul kartu KPI patah menjadi 3 baris | Label "Risiko" dipindah ke samping angka sehingga judul kartu maksimal 2 baris | Semua |

Perbaikan tambahan dari peneliti saat merapikan v2:

| Masalah | Perbaikan di v2 | Halaman |
|---|---|---|
| Kotak konten menempel ke sidebar, ruang kanan kosong | Kotak konten diletakkan di tengah dengan jarak kiri dan kanan sama; penunjuk lokasi halaman di kiri atas | Semua |
| Huruf terlalu kecil dan memakai font bawaan | Ukuran dasar huruf dinaikkan, font Inter untuk teks dan Manrope untuk judul serta angka | Semua |
| Huruf bawah (misalnya "g") pada judul halaman terpotong | Tinggi baris judul diperbaiki | Semua |
| Panel berdampingan menyisakan ruang kosong di bawah | Tinggi grafik disesuaikan; Ringkasan ditambah panel "Vendor terbanyak" pada kurun celah terbaru; Kualitas Data dan Panduan ditata ulang | Semua |
| Kotak jawaban EOL berada di bawah grafik | Digantikan kartu pembuka di paling atas halaman | Produk & EOL |
| Garis grafik dihaluskan sehingga lekukannya melewati titik data asli | Garis dibuat lurus antar titik agar sesuai data | Ringkasan, Celah Keamanan |
| 6 responden membuka lewat ponsel | Sidebar tertutup otomatis di ponsel, tabel dapat digeser ke samping, ukuran judul menyesuaikan layar | Semua |
