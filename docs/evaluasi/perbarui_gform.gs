/**
 * Memperbarui dua Google Form yang sudah dibuat oleh buat_gform.gs (link form tetap sama):
 *   - Menambah pertanyaan persetujuan dan profil responden di halaman pertama.
 *   - Memperjelas petunjuk pengisian.
 * Aman dijalankan lebih dari sekali: pertanyaan yang sudah ada tidak dibuat ulang, hanya dipindahkan ke posisinya.
 *
 * Cara pakai: tempel di Apps Script, pilih fungsi perbaruiSemuaForm, lalu klik Jalankan.
 */

var DASHBOARD_URL = 'https://garda-cyber-risk.streamlit.app/';
var NAMA_FORM_SUS = 'Kuesioner SUS - Dashboard Cyber Risk Garda Aksara Siber';
var NAMA_FORM_HEUR = 'Heuristic Evaluation - Dashboard Cyber Risk Garda Aksara Siber';
var JUDUL_PERSETUJUAN = 'Apakah Anda berusia minimal 18 tahun dan bersedia mengisi evaluasi ini secara sukarela?';

var CATATAN_APP =
  'Jika dashboard menampilkan tombol untuk membangunkan aplikasi, klik tombol itu lalu tunggu sekitar 1 menit.';

function perbaruiSemuaForm() {
  perbaruiSUS_(cariForm_(NAMA_FORM_SUS));
  perbaruiHeuristik_(cariForm_(NAMA_FORM_HEUR));
  Logger.log('================ SELESAI ================');
  Logger.log('Link form tidak berubah. Silakan cek ulang kedua form.');
}

function cariForm_(nama) {
  var files = DriveApp.getFilesByName(nama);
  while (files.hasNext()) {
    var f = files.next();
    if (f.getMimeType() === MimeType.GOOGLE_FORMS) {
      return FormApp.openById(f.getId());
    }
  }
  throw new Error('Form "' + nama + '" tidak ditemukan di Google Drive.');
}

function cariItem_(form, judul) {
  var items = form.getItems();
  for (var i = 0; i < items.length; i++) {
    if (items[i].getTitle() === judul) return items[i];
  }
  return null;
}

function tambahPersetujuan_(form) {
  var ada = cariItem_(form, JUDUL_PERSETUJUAN);
  if (ada) return ada;
  var q = form.addMultipleChoiceItem();
  q.setTitle(JUDUL_PERSETUJUAN)
    .setChoices([
      q.createChoice('Ya, saya berusia minimal 18 tahun dan bersedia', FormApp.PageNavigationType.CONTINUE),
      q.createChoice('Tidak bersedia', FormApp.PageNavigationType.SUBMIT)
    ])
    .setRequired(true);
  return q;
}

function pilihan_(form, judul, pilihan) {
  var ada = cariItem_(form, judul);
  if (ada) return ada;
  return form.addMultipleChoiceItem().setTitle(judul).setChoiceValues(pilihan).setRequired(true);
}

function pindahkanKeAwal_(form, items, mulai) {
  for (var i = 0; i < items.length; i++) {
    form.moveItem(form.getItemById(items[i].getId()), mulai + i);
  }
}

