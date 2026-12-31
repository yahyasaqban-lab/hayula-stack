<p align="center">
  <img src="brand/banners/x-header.png" alt="Hayula AI Lab — Matter takes form." width="100%">
</p>

# Hayula Stack

**Matter takes form.** · **المادة تأخذ شكلها** — *Sovereign, local-first AI*

> **Guides:** [Quickstart (English)](QUICKSTART.md) · [دليل البدء السريع (العربية)](QUICKSTART.ar.md) · [Brand Kit](brand/README.md)

One command installs, integrates, and launches the **Hayula AI Lab** local-first AI stack on **macOS, Linux, Windows, and Android/Termux**:

- **[Uta](https://github.com/yahyasaqban-lab/uta)** — AI coding agent (`:8765` API/Web, `:8650` A2A, 27 stdio MCP tools, Playwright browser runtime, Siyaq compression, native deep-research)
- **[Hayula Agents](https://github.com/yahyasaqban-lab/hayula-agents)** — Arabic-first autonomous agent (`:5050` Dashboard, parallel sub-agents, 121 builtin skills, interactive Playwright runtime)
- **[Hayula Nabdh (هيولى نبض)](https://github.com/yahyasaqban-lab/hayula-nabdh)** — Mobile-first personal AI agent & Pulse PWA (`:8777` customizable widgets, Spaces, live Voice Avatar, Approvals & Hayula Network)
- **[Hayula Siyaq](https://github.com/yahyasaqban-lab/hayula-siyaq)** — Token compression engine (104 patterns across 11 categories) + SQLite bullet memory wired into Uta
- **[Local AI Studio](https://github.com/yahyasaqban-lab/local-ai-studio)** — Offline GGUF + Vision (`mmproj`) workbench for Android, iPhone, iPad, macOS & Windows (`:8080`)
- **[Hayula IDE](https://github.com/yahyasaqban-lab/hayula-ide)** — Custom VS Code fork with Hayula Gateway (`:3456`), Continue.dev, & Hayula Skills (Security Audit, Exploit PoC, Code Review, Arabic Assistant)
- **`hayula-stack`** — Zero-dependency hardware detector, best-model recommender, health checker, and unified launcher
- **[Hayula Brand Kit](brand/README.md)** — Canonical logos, 164-block Tabooq (`طابوق`) mascot sprites & GIFs, patterns, banners, and CSS/JSON tokens

<p align="center">
  <img src="brand/svg/four-part-bar.svg" alt="" width="100%" height="6">
</p>

## 📸 Screenshots

| Uta + Hayula Stack on Android (Termux · 106 tok/s) | Hayula Dashboard (Arabic Mobile) |
| :---: | :---: |
| ![Uta running on Android Termux](screenshots/termux-uta-live.jpg) | ![Hayula Dashboard Mobile](screenshots/hayula-dashboard-mobile.jpg) |

![Hayula Dashboard Desktop Settings](screenshots/hayula-dashboard-desktop.jpg)

---

## ⚡ One-Command Install

```bash
# macOS / Linux / Android (Termux)
curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.sh | bash
```

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.ps1 | iex
```

---

## 🚀 Usage

```bash
hayula-stack              # Open interactive launcher menu (Uta, Hayula, Dashboard, Tokens, Doctor)
hayula-stack auto         # Zero-config: detect hardware, install/start Ollama, pull best model & launch all
hayula-stack doctor       # Hardware report, best model pick, installed CLIs & live port status
hayula-stack recommend    # Best Ollama / GGUF models that fit your RAM & GPU
hayula-stack secrets      # Set Telegram/Discord bot tokens & cloud API keys (mode 0600)
hayula-stack policy       # Show deterministic policy, hard budgets & audit log (`--check "<cmd>"`)
hayula-stack integrate    # Register Uta's 27 MCP tools into Hayula Agents
hayula-stack up           # Start Uta API (:8765), Uta A2A (:8650), and Hayula Dashboard (:5050)
hayula-stack status       # Live status across :8080, :11434, :3456, :8765, :8650, :5050 (+ Dashboard link)
hayula-stack update       # Update Uta, Hayula Agents, and hayula-stack together
hayula-stack stop         # Stop background services started by `hayula-stack up`
```

### Connect to Local AI Studio (`:8080`)
```bash
hayula-stack up --base-url http://localhost:8080/v1
```

---

## 🌐 Service Ports (`127.0.0.1:<port>`)

| Service | Address | Role |
| :--- | :--- | :--- |
| **Local AI Studio** | `http://127.0.0.1:8080/v1` | Offline GGUF + Vision OpenAI-compatible server |
| **Ollama** | `http://127.0.0.1:11434` | Local LLM server (auto-installed by `hayula-stack auto`) |
| **Hayula IDE Gateway** | `http://127.0.0.1:3456/v1` | Hayula IDE FastAPI router |
| **Uta API / Web IDE** | `http://127.0.0.1:8765` | Uta coding agent API, `/v1` proxy & Web UI |
| **Uta A2A Server** | `http://127.0.0.1:8650` | Agent-to-agent HTTP endpoint (`/agent.json`, `/a2a/tasks`) |
| **Hayula Dashboard** | `http://127.0.0.1:5050` | Arabic-first agent web UI (auto-prints `#token=...` link) |
| **Hayula Nabdh (Pulse)** | `http://127.0.0.1:8777` | Mobile-first personal AI PWA (widgets, Spaces, voice avatar, approvals) |

---

## 🎯 Hardware Model Tiers

| Hardware | Recommended Model (Ollama / GGUF) |
| :--- | :--- |
| Android / Termux / < 6 GB RAM | `qwen2.5:1.5b` / `Qwen2.5-1.5B-Instruct Q4_K_M` (~1.2 GB) |
| 6–12 GB RAM | `qwen2.5:3b` / `Qwen2.5-3B-Instruct Q4_K_M` (~2.2 GB) |
| 12–24 GB RAM | `qwen2.5:7b` / `Qwen2.5-7B-Instruct Q4_K_M` (~5.0 GB) |
| 24–48 GB RAM | `qwen3:14b` / `Qwen3-14B Q4_K_M` (~9.5 GB) |
| 48+ GB RAM | `qwen3:32b` / `Qwen3-32B Q4_K_M` (~20 GB) |

---

## 📱 Mobile Guide: Android vs. iOS

### Android (Termux) — Full Native Stack
Run the one-command installer right inside **Termux**. It detects Termux automatically, installs `python`, `curl`, and `unzip` via `pkg`, picks a phone-friendly model (`qwen2.5:1.5b`), links Uta + Hayula Agents, and opens the interactive menu.

### iOS (iPhone & iPad)
Stock iOS does not have a true Termux equivalent (Apple restricts background daemons and JIT). Recommended setup:
1. Run offline GGUF + Vision models natively on **iPhone/iPad** with **[Local AI Studio](https://github.com/yahyasaqban-lab/local-ai-studio)** (`apple/` SwiftUI + Metal GPU).
2. Host `hayula-stack` on a **Mac, PC, Linux box, or Android (Termux)** and connect from your iPhone via:
   - **Local AI Studio Agents Hub** over LAN (`hayula dashboard --host <LAN-IP>`, Uta `:8765`, Uta A2A `:8650`).
   - **Telegram Bot** (configure in `hayula-stack` → option `7`) to control your agents from anywhere.
   - *(Lightweight alternative: `a-Shell` from the App Store can run simple Python client scripts, while `iSH` is too slow for local LLM servers.)*

---

## 🛡️ Security & Architecture Roadmap

1. **Deterministic Policy Outside the Model**: LLMs propose actions; code outside the model enforces allow/deny rules (`shell_safety.py`, `perm_cards.py`, Hayula approval policy).
2. **Isolated Target Sandboxes**: Run untrusted terminal/code tasks in isolated containers (`hayula --sandbox`).
3. **Run Budgets & Audit Trails**: Track token/time/step caps (`uta` session meter + `hayula-agents` JSONL traces).
4. **Multi-Model Routing**: Route fast tool calls to **Local AI Studio (`:8080`)** / **Ollama (`:11434`)** and heavy planning/security tasks to specialized models or **Hayula IDE Gateway (`:3456`)**.

---

## License

MIT © Hayula AI Lab

<p align="center">
  <img src="brand/gif/tabooq-walk-dark.gif" alt="Tabooq walking" width="208">
</p>
