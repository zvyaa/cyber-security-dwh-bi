/**
 * Membuat dua Google Form untuk evaluasi usability dashboard Garda Aksara Siber:
 *   1. Kuesioner System Usability Scale (SUS) untuk responden pengguna.
 *   2. Form Heuristic Evaluation (10 heuristik Nielsen) untuk evaluator.
 * Setiap form otomatis tersambung ke Google Sheets untuk menampung jawaban.
 *
 * Cara pakai: tempel di script.google.com, pilih fungsi buatSemuaForm, lalu klik Run.
 * Link form akan muncul di Execution log.
 */

var DASHBOARD_URL = 'https://garda-cyber-risk.streamlit.app/';

var SKALA_SETUJU = ['Sangat tidak setuju', 'Sangat setuju'];

var SUS_PERNYATAAN = [
  'Saya pikir saya akan sering menggunakan dashboard ini.',
  'Saya merasa dashboard ini terlalu rumit tanpa perlu.',
  'Saya pikir dashboard ini mudah digunakan.',
  'Saya pikir saya membutuhkan bantuan orang teknis untuk dapat menggunakan dashboard ini.',
  'Saya menemukan berbagai fungsi dalam dashboard ini terintegrasi dengan baik.',
  'Saya pikir ada terlalu banyak ketidakkonsistenan dalam dashboard ini.',
  'Saya membayangkan kebanyakan orang akan belajar menggunakan dashboard ini dengan sangat cepat.',
  'Saya merasa dashboard ini sangat membingungkan untuk digunakan.',
  'Saya merasa sangat percaya diri menggunakan dashboard ini.',
  'Saya perlu mempelajari banyak hal sebelum bisa menggunakan dashboard ini.'
];

var TUGAS = [
  '1. Di halaman Ringkasan, lihat berapa jumlah celah keamanan yang dieksploitasi dan berapa yang dipakai ransomware.',
  '2. Di sidebar kiri, pilih vendor Microsoft, lalu perhatikan angka dan grafik yang berubah. Setelah itu tekan Reset.',
  '3. Di halaman Ringkasan, klik salah satu batang tahun pada grafik "Celah per tahun", lalu tekan Hapus pilihan.',
  '4. Buka halaman Produk & EOL dan cari produk yang sudah tidak didukung vendor dengan celah terbanyak.',
  '5. Buka halaman Teknik Serangan dan cari teknik serangan yang paling sering muncul.',
  '6. Buka halaman Panduan dan baca arti salah satu angka (KPI).'
];

var HALAMAN = ['Ringkasan', 'Celah Keamanan', 'Produk & EOL', 'Teknik Serangan', 'Kualitas Data', 'Panduan', 'Sidebar dan filter', 'Semua halaman'];

var SEVERITY = [
  '0 - Bukan masalah usability',
  '1 - Kosmetik: diperbaiki jika ada waktu',
  '2 - Minor: perbaikan prioritas rendah',
  '3 - Mayor: penting untuk diperbaiki',
  '4 - Katastrofik: wajib diperbaiki sebelum dipakai'
];

var HEURISTIK = [
  ['H1', 'Visibility of system status', 'Dashboard memberi tahu apa yang sedang terjadi, misalnya filter apa yang aktif, periode apa yang tampil, atau apakah halaman sedang memuat data.'],
  ['H2', 'Match between system and the real world', 'Istilah, satuan, dan format memakai bahasa yang dipahami orang bisnis, bukan istilah teknis yang asing.'],
  ['H3', 'User control and freedom', 'Pengguna mudah membatalkan atau kembali ke awal, seperti reset filter atau keluar dari tampilan detail.'],
  ['H4', 'Consistency and standards', 'Warna, istilah, letak elemen, dan gaya grafik konsisten antar halaman dan sesuai kebiasaan umum.'],
  ['H5', 'Error prevention', 'Dashboard mencegah kesalahan sebelum terjadi, misalnya memberi peringatan saat kombinasi filter membuat hasil kosong atau menyesatkan.'],
  ['H6', 'Recognition rather than recall', 'Informasi penting terlihat di tempatnya sehingga pengguna tidak perlu mengingat, misalnya arti warna atau filter yang sedang aktif.'],
  ['H7', 'Flexibility and efficiency of use', 'Tugas yang sering dilakukan bisa selesai dengan sedikit klik, dan pengguna baru maupun mahir sama-sama terlayani.'],
  ['H8', 'Aesthetic and minimalist design', 'Tampilan bersih, tidak terlalu padat, tidak ada elemen yang terpotong, tumpang tindih, atau mengalihkan perhatian.'],
  ['H9', 'Help users recognize, diagnose, and recover from errors', 'Jika data kosong atau terjadi error, pesannya jelas menyebutkan penyebab dan langkah selanjutnya.'],
  ['H10', 'Help and documentation', 'Definisi KPI, istilah, dan sumber data mudah ditemukan dan dimengerti.']
];

function buatSemuaForm() {
  if (DASHBOARD_URL.indexOf('http') !== 0) {
    throw new Error('Isi dulu DASHBOARD_URL di baris paling atas dengan link dashboard (diawali https://).');
  }
  var sus = buatFormSUS_();
  var heur = buatFormHeuristik_();
  Logger.log('================ SELESAI ================');
  Logger.log('LINK UNTUK RESPONDEN SUS      : ' + sus.getPublishedUrl());
  Logger.log('LINK UNTUK EVALUATOR HEURISTIK: ' + heur.getPublishedUrl());
  Logger.log('Edit form SUS                 : ' + sus.getEditUrl());
  Logger.log('Edit form Heuristik           : ' + heur.getEditUrl());
}

