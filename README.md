# Mirror statis — mikewilcockdesign.com

Hasil "analisis mendalam" dan pengambilan source dari **https://mikewilcockdesign.com/**
agar bisa di-upload / di-hosting ulang apa adanya.

> ⚠️ **PERINGATAN HUKUM / ETIKA**
> Website ini adalah karya & properti **Mike Wilcock**. Desain, teks, gambar, video,
> dan kodenya dilindungi hak cipta. Kloning dan hosting ulang **hanya sah** jika Anda
> adalah pemiliknya, atau sudah mendapat izin dari pemiliknya. Jangan publikasikan
> salinan ini sebagai milik Anda, dan jangan pakai untuk menyesatkan pengunjung
> (mis. membuat situs palsu yang mengaku Mike Wilcock). Gunakan dengan tanggung jawab.

---

## 1. Ringkasan teknis

| Item | Detail |
|---|---|
| Stack situs asli | **Next.js (App Router, Turbopack)** di **Vercel** |
| Metode render | Server prerender (`x-nextjs-prerender: 1`) — HTML sudah lengkap |
| Gambar/video | Disimpan di **Vercel Blob** (`9jombptrb8huankv.public.blob.vercel-storage.com`), disajikan lewat `/_next/image` |
| Halaman | 15 route (/, /about, /contact, /privacy, /services, 4 sub-service, /work + 5 studi kasus) |
| Aset statis | 12 chunk JS, 1 CSS, 12 font woff2 |
| Media | 121 gambar + 23 video (≈80 MB) |
| Ukuran total | ≈83 MB, 196 file |

## 2. Struktur hasil (`site/`)

```
site/                      <-- INI yang di-upload ke hosting
├── index.html             # /            (byte-identik dengan aslinya + 1 script)
├── about/index.html       # /about
├── contact/index.html     # /contact
├── privacy/index.html     # /privacy
├── services/index.html    # /services
│   ├── apps/index.html
│   ├── shopify/index.html
│   ├── webflow/index.html
│   └── websites/index.html
├── work/index.html        # /work
│   ├── digital-media-team/index.html
│   ├── fun-arena/index.html
│   ├── portfolio/index.html
│   ├── shopm2m/index.html
│   └── wellpaws/index.html
├── _next/static/immutable # 12 JS chunk + 1 CSS + 12 font (path asli dipertahankan)
├── media/                 # 144 file gambar & video (nama folder UUID dipertahankan)
├── sw.js                  # Service Worker: pemetaan URL (lihat §3)
├── icon-4usi79.png, apple-icon-4usi79.png
├── robots.txt, sitemap.xml, llms.txt, llms-full.txt
├── serve.py               # server preview lokal (opsional, sudah dukung Range video)
├── netlify.toml, vercel.json, .htaccess, nginx.conf.sample
```

## 3. Cara kerjanya (penting)

HTML sengaja **TIDAK diubah** (byte-for-byte sama dengan aslinya, hanya ditambah
1 `<script>` di akhir `<body>`). Ini membuat **React hydration 100% cocok** —
kalau HTML diubah, React akan melempar *hydration error* dan halaman gagal render.

Karena HTML menyimpan URL asli (`/_next/image?url=...` dan host Vercel Blob),
semua pengalihan ke file lokal dilakukan oleh **Service Worker `sw.js`**:

* `/_next/image?url=<blob>&w=..&q=..` → disajikan dari `media/<file>`
* `https://9jombptrb8huankv.public.blob.vercel-storage.com/<file>` (video/gambar) → `media/<file>`
* navigasi *pretty URL*: `/about` → `/about/index.html`
* **memblokir Google Analytics** (`G-3DC8Y9QP2D`) & script `vercel.live` → tidak ada data
  yang dikirim ke akun milik pemilik asli
* `<script>` kecil yang disuntikkan juga memaksa **navigasi halaman penuh** (bukan
  client-side routing Next.js) supaya tombol navigasi tetap berfungsi di hosting statis.

**Konsekuensi:** situs butuh **HTTPS** (semua hosting modern sudah HTTPS) agar
Service Worker aktif. Pada kunjungan pertama, Service Worker melakukan **satu kali
reload otomatis** supaya semua gambar/video langsung terpetakan ke file lokal.

## 4. Cara hosting ulang

### Netlify (drop folder)
1. Login ke Netlify → **Add new site → Deploy manually**.
2. Drag & drop isi folder `site/` (atau zip-nya).
3. Selesai (`netlify.toml` sudah mengatur cache).

### Vercel
```bash
cd site
npx vercel deploy --prod
```
(`vercel.json` sudah disertakan.)

### GitHub Pages / hosting statis lain
Upload isi `site/` ke root repo/bucket. Semua link memakai path root-relative, jadi
**harus di-host di root domain** (bukan sub-folder).

### Nginx
Salin isi `site/` ke web root, pakai contoh di `nginx.conf.sample`.

### Apache / cPanel (shared hosting)
Upload isi `site/` ke `public_html/`. File `.htaccess` sudah menangani pretty URL.

### Lokal (paling cepat, untuk tes)
```bash
cd site
python3 serve.py 8080     # lalu buka http://127.0.0.1:8080/
```

## 5. Catatan & penyesuaian yang disarankan

* **Ganti domain:** cari `https://mikewilcockdesign.com` di `index.html` tiap halaman
  (ada di `<link rel="canonical">`, JSON-LD, dan `<meta>` OG) dan ganti ke domain Anda.
* **OG image / metadata** masih menunjuk ke Vercel Blob asli — ganti bila mau 100% mandiri
  (file lokalnya sudah tersedia di `media/`).