function perbaruiSUS_(form) {
  form.setDescription(
    'Kuesioner ini merupakan bagian dari Ujian Akhir Semester mata kuliah Kecerdasan Bisnis. ' +
      'Kuesioner mengukur seberapa mudah dashboard Cyber Risk Garda Aksara Siber digunakan, memakai System Usability Scale (SUS). ' +
      'Jawaban hanya dipakai untuk keperluan akademik dan nama Anda tidak dicatat.\n\n' +
      'TENTANG DASHBOARD\n' +
      'Dashboard ini menampilkan celah keamanan (CVE) yang terbukti dieksploitasi penyerang, produk yang sudah tidak didukung vendor, ' +
      'dan teknik serangan yang terkait, untuk membantu menentukan prioritas perbaikan.\n\n' +
      'SEBELUM MENGISI\n' +
      '1. Buka dashboard di ' + DASHBOARD_URL + ' memakai laptop atau PC. ' + CATATAN_APP + '\n' +
      '2. Buka menu Panduan di sidebar kiri dan baca sekitar 2 menit.\n' +
      '3. Kerjakan tugas singkat di halaman kedua form ini.\n' +
      '4. Jawab 10 pernyataan sesuai pengalaman Anda. Tidak ada jawaban benar atau salah.\n\n' +
      'Perkiraan waktu: 10-15 menit.'
  );
  form.setConfirmationMessage('Terima kasih, jawaban Anda sudah tersimpan.');

  ['Peran kamu', 'Seberapa sering kamu membaca dashboard atau laporan data?'].forEach(function (t) {
    var it = cariItem_(form, t);
    if (it) form.deleteItem(it);
  });

  var baru = [
    tambahPersetujuan_(form),
    pilihan_(form, 'Rentang usia', ['18-20 tahun', '21-25 tahun', '26-35 tahun', 'Lebih dari 35 tahun']),
    pilihan_(form, 'Latar belakang saat ini', [
      'Mahasiswa bidang IT, Sistem Informasi, atau Data',
      'Mahasiswa bidang non-IT',
      'Dosen atau akademisi',
      'Praktisi TI atau keamanan siber',
      'Lainnya'
    ]),
    pilihan_(form, 'Seberapa sering Anda membaca atau memakai dashboard atau visualisasi data?', [
      'Tidak pernah',
      'Jarang',
      'Kadang-kadang',
      'Sering'
    ]),
    pilihan_(form, 'Seberapa familiar Anda dengan istilah keamanan siber (misalnya celah keamanan, ransomware, patch)?', [
      'Tidak familiar',
      'Cukup familiar',
      'Sangat familiar'
    ]),
    pilihan_(form, 'Perangkat yang Anda pakai untuk membuka dashboard', ['Laptop atau PC', 'Tablet', 'Ponsel'])
  ];
  pindahkanKeAwal_(form, baru, 0);

  var ganti = [
    ['Apakah kamu sudah mencoba dashboard dan mengerjakan tugas di atas?', 'Apakah Anda sudah mencoba dashboard dan mengerjakan tugas di atas?'],
    ['Saran atau kesulitan yang kamu temui saat memakai dashboard (opsional)', 'Saran atau kesulitan yang Anda temui saat memakai dashboard (opsional)']
  ];
  ganti.forEach(function (g) {
    var it = cariItem_(form, g[0]);
    if (it) it.setTitle(g[1]);
  });
  var halSUS = cariItem_(form, 'Kuesioner System Usability Scale');
  if (halSUS) {
    halSUS.setHelpText('Pilih angka 1 (sangat tidak setuju) sampai 5 (sangat setuju) sesuai pengalaman Anda memakai dashboard.');
  }
  Logger.log('Form SUS diperbarui.');
}

function perbaruiHeuristik_(form) {
  form.setDescription(
    'Form ini merupakan bagian dari Ujian Akhir Semester mata kuliah Kecerdasan Bisnis. ' +
      'Evaluator menilai dashboard Cyber Risk Garda Aksara Siber memakai 10 heuristik usability Nielsen. ' +
      'Jawaban hanya dipakai untuk keperluan akademik.\n\n' +
      'SEBELUM MENGISI\n' +
      '1. Buka dashboard di ' + DASHBOARD_URL + ' memakai laptop atau PC. ' + CATATAN_APP + '\n' +
      '2. Jelajahi semua halaman, filter di sidebar, klik grafik, dan menu Panduan.\n' +
      '3. Untuk setiap heuristik, beri tingkat keparahan masalah dari 0 sampai 4.\n' +
      '4. Jika tingkat keparahan 1 atau lebih, tuliskan halaman, temuan, dan rekomendasi perbaikannya.\n\n' +
      'Skala keparahan:\n' +
      '0 - Bukan masalah usability\n' +
      '1 - Kosmetik: diperbaiki jika ada waktu\n' +
      '2 - Minor: perbaikan prioritas rendah\n' +
      '3 - Mayor: penting untuk diperbaiki\n' +
      '4 - Katastrofik: wajib diperbaiki sebelum dipakai\n\n' +
      'Perkiraan waktu: 20-30 menit.'
  );
  form.setConfirmationMessage('Terima kasih, penilaian Anda sudah tersimpan.');

  pindahkanKeAwal_(form, [tambahPersetujuan_(form)], 0);
  var latar = cariItem_(form, 'Latar belakang evaluator');
  var posisi = latar ? latar.getIndex() + 1 : 3;
  var baru = [
    pilihan_(form, 'Pengalaman Anda dalam desain antarmuka atau evaluasi usability', [
      'Belum pernah',
      'Pernah, sebatas tugas kuliah',
      'Berpengalaman, dalam proyek atau pekerjaan'
    ]),
    pilihan_(form, 'Seberapa familiar Anda dengan istilah keamanan siber (misalnya celah keamanan, ransomware, patch)?', [
      'Tidak familiar',
      'Cukup familiar',
      'Sangat familiar'
    ])
  ];
  pindahkanKeAwal_(form, baru, posisi);
  Logger.log('Form Heuristik diperbarui.');
}
