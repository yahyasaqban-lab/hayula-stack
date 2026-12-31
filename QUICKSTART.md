# Hayula AI Lab — Hayula Stack Quickstart

> **Matter takes form.** · Sovereign, local-first AI · العربية: [QUICKSTART.ar.md](QUICKSTART.ar.md)

Install and run local AI models and coding agents on your own machine in minutes.

---

## 1. macOS / Linux

Open **Terminal** and paste:

```bash
curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.sh | bash
```

It automatically:
- Installs **Uta**, **Hayula Agents**, and **`hayula-stack`**
- Detects your RAM & GPU and installs/downloads the **best local model**
- Connects all 27 coding tools between Uta and Hayula
- Starts all services (`:8765`, `:8650`, `:5050`) and prints the Dashboard link
- Opens the interactive launcher menu (`hayula-stack`)

---

## 2. Windows

Open **PowerShell** and paste:

```powershell
irm https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.ps1 | iex
```

Python 3.13 and Ollama are installed automatically via `winget` if missing.

---

## 3. Android (Termux)

1. Install **Termux** (from F-Droid or GitHub Releases — avoid the outdated Play Store version).
2. Open Termux and paste:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.sh | bash
   ```
3. Copy the printed `http://127.0.0.1:5050/#token=...` link into your phone browser to open the **Hayula Dashboard**.
4. For the fastest offline models on Android, install **Local AI Studio** (`.apk`), load `Qwen2.5-1.5B-Instruct Q4_K_M`, turn on its **Provider Server (`:8080`)**, and run:
   ```bash
   hayula-stack up --base-url http://localhost:8080/v1
   ```

---

## 4. iPhone & iPad (iOS)

Stock iOS does not allow background Python daemons like Termux. The cleanest setup:

1. **Offline models on your iPhone/iPad:** Install **[Local AI Studio](https://github.com/yahyasaqban-lab/local-ai-studio)** (`apple/` SwiftUI app — uses Apple Metal GPU).
2. **Agent stack on your computer (or Android phone):** Run the installer from Section 1, 2, or 3 on a device on the same Wi-Fi.
3. **Connect from your iPhone:**
   - Start Hayula Dashboard on your computer's LAN IP: `hayula dashboard --host 192.168.1.25`
   - Paste the printed `http://192.168.1.25:5050/#token=...` URL into **Local AI Studio → Agents Hub**
   - Or control your agents from anywhere using a **Telegram Bot** (Section 5 below).

---

## 5. Adding a Telegram Bot Token (or Cloud API Keys)

1. Message **`@BotFather`** on Telegram → send `/newbot` → copy the token.
2. In your terminal, run:
   ```bash
   hayula-stack
   ```
3. Choose **`7) 🔑 Bot Tokens & API Keys`** and paste your token (input is hidden and stored safely in `~/.uta/secrets.env` with mode `0600`).

---

## Helpful Commands

| Command | What it does |
| :--- | :--- |
| `hayula-stack` | Open the interactive launcher menu |
| `hayula-stack doctor` | Hardware, CLIs, and live port health check |
| `hayula-stack recommend` | Show the best local models for your device |
| `hayula-stack status` | Check live services & print Dashboard link |
| `hayula-stack stop` | Stop all background services |
