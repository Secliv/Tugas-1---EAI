# 📘 Instruksi Tugas 1: API Sederhana dengan JWT (Marketplace Items & Edit Profile)

> **Tujuan**: Membangun API dengan **autentikasi JWT**.
> **Ketentuan inti**:
>
> * Bahasa & framework **bebas** (contoh: Flask/FastAPI/Express, dsb.).
> * Endpoint **publik**: ` /items` (tanpa JWT).
> * Endpoint **terproteksi**: ` /profile` (wajib JWT).
> * Endpoint **login** untuk mendapatkan JWT: ` /auth/login`.
> * Pengujian akses **wajib** ditunjukkan dengan **cURL atau Postman**.

---

## 1) Lingkup Fungsional

### 1.1 Autentikasi & JWT

* Gunakan **JWT** tipe **HS256** (symmetric) dengan `JWT_SECRET` disimpan di **.env**.
* **Payload minimal**:

  * `sub` (ID unik user, bisa email)
  * `email`
  * `exp` (expiry, direkomendasikan **15 menit**)
* **Header**: `Authorization: Bearer <JWT>`
* **Handling error**:

  * Expired → **401** `{ "error": "Token expired" }`
  * Invalid/Missing → **401** `{ "error": "Invalid token" }` / `{ "error": "Missing or invalid Authorization header" }`

### 1.2 Endpoint

1. **POST `/auth/login`** (tanpa JWT)

   * **Body** (JSON): `{ "email": "string", "password": "string" }`
   * **Respon 200**: `{ "access_token": "<jwt>" }`
   * **Respon 401**: `{ "error": "Invalid credentials" }`
   * **Catatan**: boleh hardcode 1 user demo atau gunakan penyimpanan sederhana (in-memory/file/db).

2. **GET `/items`** (publik, **tanpa** JWT)

   * Mengembalikan daftar item marketplace.
   * **Respon 200**:

     ```json
     { "items": [ { "id": 1, "name": "string", "price": 12345 } ] }
     ```

3. **PUT `/profile`** (terproteksi, **wajib** JWT)

   * **Body** (JSON, minimal salah satu field):
     `{ "name": "string", "email": "string" }`
   * **Respon 200**:

     ```json
     { "message": "Profile updated", "profile": { "name": "string", "email": "string" } }
     ```
   * **Respon 401/403**: token tidak valid/expired/akses tidak sah.
   * **Respon 404**: user tidak ditemukan (bila relevan).

> **Opsional (Bonus)**: `/auth/refresh` untuk refresh token; role-based access (`role: "admin" | "user"`).

---

## 2) Persyaratan Teknis

* **Konfigurasi via .env** minimal:

  ```
  JWT_SECRET=your_secret_here
  PORT=3000 (atau 5000/8000 tergantung framework)
  ```
* **Struktur respons konsisten** (JSON) & gunakan **HTTP status code** yang tepat.
* **Validasi input** (minimal non-empty & tipe data benar).
* **CORS** boleh diaktifkan jika perlu uji dari Postman/web.
* **Logging ringkas** untuk request penting (login, edit profile).
* **Dokumentasi** singkat di README.md (lihat Bagian 6).

---

## 3) Pengujian dengan cURL **(Alternatif/Wajib salah satu)**

> Gantilah port sesuai proyek kalian (`3000/5000/8000`).

### 3.1 Login → Dapatkan JWT

```bash
curl -s -X POST http://localhost:3000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user1@example.com","password":"pass123"}'
# Output berisi: {"access_token":"<JWT>"}
```

### 3.2 Akses Publik /items (tanpa JWT)

```bash
curl -s http://localhost:3000/items
```

### 3.3 Akses Terproteksi /profile (wajib JWT)

```bash
TOKEN="<paste_JWT_dari_langkah_login>"
curl -s -X PUT http://localhost:3000/profile \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Nama Baru"}'
```

### 3.4 Negatif Test (opsional tapi disarankan)

