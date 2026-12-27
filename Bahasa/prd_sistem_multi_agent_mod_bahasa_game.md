# Product Requirements Document (PRD)

**Nama Proyek:** Sistem Multi-Agent Lokalisasi & Mod Bahasa Game (ID)  
**Versi:** 1.2  
**Status:** Draft  

---

## 1. Latar Belakang & Tujuan

Proses pembuatan mod bahasa (lokalisasi game) secara manual memakan waktu lama, sedangkan terjemahan mesin biasa sering kali kaku, tidak konsisten secara istilah (*lore*), dan berisiko merusak kode/sintaks file game.

**Tujuan:** Membangun *pipeline* berbasis multi-agent yang mampu mengekstrak, menerjemahkan secara kontekstual (natural untuk gamer Indonesia), memvalidasi kualitas melalui QA Agent yang sudah ada, dan mengemas ulang teks ke dalam format file asli game tanpa menyebabkan *crash* atau *error*.

---

## 2. Arsitektur & Peran Agent

### 2.1. **Toku** (解) — Extraction & Parsing Agent (Teknisi File)

* **Tipe:** Skrip Deterministik (Python) / LLM ringan.
* **Tanggung Jawab:**
  * Membaca file teks/lokalisasi mentah dari game (`.json`, `.xml`, `.csv`, `.po`, `.txt`, dll.).
  * Memisahkan teks yang dapat diterjemahkan (*translatable strings*) dari kode sistem.
  * **Masking/Placeholder:** Melindungi variabel dan *tag* khusus (contoh: `{player_name}`, `\n`, `[color=red]`, `%s`, `%d`) dengan menggantinya sementara menjadi token aman (misal: `__VAR_0__`) atau menandainya agar tidak diubah oleh penerjemah.

### 2.2. **Fumi** (文) — Glossary & Context Agent (Penjaga Konsistensi)

* **Tipe:** LLM + Basis Data/JSON (RAG opsional).
* **Tanggung Jawab:**
  * Memindai sampel teks untuk mengekstrak istilah khusus (*item*, *skill*, lokasi, nama karakter, fraksi).
  * Mengelola `glossary.json` yang menentukan apakah suatu istilah diterjemahkan atau dipertahankan dalam Bahasa Inggris.
  * Mengelola `character_personas.json` yang berisi panduan gaya bicara tiap karakter (contoh: Karakter A menggunakan *"lu-gue"*, Karakter B menggunakan *"saya-Anda"* atau bahasa baku/kerajaan).

### 2.3. **Yaku** (訳) — Translator Agent (Penerjemah Utama)

* **Tipe:** LLM.
* **Tanggung Jawab:**
  * Menerjemahkan teks yang sudah diekstrak secara *batch* (berkelompok untuk efisiensi konteks).
  * Wajib mematuhi referensi dari `glossary.json` dan `character_personas.json`.
  * Mempertahankan struktur *key-value* (ID string tidak boleh berubah) dan tidak menerjemahkan *placeholder* variabel.

### 2.4. QA / Reviewer Agent (Existing Agent + Aturan Tambahan)

* **Status:** **Sudah tersedia (Existing)**.
* **Integrasi:** Menambahkan *ruleset* (aturan validasi) khusus lokalisasi game ke dalam *system prompt* atau logika validasi QA Agent yang sudah ada (lihat Bagian 3).

### 2.5. **Shin** (真) — Repacking & Validation Agent (Integrator)

* **Tipe:** Skrip Deterministik (Python).
* **Tanggung Jawab:**
  * Mengembalikan *placeholder* variabel (`__VAR_0__`) menjadi kode asli game.
  * Memasukkan kembali teks yang sudah lulus QA ke dalam struktur file asli game.
  * Melakukan validasi sintaks otomatis (misal: `json.loads()` atau XML parser check) untuk memastikan tidak ada tanda kutip atau kurung kurawal yang rusak sebelum di-export menjadi mod siap pakai.