* **Analytics** sengaja diblokir. Kalau mau analytics sendiri, hapus daftar `BLOCK`
  di `sw.js` dan pasang script Anda.
* Situs aslinya sangat bergantung animasi (GSAP/scroll). Semua JS asli dipertahankan,
  jadi animasi tetap jalan.
* SPA transition antar-halaman diganti navigasi penuh (lihat §3) — ini disengaja.

## 5b. Rebrand nama: "Mike Wilcock" → "Airaa Cheisyaa"

Sudah diterapkan di seluruh 15 halaman + `llms.txt` + `llms-full.txt` + chunk JS
`_next/static/immutable/chunks/1_3ge1xpasuvl.js` (yang memuat wordmark & huruf hero),
sehingga **hydration tetap konsisten** (0 error di browser).

Yang diganti (case-sensitive): `Michael Wilcock`, `Mike Wilcock`, `MIKE WILCOCK`,
`Michael`, `Mike`, `MIKE`, `Wilcock`, `WILCOCK`, `ilcock` (bagian surname hasil split
wordmark), dan huruf bergaya `w` → `c` pada logo header serta hero `intro__box`.
Huruf hero (`intro__clip--first` / `intro__clip--rest`) dibangun ulang: `Airaa` + `c` + `heisyaa`.

**Dua pass (keduanya perlu, agar hydration 0-error):**

1. `rename.py` — teks nama yang berurutan (`Michael Wilcock`, `Mike`, `Wilcock`, …), wordmark
   header (`Michael` + huruf `w` bergaya + `ilcock`), huruf hero `intro__clip--first/rest`,
   plus `llms.txt`/`llms-full.txt` dan chunk `1_3ge1xpasuvl.js`.
2. `rename_kinetic.py` — judul hero `<h1 class="hero__name">` memakai `.kinetic__letter`
   satu-huruf dengan glyph di atribut **`data-char`** (dirender lewat CSS
   `::before{content:attr(data-char)}`), jadi tidak terlihat oleh penggantian teks biasa.
   Ini ada di DOM **dan** di payload RSC (flight) → keduanya diubah bersamaan
   (`Airaa` + `Cheisyaa`). Elemen flight dipisah koma, jadi span baru disambung dengan `,`.

**Sengaja TIDAK diubah** (agar link tetap berfungsi / bukan bagian dari "nama" tampilan):
`mikewilcockdesign.com`, `mike@mikewilcockdesign.com`, `github.com/MikeWilcock`,
`linkedin.com/in/mikewilcockmcr` — jadi footer masih menampilkan
`MIKE@MIKEWILCOCKDESIGN.COM`. Bilang saja kalau mau diganti juga (butuh domain/email baru).
Gambar OG/ikon yang memuat wordmark lama juga belum bisa diedit lewat teks.

Script: `rename.py` + `rename_kinetic.py` (jalankan sekali pada hasil build bersih).

## 5c. Animasi intro (sentuhan sinematik)

Situs aslinya **sudah punya** intro bawaan (overlay `.intro`, ada di 15 halaman):
huruf naik → kotak aksen + counter `000→100` → garis aksen → kotak flood ke layar →
morph ke logo header (≈2,9 detik). Mirror menambahkan **sentuhan sinematik ringan**
tanpa mengubah konsep/warna:

* **film grain** (SVG `feTurbulence`) + **vignette** di latar intro;
* **accent bloom** lembut di belakang lockup;
* **glow aksen** pada kotak, garis, dan counter;
* semua hanya aktif saat `[data-intro]`, memakai token situs (`#111010`, `#edeae4`, `#7fa8ff`).

Perbaikan penting: karena Service Worker memaksa 1 reload di kunjungan pertama,
intro tadinya hilang. Sekarang intro dijamin **jalan utuh sekali per sesi**
(script guard `mw-intro-guard`), dan otomatis **di-skip** bila
`prefers-reduced-motion: reduce`.

Ketiga injeksi ada di `build_final.py` (style `mw-intro-cinematic`, script
`mw-intro-guard`, script `static-mirror`) — jangan dipindah, supaya rebuild tidak menghilangkannya.

## 6. Cara membangun ulang dari nol (kalau perlu update)

File pengerjaan ada di folder induk (bukan bagian dari `site/`):

```bash
node capture.js            # 1. buka semua route pakai Playwright, rekam semua aset
python3 build_lists.py     # 2. kumpulkan daftar URL aset
bash fetch_assets.sh       # 3. unduh _next/, font, ikon, media → site/
python3 build_final.py     # 4. buat HTML (identik + style/guard/snippet intro) ke site/
python3 rename.py          # 5. rebrand nama (teks berurutan + wordmark)
python3 rename_kinetic.py  # 6. rebrand huruf hero (data-char, DOM + payload RSC)
```
Verifikasi: `node verify_intro.js`, `node verify_airaa.js`, `node verify_hero.js`,
`node verify2.js` (jalankan server lokal dulu, mis. `cd site && python3 serve.py 8080`).

## 7. Yang sudah diverifikasi

* 15/15 route render dengan `h1` & judul yang benar.
* 0 hydration error, 0 console error di semua route (setelah Service Worker aktif).
* 121 gambar & 23 video termuat **dari file lokal** (bukan dari server asli).
* Navigasi antar-halaman berfungsi.
* `_next/image`, Blob, pretty URL, dan pemblokiran analytics berjalan via `sw.js`.
* Intro bawaan tampil **utuh sekali per sesi** (huruf → counter → flood aksen → morph logo),
  di-skip pada navigasi berikutnya dan saat `prefers-reduced-motion: reduce`; 0 error.