* Tanpa header `Authorization` → harus **401**.
* Token kadaluarsa → harus **401** dengan pesan *expired*.

---

## 4) Pengujian dengan Postman **(Alternatif/Wajib salah satu)**

1. **Buat Collection**: `JWT Marketplace API`.
2. **Request 1 — Login**

   * POST `http://localhost:3000/auth/login`
   * Body: JSON → `{"email":"user1@example.com","password":"pass123"}`
   * **Tests tab** (opsional): simpan token ke variable:

     ```js
     const data = pm.response.json();
     pm.collectionVariables.set("token", data.access_token);
     ```
3. **Request 2 — Items (Publik)**

   * GET `http://localhost:3000/items`
4. **Request 3 — Update Profile (Protected)**

   * PUT `http://localhost:3000/profile`
   * Headers: `Authorization: Bearer {{token}}`
   * Body: JSON → `{"name": "Nama Baru"}`
5. **Ekspor Collection** (JSON) dan sertakan di pengumpulan tugas.

---

## 5) Kasus Uji Minimal (Checklist)

* [ ] Login sukses mengembalikan `access_token` valid (de-code JWT cek `sub`, `email`, `exp`).
* [ ] `/items` dapat diakses tanpa header Authorization.
* [ ] `/profile` menolak akses tanpa/invalid/expired token (**401**).
* [ ] `/profile` berhasil update profil milik user sesuai klaim token (**200**).
* [ ] Semua respons berbentuk JSON, status code tepat, error message jelas.
* [ ] Secret tidak hardcode di kode (gunakan `.env`).
* [ ] README berisi perintah run & contoh cURL/Postman.

---

## 6) Artefak Pengumpulan

1. **Kode sumber** (framework bebas) + **`.env.example`**.
2. **README.md** berisi:

   * Cara setup environment & menjalankan server.
   * Variabel env yang diperlukan.
   * Daftar endpoint + skema request/response (ringkas).
   * Contoh **cURL** (wajib) **atau** **Postman** (koleksi diekspor).
   * Catatan kendala/asumsi (jika ada).
3. **(Opsional)** Postman Collection (.json).
4. **(Opsional)** Screenshot uji (Postman/terminal).

---

## 7) Kriteria Penilaian (Rubrik)

| Aspek                                | Bobot | Deskripsi Penilaian                                                                                         |
| ------------------------------------ | ----: | ----------------------------------------------------------------------------------------------------------- |
| **Kelengkapan Fitur Wajib**          |   35% | Tersedia dan berfungsi: `POST /auth/login`, `GET /items` (publik), `PUT /profile` (JWT).                    |
| **Implementasi JWT yang Benar**      |   25% | Signing & verification HS256, payload mengandung `sub/email/exp`, expiry bekerja, error handling 401 jelas. |
| **Kualitas API & Error Handling**    |   15% | Status code konsisten, pesan error jelas, struktur respons JSON rapi, validasi input.                       |
| **Keamanan & Konfigurasi**           |   10% | Secret via `.env`, tidak hardcode, sanitasi input sederhana, tidak membocorkan info sensitif di error.      |
| **Dokumentasi & Uji (cURL/Postman)** |   10% | README jelas, langkah run & uji dapat direplikasi, contoh cURL/Postman lengkap.                             |
| **Bonus (Opsional)**                 |    5% | Refresh token, role-based access, OpenAPI/Swagger, testing otomatis sederhana.                              |

> **Catatan**: Tugas dianggap **tidak memenuhi** bila `/profile` bisa diakses tanpa JWT, atau login tidak menghasilkan JWT yang valid.

---

## 8) Saran Teknis (Tidak Wajib, tapi Membantu)

* **Expiry**: 15 menit access token, (opsional) refresh 7 hari.
* **Claim tambahan** (opsional): `role`, `name`.
* **OpenAPI**: FastAPI otomatis; untuk Flask/Express bisa tambah Swagger UI.
* **Testing cepat**: tambahkan skrip `make test` atau `npm test` minimal untuk lint/format.