---

## 3. Aturan Tambahan untuk QA Agent (Existing)

Tambahkan aturan-aturan berikut ke dalam instruksi/logika **QA Agent** yang sudah kamu miliki:

### A. Aturan Integritas Teknis (Wajib Lulus / *Hard Fail*)

1. **Validasi Variabel & Tag:** Jumlah dan jenis variabel/tag (seperti `{0}`, `{name}`, `\n`, `<color>`, `%s`) pada hasil terjemahan **harus sama persis** dengan teks sumber. Jika hilang atau diterjemahkan, status = `REJECT`.
2. **Validasi Key/ID:** ID string atau struktur kunci JSON tidak boleh mengalami perubahan karakter sama sekali.
3. **Batas Panjang Karakter (UI Constraint):** Untuk teks kategori UI (tombol, menu, tab), panjang karakter terjemahan maksimal **120% dari teks sumber** (atau sesuai parameter `max_chars` jika tersedia) agar teks tidak keluar dari kotak dialog/UI di dalam game.

### B. Aturan Kualitas Bahasa & Konsistensi (*Soft Check / Revision*)

4. **Kepatuhan Glosarium:** Cek apakah istilah kunci di dalam teks sesuai dengan `glossary.json`. Jika tidak sesuai, perbaiki atau tandai untuk revisi.
5. **Konsistensi Persona/Gaya Bicara:** Pastikan kata ganti (*aku/kamu*, *gue/lu*, *saya/Anda*, *hamba/tuanku*) sesuai dengan profil karakter yang berbicara.
6. **Naturalitas & Idiom:** Tolak atau perbaiki kalimat yang terasa seperti terjemahan literal kaku (contoh: *"Piece of cake"* diterjemahkan menjadi *"Sepotong kue"* -> seharusnya *"Gampang banget"* atau sesuai konteks).

### C. Format Output Tambahan untuk QA Agent

Agar mudah diproses oleh *pipeline* otomatis, pastikan QA Agent mengeluarkan status terstruktur per *string* atau *batch*:

```json
{
  "id": "dialog_042",
  "status": "APPROVED" | "REVISED" | "REJECTED",
  "final_text": "Teks hasil terjemahan atau revisi...",
  "issues_found": ["Contoh: Variabel {player_name} sempat hilang, sudah dikembalikan."]
}
```

---

## 4. Alur Kerja (Workflow)

1. **Input:** File mentah game dimasukkan ke folder `/input`.
2. **Ekstraksi:** **Toku** menghasilkan `extracted_strings.json` (berisi ID, teks sumber, konteks/nama pembicara, dan kategori UI/Dialog).
3. **Inisiasi Konteks:** **Fumi** membuat/memperbarui `glossary.json` dan `character_personas.json`.
4. **Translasi:** **Yaku** memproses `extracted_strings.json` + konteks menjadi `translated_draft.json`.
5. **Evaluasi QA:** QA Agent (Existing) memeriksa `translated_draft.json` menggunakan aturan yang sudah ada + aturan tambahan di Bagian 3.
   * Jika `REJECTED`, kembalikan ke **Yaku** (maksimal 2x *retry* untuk mencegah *infinite loop*).
   * Jika `APPROVED` atau `REVISED`, lanjut ke tahap akhir.
6. **Repacking:** **Shin** menggabungkan hasil akhir ke format asli game di folder `/output` dan menjalankan tes sintaks.

---

## 5. Kriteria Keberhasilan (Success Metrics)

* **0% Error Sintaks:** Semua file di `/output` valid dan dapat dibaca tanpa membuat game *crash*.
* **100% Akurasi Variabel:** Tidak ada *tag* HTML, `\n`, atau variabel `{...}` yang hilang atau rusak.
* **Efisiensi Konsistensi:** Minimal 95% istilah dalam game konsisten mengikuti `glossary.json`.