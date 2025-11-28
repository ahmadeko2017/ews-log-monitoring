# EWS Log Monitoring – Elasticsearch & Python

Project ini merupakan contoh **Early Warning System (EWS)** sederhana berbasis log aplikasi yang tersimpan di **Elasticsearch**. Sistem ini melakukan:

- Query log secara periodik ke Elasticsearch
- Evaluasi beberapa _alert rule_:
  - Peningkatan **error 5xx** (error rate) di atas threshold
  - **Login gagal berulang** dari user / IP yang sama
  - **Transaksi dengan nominal tinggi** di atas batas tertentu
- Mengirim notifikasi ke _channel_ yang ditentukan  
  (saat ini: `console`, dapat dikembangkan ke Telegram, email, dsb.)

Project ini dirancang sebagai **portofolio Application Support & Automation Engineer**, menunjukkan kemampuan:

- Analisis log dan _proactive monitoring_
- Integrasi dengan Elasticsearch
- Desain sistem yang modular & extensible (rules dan notifier dapat ditambah)

---

## 🔧 Tech Stack

- **Bahasa**: Python 3.11
- **Log Storage**: Elasticsearch 7.x
- **Containerization**: Docker & docker-compose
- **CI/CD**: Jenkins (Jenkinsfile disertakan)
- **Library utama**:
  - `elasticsearch` – komunikasi dengan Elasticsearch
  - `python-dotenv` – load konfigurasi dari `.env`
  - `PyYAML` – konfigurasi berbasis YAML

---

## 🧩 Arsitektur Sederhana

Lihat file [`arsitektur-app.txt`](./arsitektur-app.txt) untuk penjelasan detail.

Ringkasan alur:

```text
[Elasticsearch] --> [ElasticsearchClient] --> [Rules Engine] --> [Notifier]
                                              | error_rate_rule
                                              | login_failure_rule
                                              | high_value_tx_rule
```

---

## ⚙️ Konfigurasi

- `.env`  
  Berisi konfigurasi sensitif seperti URL dan credential Elasticsearch.  
  Contoh dapat dilihat di `.env.example`.
- `config/settings.yml`  
  Berisi konfigurasi umum dan threshold rule.  
  Contoh dapat dilihat di `config/settings.example.yml`.

---

## 🚀 Cara Menjalankan Secara Lokal (Tanpa Docker)

### 1. Prasyarat

- Python 3.11+
- Akses ke cluster Elasticsearch (misal: `http://localhost:9200`)
- Disarankan menggunakan virtual environment

### 2. Setup

```bash
git clone https://github.com/<username>/ews-log-monitoring.git
cd ews-log-monitoring

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Konfigurasi

```bash
cp .env.example .env
cp config/settings.example.yml config/settings.yml
```

Sesuaikan:
- `ES_URL`, `ES_USERNAME`, `ES_PASSWORD` di `.env`
- `index_pattern`, `lookback_minutes`, dan nilai threshold di `settings.yml`.
- Aktifkan channel notifikasi yang diinginkan di `settings.yml > notifier.channels`
  (misal: `["console", "telegram"]`), lalu isi `TELEGRAM_BOT_TOKEN` dan
  `TELEGRAM_CHAT_ID` di `.env` jika memilih Telegram.

### 4. Jalankan

```bash
python -m src.main

# Mode loop (jalan terus dengan jeda 2 menit, window 10 menit)
python -m src.main --loop --interval 120 --lookback-minutes 10

# Mode dry-run (hanya log, tidak kirim notifikasi)
python -m src.main --dry-run
```

Script akan:
- Melakukan query log ke Elasticsearch untuk window waktu `lookback_minutes`
- Menjalankan semua rules
- Menampilkan alert di console bila ada kondisi yang terpicu
- Mengirim alert ke channel tambahan (mis. Telegram) jika diaktifkan

---

## 🐳 Menjalankan dengan Docker & docker-compose

Pastikan Docker & docker-compose sudah terinstal.

```bash
cp .env.example .env
docker-compose up --build
```

- Service `elasticsearch` akan berjalan di port `9200` pada host.
- Service `app` akan memanggil Elasticsearch sesuai `ES_URL` di `.env`  
  (default `http://elasticsearch:9200` di jaringan internal docker).

Untuk menghentikan:

```bash
docker-compose down
```

---

## 🔁 Integrasi dengan Jenkins

Repo ini menyertakan `Jenkinsfile` berbasis deklaratif yang melakukan:

1. **Checkout** source
2. **Setup Python** dan instal dependencies
3. **Static check** sederhana menggunakan `python -m compileall src`
4. **Docker build** image `ews-log-monitoring:latest`
5. Mengarsipkan file `arsitektur-app.txt` sebagai artefak

Anda dapat menambahkan stage lain (misalnya unit test, push image ke registry) sesuai kebutuhan.

---

## 🧪 Pengembangan & Testing

- Folder `src/` berisi kode utama (config, client Elasticsearch, rules, dan notifier).
- Folder `tests/` disiapkan sebagai tempat unit test.
- Rule baru dapat dibuat dengan menurunkan kelas dari `BaseRule` di `src/rules/base_rule.py`.

### Notifikasi Telegram (opsional)

1. Aktifkan channel `telegram` di `config/settings.yml` pada blok `notifier.channels`.
2. Isi variabel lingkungan berikut di `.env`:
   - `TELEGRAM_BOT_TOKEN`
   - `TELEGRAM_CHAT_ID`
   - Opsional: `TELEGRAM_PARSE_MODE` (`Markdown`/`HTML`)
3. Jalankan aplikasi seperti biasa; alert akan dikirim ke chat yang ditentukan.

---

## 💡 Ide Improvement Lanjutan

Beberapa pengembangan yang dapat Anda lakukan untuk memperkaya portofolio:

1. **Notifier tambahan**
   - Integrasi ke Telegram, Slack, Microsoft Teams, atau email.
   - Tambahkan modul `telegram_notifier.py` yang membaca token dan chat ID dari `.env`.

2. **Dashboard sederhana**
   - Buat web dashboard kecil (misal dengan FastAPI + template atau React) untuk menampilkan riwayat alert.

3. **Konfigurasi rules via YAML**
   - Saat ini threshold ada di `settings.yml`, Anda dapat mengembangkan menjadi:
     - File `alert_rules.yml` yang mendefinisikan:
       - Rule name
       - Enabled/disabled
       - Threshold
       - Query filter spesifik

4. **Scheduling / Service mode**
   - Jalankan `run_once()` secara periodik, misal:
     - Cron di host
     - Loop dengan `time.sleep()` di dalam container
     - Kubernetes CronJob untuk skala lebih besar

5. **Observability untuk EWS itu sendiri**
   - Ekspos metrics (jumlah alert, latency query ke Elasticsearch, dsb.) 
     menggunakan Prometheus exporter atau log internal baru.

6. **Dataset simulasi**
   - Tambahkan script generator log dummy untuk dev/testing, sehingga project ini sepenuhnya _self-contained_.

Dengan melakukan improvement di atas, project ini akan menjadi showcase yang sangat kuat untuk peran:
- Application Support Engineer
- Site Reliability / Monitoring
- Automation & Tooling Engineer
