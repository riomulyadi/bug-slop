<div align="center">

# `bug-slop`

**Skill Universal Anti-False-Positive & Anti-AI-Slop untuk AI Agent Bug Bounty (Fokus Web & API)**

[![Agent Skills](https://img.shields.io/badge/Agent_Skills-agentskills.io-111827?style=for-the-badge)](https://agentskills.io)
[![Compatibility](https://img.shields.io/badge/Kompatibel-Claude_%7C_Codex_%7C_Hermes_%7C_Cursor-2563EB?style=for-the-badge)](#instalasi-universal)
[![Python](https://img.shields.io/badge/Python-3.8%2B_(Zero_Deps)-10B981?style=for-the-badge)](#validator-statis-cli)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)](./LICENSE)

[English](./README.md) · **Bahasa Indonesia**

*Ubah AI agent Anda dari "pemuji temuan" menjadi Senior Triager yang skeptis.*  
*Disusun dari 7+ tahun pengalaman berburu celah Web & API (2019–2026) di HackerOne, Google VRP, Apple Security Bounty, dan Microsoft MSRC.*

</div>

---

## Latar Belakang: Krisis AI Slop di Bug Bounty

Sepanjang 2025–2026, ekosistem bug bounty dibanjiri **AI Slop** — laporan hasil LLM yang bahasanya tampak rapi, tetapi isinya halusinasi, teoritis, atau *false positive*. Dampaknya nyata: `curl` menghentikan program bounty di HackerOne, Google OSS VRP mengetatkan/menjeda intake, serta HackerOne dan Apple menerapkan batas kuota pelaporan dan penalti sinyal yang jauh lebih ketat.

Secara bawaan, AI agent memiliki **bias konfirmasi**:
- Mudah menyebut temuan sebagai `Critical` hanya karena melihat HTTP `200 OK` tanpa mengecek isi body JSON (`{"success": false}`).
- Menandai potongan kode statis tanpa memeriksa *middleware* autentikasi atau sanitasi framework di hulu.
- Melaporkan jebakan klasik (`ACAO: *`, *pingback* webhook eksternal biasa, IDOR data publik, *missing headers*, GraphQL introspection) dengan narasi berlebihan khas LLM.

**`bug-slop` menghentikan masalah ini sebelum Anda menekan tombol Submit.** Skill ini mengikuti standar terbuka `agentskills.io` dan menerapkan prinsip **"Guilty Until Proven Valid"** di dalam Claude Code, OpenAI Codex, Hermes Agent, Cursor, maupun Antigravity.

---

## Perbandingan: Tanpa vs. Dengan `bug-slop`

| Aspek | AI Agent Bawaan | AI Agent + `bug-slop` |
| :--- | :--- | :--- |
| **Sikap Awal** | Cenderung membenarkan hipotesis bug Anda | Menganggap *false positive* / *intended behavior* sampai terbukti |
| **Cek HTTP `200 OK`** | Menganggap `200 OK` = eksploitasi berhasil | Memeriksa body verbatim, mendeteksi *soft-200 JSON error* & parameter diabaikan |
| **Bukti BOLA / IDOR** | Menerima uji coba 1 akun saja | Mewajibkan **Two-Account Rule** (kontrol Akun A vs. Akun B) |
| **Noise CORS / SSRF** | Melaporkan `ACAO: *` atau ping webhook eksternal | Langsung menggugurkan CORS tanpa kredensial & fitur fetch eksternal biasa |
| **Kebersihan Laporan** | Penuh basa-basi LLM & rawan bocor JWT aktif | Memangkas frasa AI slop & mendeteksi token/cookie yang belum disensor via CLI |
| **Keputusan Akhir** | Saran yang mengambang | 3 status tegas: **`REJECT`**, **`HOLD`**, atau **`PASS`** |

---

## Protokol Falsifikasi 6-Gate

Setiap kandidat temuan wajib melewati 6 gerbang pemeriksaan berurutan:

```mermaid
flowchart LR
    IN["Kandidat Temuan / Draf"] --> G1["Gate 1<br/>Scope & Fitur<br/>Bawaan"]
    G1 --> G2["Gate 2<br/>Anti-Halusinasi<br/>& Bukti Verbatim"]
    G2 --> G3["Gate 3<br/>Kontrol vs. Tes<br/>(2 Akun / Diff)"]
    G3 --> G4["Gate 4<br/>Security Boundary<br/>& Dampak Nyata"]
    G4 --> G5["Gate 5<br/>Jebakan FP Web/API<br/>& Aturan VRP"]
    G5 --> G6["Gate 6<br/>Repro, Redaksi<br/>& Anti-Slop CLI"]

    G6 --> V1["REJECT<br/>False Positive / Slop"]
    G6 --> V2["HOLD<br/>Butuh Bukti Tambahan"]
    G6 --> V3["PASS<br/>Siap Review Peneliti"]

    style V1 fill:#7f1d1d,color:#ffffff,stroke:#ef4444
    style V2 fill:#78350f,color:#ffffff,stroke:#f59e0b
    style V3 fill:#064e3b,color:#ffffff,stroke:#10b981
```

---

## Instalasi Universal

`bug-slop` mematuhi standar **[Agent Skills (`agentskills.io`)](https://agentskills.io)** dengan *progressive disclosure* (`SKILL.md` hanya ~1.700 token; file referensi mendalam dimuat hanya saat diperlukan).

### Cara 1: Instalasi 1 Baris (`npx skills`)

```bash
npx skills add riomulyadi/bug-slop
```

### Cara 2: Clone / Salin Manual per AI Agent

| AI Agent | Direktori Skill Global | Direktori Per-Proyek |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/skills/bug-slop` | `.claude/skills/bug-slop` |
| **OpenAI Codex / Antigravity / OpenCode** | `~/.agents/skills/bug-slop` | `.agents/skills/bug-slop` |
| **Hermes Agent** | `~/.hermes/skills/bug-slop` | *(direktori skill Hermes)* |
| **Cursor** | `~/.cursor/skills/bug-slop` | `.agents/skills/bug-slop` |

<details>
<summary><b>Perintah Windows PowerShell</b></summary>

```powershell
git clone https://github.com/riomulyadi/bug-slop.git

# OpenAI Codex / Antigravity / Universal .agents
Copy-Item -Recurse .\bug-slop "$HOME\.agents\skills\bug-slop"

# Claude Code
Copy-Item -Recurse .\bug-slop "$HOME\.claude\skills\bug-slop"

# Hermes Agent
Copy-Item -Recurse .\bug-slop "$HOME\.hermes\skills\bug-slop"
```

</details>

<details>
<summary><b>Perintah Linux / macOS</b></summary>

```bash
git clone https://github.com/riomulyadi/bug-slop.git

# OpenAI Codex / Antigravity / Universal .agents
cp -r bug-slop ~/.agents/skills/bug-slop

# Claude Code (dipanggil lewat /bug-slop)
cp -r bug-slop ~/.claude/skills/bug-slop

# Hermes Agent
cp -r bug-slop ~/.hermes/skills/bug-slop
```

</details>

---

## Cara Menggunakan

### 1. Di Dalam AI Agent (Claude, Codex, Hermes, Cursor, Antigravity)

```text
Gunakan skill bug-slop untuk menguji temuan BOLA di endpoint GET /api/v2/invoices/{id} ini.
Uji semua asumsi dan beri tahu apakah ini valid, false positive, atau bukti apa yang masih kurang untuk target HackerOne.
```

### 2. Validator Statis CLI (`scripts/check_slop.py`)

Jalankan script Python 3.8+ tanpa dependensi eksternal ini secara langsung atau otomatis dari AI agent:

```bash
# Uji coba pada contoh laporan AI-slop bawaan
python scripts/check_slop.py examples/sample-slop-report.md --platform hackerone

# Uji coba pada contoh laporan BOLA 2-akun yang bersih
python scripts/check_slop.py examples/sample-clean-bola.md --platform msrc

# Output JSON terstruktur untuk integrasi pipeline / AI agent
python scripts/check_slop.py draf.md --platform vdp-id --json

# Pipe langsung dari stdin
cat draf.md | python scripts/check_slop.py --stdin --platform google
```

| Exit Code | Verdict | Arti |
| :---: | :--- | :--- |
| `0` | `READY_FOR_HUMAN_REVIEW` | Lolos pemeriksaan statis anti-slop; lanjut review akhir scope & duplikat oleh peneliti |
| `1` | `NEEDS_VERIFICATION` | Masih ada kekurangan bukti kontrol atau token/rahasia yang belum disensor |
| `2` | `REJECT_SLOP` | Terdeteksi *blocker* kuat *false positive* / AI slop — **jangan dikirim** |

---

## Profil `--platform` yang Didukung

| Flag | Fokus Validasi |
| :--- | :--- |
| `generic` | Pemeriksaan umum Web/API dan penyaringan *false positive* |
| `hackerone` | Aturan *scope/exclusion*, kesiapan *Agentic Triage (Hai)*, perlindungan *Signal* |
| `google` | Standar reproduksi Google VRP, *trust boundary*, pengingat *6-month acquisition blackout* |
| `msrc` | Kriteria *Microsoft Security Servicing* & validasi *Security Boundary* eksplisit |
| `apple` | Autentisitas versi/build terbaru Apple Security Bounty & disiplin kualitas laporan |
| `vdp-id` | VDP & program bug bounty perusahaan/instansi Indonesia (mendukung draf Bahasa Indonesia) |

---

## Etika & Disclaimer

- `bug-slop` dibuat murni sebagai **skill jaminan kualitas dan verifikasi anti-*false positive*** untuk melindungi reputasi peneliti dan mengurangi beban *noise* pada tim triage.
- Hanya gunakan untuk pengujian dalam *scope* program yang memiliki otorisasi resmi, serta patuhi kebijakan *responsible disclosure* dan NDA masing-masing program.
- Proyek independen (MIT License) dan tidak berafiliasi dengan HackerOne, Google, Apple, maupun Microsoft.

---

## Tool & Sumber Daya Pendamping

- **APIScope (Web App Gratis 100% Client-Side):** Parse OpenAPI/Swagger, Postman & HAR lokal di browser untuk memetakan prioritas BOLA/BFLA/Multi-Tenant dan Role Matrix interaktif — [riomulyadi.github.io/apiscope](https://riomulyadi.github.io/apiscope/) ([GitHub](https://github.com/riomulyadi/apiscope))
- **ReportCraft (Web App Gratis 100% Client-Side):** Sensor otomatis HTTP Burp Suite, audit draf langsung di browser, dan generator laporan 5 platform — [riomulyadi.github.io/reportcraft](https://riomulyadi.github.io/reportcraft/) ([GitHub](https://github.com/riomulyadi/reportcraft))
- **Field Checklist (Gratis), Pro Report/Triage Kit & Flagship Field Manual (Notion OS + PDF):** 12 pola studi kasus Web/API tersanitasi, Role Matrix OS, 5 template laporan Notion, dan 10 skrip negosiasi triage — [lynk.id/rioncool22](https://lynk.id/rioncool22)

---

## Penulis

Dibuat oleh **Rio Mulyadi Pulungan** ([@riomulyadi](https://github.com/riomulyadi)) — Web & API Bug Bounty Hunter sejak 2019.
