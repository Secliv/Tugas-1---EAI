# Demo Microservices Flask dengan JWT

Repo singkat mengenai autentikasi
JWT (JSON Web Token) dan komunikasi antar layanan yang terpisah.

## Gambaran Sistem

Terdapat tiga layanan terpisah yang masing-masing dijalankan sebagai aplikasi Flask:

1. **Auth Service** (`auth_service/app.py`)
   - Menyediakan endpoint `POST /auth/login` untuk melakukan autentikasi sederhana menggunakan
     email dan password yang disimpan secara in-memory.
   - Jika kredensial valid, service akan mengembalikan JWT HS256 dengan payload minimal
     `sub`, `email`, `exp` (masa berlaku 15 menit).

2. **Resource Service** (`resource_service/app.py`)
   - Menyediakan endpoint publik `GET /items` (tanpa JWT) yang mengembalikan daftar item.
   - Menyediakan endpoint terproteksi `PUT /profile` (wajib JWT) untuk update profil sederhana.
   - JWT diverifikasi dari header `Authorization: Bearer <token>` dengan error handling 401 yang jelas.

3. **Frontend Service** (`frontend/app.py`)
   - Menyediakan halaman web demo pada `/` yang memandu mahasiswa melakukan login
     dan memanggil data mata kuliah tanpa perlu menggunakan curl.
   - Endpoint `/api/login` dan `/api/courses` bertindak sebagai proxy ke dua
     layanan backend sehingga contoh lebih mudah dipresentasikan di kelas.

Ketiga layanan menggunakan secret dan algoritma yang sama (`HS256`) sehingga token
yang diterbitkan Auth Service dapat diverifikasi oleh Course Service dan dipakai
oleh Frontend.

Diagram sederhana alur autentikasi:

```
Client --(username/password)--> Auth Service --(JWT)--> Client --(Bearer Token)--> Course Service
   ^                                                                                             |
   |---------------------------------------------------------------------------------------------|
   Frontend menampilkan alur ini melalui antarmuka web interaktif.
```

## Persiapan Lingkungan

1. Pastikan Python 3.10+ terpasang.
2. Buat virtual environment (opsional tetapi dianjurkan):

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   .venv\Scripts\activate    # Windows
   ```

3. Pasang dependensi:

   ```bash
   pip install -r requirements.txt
   ```

## Menjalankan Layanan

Buka tiga terminal terpisah (atau gunakan tmux) sehingga masing-masing layanan dapat
berjalan bersamaan.

### 1. Buat file .env

Buat file `.env` di root proyek minimal berisi:

```
JWT_SECRET=change_this_in_production
```

### Variabel Lingkungan

- `JWT_SECRET` (wajib): secret untuk signing/verifikasi JWT (HS256). Simpan di file `.env` saat lokal.

### 2. Jalankan Auth Service

```bash
export FLASK_APP=auth_service/app.py
flask run --port 5001
```

Endpoint penting:
- `POST http://localhost:5001/auth/login` untuk mendapatkan JWT.
- `GET  http://localhost:5001/health` untuk health check.

### 3. Jalankan Resource Service

```bash
export FLASK_APP=resource_service/app.py
flask run --port 5002
```

Endpoint penting:
- `GET http://localhost:5002/items` (publik)
- `PUT http://localhost:5002/profile` (wajib header `Authorization: Bearer <token>`)
- `GET http://localhost:5002/health` untuk health check.

### 4. (Opsional) Jalankan Frontend Service

```bash
export FLASK_APP=frontend/app.py
flask run --port 5000
```

Endpoint penting:
- `GET http://localhost:5000/` menampilkan halaman demo.
- `POST http://localhost:5000/api/login` proxy ke Auth Service.
- `GET http://localhost:5000/api/courses` proxy ke Course Service.

## Contoh Alur Penggunaan (cURL sesuai TUGAS 1)

1. **Login → Dapatkan JWT**

   ```bash
   curl -s -X POST http://localhost:5001/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email":"user1@example.com","password":"pass123"}'
   ```

   Respons:

   ```json
   { "access_token": "<JWT>" }
   ```

2. **Akses publik /items** (tanpa JWT)

   ```bash
   curl -s http://localhost:5002/items
   ```

   Respons:

   ```json
   { "items": [ {"id":1,"name":"Keyboard Mechanical","price":550000}, ... ] }

3. **Akses terproteksi /profile** (wajib JWT)

   ```bash
   TOKEN="<paste_JWT_dari_langkah_login>"
   curl -s -X PUT http://localhost:5002/profile \
     -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"name":"Nama Baru"}'
   ```

   Contoh respons:

   ```json
   { "message": "Profile updated", "profile": { "name": "Nama Baru", "email": "user1@example.com" } }
   ```
   ```

   Nilai `exp` dan `iat` akan berbeda tergantung waktu pembuatan token.

3. **Alternatif melalui Frontend**: buka `http://localhost:5000/` dan ikuti dua
   langkah pada halaman untuk menampilkan data yang sama tanpa perintah terminal.

## Catatan 

- **Dekorator `require_jwt`** dapat dijadikan contoh reusable component yang bisa
  dipindahkan ke modul terpisah jika jumlah service bertambah.
- **In-memory user store** sengaja dibuat sederhana untuk fokus pada alur JWT.
  Pada implementasi nyata, gunakan database atau identity provider.
- **Konfigurasi rahasia** (`JWT_SECRET`) sebaiknya disimpan sebagai environment
  variable di deployment production.
- Materi Selanjut **API Gateway** , **Message Broker** sebagai materi
  lanjutan setelah mahasiswa memahami dasar autentikasi antar layanan.

Selamat belajar dan bereksperimen dengan microservices Flask! 🎓

---

## Ringkasan Endpoint & Skema (Singkat)

- POST `/auth/login` (publik)
  - Request JSON: `{ "email": "string", "password": "string" }`
  - 200: `{ "access_token": "<jwt>" }`
  - 401: `{ "error": "Invalid credentials" }`

- GET `/items` (publik)
  - 200: `{ "items": [ { "id": 1, "name": "string", "price": 12345 } ] }`

- PUT `/profile` (protected, Authorization: Bearer `<jwt>`)
  - Request JSON (minimal salah satu): `{ "name": "string", "email": "string" }`
  - 200: `{ "message": "Profile updated", "profile": { "name": "string", "email": "string" } }`
  - 401: `{ "error": "Missing or invalid Authorization header" }` / `{ "error": "Invalid token" }` / `{ "error": "Token expired" }`

## Postman (Alternatif dari cURL)

1. Collection variables: `authBase=http://localhost:5001`, `resourceBase=http://localhost:5002`, `token=` (kosong).
2. Request 1 — `POST {{authBase}}/auth/login` body JSON `{ "email": "mutnoball@gmail.com", "password": "pass123" }`.
   - Tests:
     ```javascript
     const data = pm.response.json();
     pm.collectionVariables.set('token', data.access_token || '');
     ```
3. Request 2 — `GET {{resourceBase}}/items` (tanpa auth).
4. Request 3 — `PUT {{resourceBase}}/profile` headers `Authorization: Bearer {{token}}`, body `{ "name": "Nama Baru" }`.