function siapkanForm_(judul, deskripsi, judulSheet) {
  var form = FormApp.create(judul);
  form.setDescription(deskripsi)
    .setCollectEmail(false)
    .setProgressBar(true)
    .setShowLinkToRespondAgain(false)
    .setAcceptingResponses(true)
    .setConfirmationMessage('Terima kasih, jawabanmu sudah tersimpan.');
  var sheet = SpreadsheetApp.create(judulSheet);
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());
  try {
    form.setPublished(true);
  } catch (e) {
    // Versi Forms lama: form sudah otomatis terbit.
  }
  return form;
}

function buatFormSUS_() {
  var form = siapkanForm_(
    'Kuesioner SUS - Dashboard Cyber Risk Garda Aksara Siber',
    'Kuesioner ini mengukur seberapa mudah dashboard Cyber Risk Garda Aksara Siber digunakan, memakai System Usability Scale (SUS).\n\n' +
      'Link dashboard: ' + DASHBOARD_URL + '\n\n' +
      'Langkah pengisian:\n' +
      '1. Buka link dashboard di atas (sebaiknya di laptop atau komputer).\n' +
      '2. Coba kerjakan tugas singkat di halaman berikutnya, sekitar 5-10 menit.\n' +
      '3. Kembali ke form ini dan jawab 10 pernyataan sesuai pengalamanmu.\n\n' +
      'Tidak ada jawaban benar atau salah. Jawaban hanya dipakai untuk keperluan tugas kuliah.',
    'Hasil Kuesioner SUS - Dashboard Garda'
  );

  form.addMultipleChoiceItem()
    .setTitle('Peran kamu')
    .setChoiceValues(['Mahasiswa', 'Dosen', 'Praktisi TI atau keamanan siber', 'Lainnya'])
    .setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('Seberapa sering kamu membaca dashboard atau laporan data?')
    .setChoiceValues(['Belum pernah', 'Kadang-kadang', 'Sering'])
    .setRequired(true);

  form.addPageBreakItem()
    .setTitle('Coba dashboard terlebih dahulu')
    .setHelpText('Buka ' + DASHBOARD_URL + ' lalu kerjakan tugas berikut:\n\n' + TUGAS.join('\n'));
  form.addMultipleChoiceItem()
    .setTitle('Apakah kamu sudah mencoba dashboard dan mengerjakan tugas di atas?')
    .setChoiceValues(['Sudah, semua tugas', 'Sudah, sebagian tugas'])
    .setRequired(true);

  form.addPageBreakItem()
    .setTitle('Kuesioner System Usability Scale')
    .setHelpText('Pilih angka 1 (sangat tidak setuju) sampai 5 (sangat setuju) sesuai pengalamanmu memakai dashboard.');
  for (var i = 0; i < SUS_PERNYATAAN.length; i++) {
    form.addScaleItem()
      .setTitle((i + 1) + '. ' + SUS_PERNYATAAN[i])
      .setBounds(1, 5)
      .setLabels(SKALA_SETUJU[0], SKALA_SETUJU[1])
      .setRequired(true);
  }
  form.addParagraphTextItem()
    .setTitle('Saran atau kesulitan yang kamu temui saat memakai dashboard (opsional)');
  return form;
}

function buatFormHeuristik_() {
  var form = siapkanForm_(
    'Heuristic Evaluation - Dashboard Cyber Risk Garda Aksara Siber',
    'Form ini untuk evaluator yang menilai dashboard Cyber Risk Garda Aksara Siber dengan 10 heuristik usability Nielsen.\n\n' +
      'Link dashboard: ' + DASHBOARD_URL + '\n\n' +
      'Langkah pengisian:\n' +
      '1. Buka dashboard dan jelajahi semua halaman, filter, dan grafik.\n' +
      '2. Untuk setiap heuristik, beri tingkat keparahan masalah (0-4).\n' +
      '3. Jika tingkat keparahan 1 atau lebih, tuliskan temuan, halaman, dan rekomendasi perbaikannya.\n\n' +
      'Skala keparahan:\n' + SEVERITY.join('\n'),
    'Hasil Heuristic Evaluation - Dashboard Garda'
  );

  form.addTextItem()
    .setTitle('Nama atau inisial evaluator')
    .setRequired(true);
  form.addMultipleChoiceItem()
    .setTitle('Latar belakang evaluator')
    .setChoiceValues(['Mahasiswa', 'Dosen', 'Praktisi UI/UX', 'Praktisi TI atau keamanan siber', 'Lainnya'])
    .setRequired(true);

  for (var i = 0; i < HEURISTIK.length; i++) {
    var h = HEURISTIK[i];
    form.addPageBreakItem()
      .setTitle(h[0] + ' - ' + h[1])
      .setHelpText(h[2]);
    form.addMultipleChoiceItem()
      .setTitle(h[0] + ' - Tingkat keparahan masalah')
      .setChoiceValues(SEVERITY)
      .setRequired(true);
    form.addCheckboxItem()
      .setTitle(h[0] + ' - Halaman tempat masalah ditemukan')
      .setHelpText('Lewati jika tingkat keparahan 0.')
      .setChoiceValues(HALAMAN);
    form.addParagraphTextItem()
      .setTitle(h[0] + ' - Temuan masalah')
      .setHelpText('Jelaskan apa masalahnya. Lewati jika tingkat keparahan 0.');
    form.addParagraphTextItem()
      .setTitle(h[0] + ' - Rekomendasi perbaikan')
      .setHelpText('Usulan perbaikan untuk masalah tersebut. Lewati jika tingkat keparahan 0.');
  }

  form.addPageBreakItem().setTitle('Penilaian umum');
  form.addParagraphTextItem()
    .setTitle('Komentar atau saran umum untuk dashboard (opsional)');
  return form;
}
