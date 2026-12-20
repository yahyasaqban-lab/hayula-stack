# 🐉 Hayula Stack

One command to install, integrate, and launch the entire **HayulaLab local AI ecosystem** on **macOS, Linux, Windows, and Android/Termux**:

- **[Uta](https://github.com/yahyasaqban-lab/uta)** — AI coding agent (`:8765` API/Web, `:8650` A2A, 22 stdio MCP tools)
- **[Hayula Agents](https://github.com/yahyasaqban-lab/hayula-agents)** — Arabic-first autonomous agent (`:5050` Dashboard, parallel sub-agents)
- **[Local AI Studio](https://github.com/yahyasaqban-lab/local-ai-studio)** — Offline GGUF + Vision (`mmproj`) workbench for Android, iPhone, iPad, macOS & Windows (`:8080`)
- **`hayula-stack`** — Zero-dependency hardware detector, best-model recommender, health checker, and unified launcher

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
hayula-stack doctor       # Hardware report, best model pick, installed CLIs & live port status
hayula-stack recommend    # Best Ollama / GGUF models that fit your RAM & GPU
hayula-stack integrate    # Register Uta's 22 MCP tools into Hayula Agents
hayula-stack up           # Start Uta API (:8765), Uta A2A (:8650), and Hayula Dashboard (:5050)
hayula-stack status       # Live status across :8080, :11434, :3456, :8765, :8650, :5050
hayula-stack stop         # Stop background services started by `hayula-stack up`
```

### Connect to Local AI Studio (`:8080`)
```bash
hayula-stack up --base-url http://localhost:8080/v1
```

---

## 🎯 Hardware Model Tiers

| Hardware | Recommended Model (Ollama / GGUF) |
| :--- | :--- |
| Android / Termux / < 6 GB RAM | `qwen2.5:1.5b` / `Qwen2.5-1.5B-Instruct Q4_K_M` (~1.2 GB) |
| 6–12 GB RAM | `qwen2.5:3b` / `Qwen2.5-3B-Instruct Q4_K_M` (~2.2 GB) |
| 12–24 GB RAM | `qwen2.5:7b` / `Qwen2.5-7B-Instruct Q4_K_M` (~5.0 GB) |
| 24–48 GB RAM | `qwen3:14b` / `Qwen2.5-14B-Instruct Q4_K_M` (~9.5 GB) |
| 48+ GB RAM | `qwen3:32b` / `Qwen2.5-32B-Instruct Q4_K_M` (~19 GB) |

---

## License

MIT © HayulaLab
