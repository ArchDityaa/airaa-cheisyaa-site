# Konteks proyek — mirror situs "Airaa Cheisyaa"

## Apa ini
Mirror **statis** dari `mikewilcockdesign.com` (Next.js App Router di Vercel),
yang di-rebrand menjadi **"Airaa Cheisyaa"**. Ini **bukan** source app asli —
JS/HTML asli sudah ter-compile, jadi `site/` dijaga byte-identik dengan hanya
sedikit injeksi kecil.

## Struktur
- `site/`            → hasil siap hosting (upload **isi** folder ini ke root hosting)
- `site/sw.js`       → Service Worker: memetakan `/_next/image?url=…` dan Vercel Blob
                       (`https://9jombptrb8huankv.public.blob.vercel-storage.com/*`)
                       ke `media/` lokal; fallback URL cantik; blokir Google Analytics + vercel.live
- `site/serve.py`    → server lokal/preview (mapping sama, tanpa SW)
- `site/media/<uuid>/<file>` → aset gambar & video (struktur blob dipertahankan)
- `_src_pages/`      → HTML mentah hasil capture per route (source of truth)
- `work/lists.json`  → daftar URL aset hasil ekstraksi
- `build_final.py`, `build_lists.py`, `capture.js`, `fetch_assets.sh` → pipeline capture/build
- `rename.py`, `rename_kinetic.py` → pipeline rebrand nama
- `verify2.js`, `verify_airaa.js`, `verify_hero.js`, `verify_intro.js` → verifikasi Playwright

## Intro / preloader
Situs ini **sudah punya** overlay intro bawaan (`.intro`, ada di 15 halaman) yang
digerakkan JS asli: huruf naik → kotak aksen + counter 000→100 → garis aksen →
kotak flood ke layar → morph ke logo header (total ≈2.9 s). Trigger: script boot
inline men-set `<html data-intro="run">` bila `sessionStorage['mw-intro']` kosong
dan bukan `prefers-reduced-motion`.

Mirror menambahkan **3 injeksi** (semua di `build_final.py`, halaman lain tetap byte-identik):
1. `<head>` → `<style id="mw-intro-cinematic">`: sentuhan sinematik **ringan** yang
   hanya aktif saat `[data-intro]` — film grain (SVG feTurbulence), vignette,
   accent bloom di belakang lockup, glow aksen di kotak/garis/counter.
   Semua memakai token situs (`#111010`, `#edeae4`, `#7fa8ff`).
2. setelah `<body>` → `<script id="mw-intro-guard">`: karena SW memaksa 1 reload,
   intro tadinya hilang. Guard ini memblokir intro di load uncontrolled lalu
   **melepasnya tepat sekali** di load controlled berikutnya (pola
   `mw-intro-pending`). Hasil: intro jalan **utuh sekali per sesi**.
3. sebelum `</body>` → `<script id="static-mirror">` (isolasi navigasi + registrasi SW,
   plus fallback: bila registrasi SW gagal, flag intro dilepas).

Catatan: injeksi CSS/guard **harus tetap berada di `build_final.py`** supaya rebuild
tidak menghilangkannya. Jangan menaruh `intro__clip--first/rest` atau string
`Mike`/`Wilcock`/`>w<` di CSS/guard (bisa ikut ter-rename oleh `rename.py`).

## Aturan KERAS (jangan dilanggar)
1. **JANGAN** menulis ulang teks/URL di HTML / payload `_rsc` sembarangan → memicu
   error hydration React **#412** (fatal) / **#418**.
2. Rename nama **WAJIB 2 pass** dan konsisten antara **DOM + payload RSC (flight)**:
   - `rename.py`         → teks berurutan, wordmark header, huruf `intro__clip`
   - `rename_kinetic.py` → huruf judul hero (`h1.hero__name`) yang glyph-nya ada di
                           atribut `data-char` (dirender CSS `::before{content:attr(data-char)}`)
   Payload flight memisah elemen dengan **koma** — span baru harus disambung pakai koma.
3. **Placeholder** pengganti **TIDAK boleh** memuat string target
   (`Mike`/`Michael`/`ilcock`/`Wilcock`) — ini bug yang pernah terjadi dan merusak URL.
4. **JANGAN** ubah domain/email/sosial (`mikewilcockdesign.com`, `mike@mikewilcockdesign.com`,
   `github.com/MikeWilcock`, `linkedin.com/in/mikewilcockmcr`) kecuali diminta — biar link tetap hidup.
5. HTML tetap memuat `/_next/image?url=…` & URL Blob (dipetakan oleh SW) — jangan "diperbaiki".
6. Selalu verifikasi visual menggunakan screnshoot tools apakah, visual tersebut sudah sesuai, atau belum.
7. Jika user sudah siap untuk deploy di vercel, maka analisis terlebih dahulu keseluruhan kode yang mengandung credit nama asli pemikik situs, dan rekomendasi pengantian terlebih dahulu sebelum deploy.

## Menjalankan
- Lokal: `cd site && python3 serve.py 8080` → http://127.0.0.1:8080/
- Produksi: Service Worker hanya aktif di **HTTPS** (hosting statis apa pun: Netlify, Vercel,
  GitHub Pages, Nginx, cPanel). File `vercel.json`, `netlify.toml`, `.htaccess`, `nginx.conf.sample` disertakan.
- SW melakukan **1× auto-reload** saat kunjungan pertama (guard `sessionStorage: mw-sw`).

## Verifikasi (target: 0 error konsol/hydration)
- `node verify_airaa.js` → cek title/hero/header/footer
- `node verify_hero.js`  → cek glyph hero lewat `::before` content
- `node verify2.js`      → cek semua route
- Playwright ada di `/tmp/opencode/tools/node_modules/playwright` (bebas install di mesin user bila perlu):
  `npm --prefix /tmp/opencode/tools i playwright && npx playwright install chromium`

## Cara rebuild (dari `_src_pages/` bersih)
1. `python3 build_lists.py && bash fetch_assets.sh && python3 build_final.py`
2. `python3 rename.py && python3 rename_kinetic.py`
3. Verifikasi: `verify_intro.js`, `verify_airaa.js`, `verify_hero.js`, `verify2.js` (target 0 error).

Urutan ini penting: `build_final.py` mereset halaman dari `_src_pages/` (nama asli),
lalu `rename*.py` menerapkan rebrand. `build_final.py` juga menyuntik style/guard/snippet intro.

## Catatan hukum
Konten milik **Mike Wilcock**. Re-host hanya sah dengan izin/ownership. Repo ini **private**.
