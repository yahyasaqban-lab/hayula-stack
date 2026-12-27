# Claude Box vs Hayula — Gap Analysis (Verified Audit & Status Update)
**Original Generated:** 2026-12-19 · **Verified Audit & Implementation Update:** 2026-12-27
**Audited Against:** Mounted `yahyasaqban-lab` workspaces (`hayula-agents`, `uta`, `hayula-siyaq`, `hayula-nabdh`, `hayula-stack`) + GitHub API metadata (`local-ai-studio`, `hayula-ide`, `hayula-terminal`)

> [!IMPORTANT]
> **Status Summary (2026-12-27 — All Code & Housekeeping Items Closed):**
> 1. **Playwright Runtime Layer** shipped in both `hayula-agents` (`hayula/browser.py`, `browser_action`) and `uta` (`tools/browser.py`, `browser_action`, `browser_screenshot`, plus Playwright fallback in `tools/web.py`).
> 2. **hayula-siyaq Compression** expanded from 43 → **104 patterns** across 11 categories (with `preserve_newlines=True` and pytest coverage) and wired into `uta`'s agent loop (`siyaq_bridge.py`, `core.py`, `config.py`, `/siyaq`, `--no-siyaq`).
> 3. **Native deep-research Pipeline** wired into `uta`'s agent loop (`deep_research.py`, `deep_research` tool + MCP exposure, `/research`, `--research`) backed by parallel search/fetch and Siyaq evidence compression.
> 4. **All 4 Office Skills Have Bundled Scripts** in both `uta/skills/` and `hayula-agents/hayula/builtin_skills/`: `docx/scripts/validate.py`, `xlsx/scripts/recalc.py`, `pdf/scripts/validate.py`, and `pptx/scripts/validate.py`.
> 5. **Metadata & Docs Aligned** across `uta` (`core.py`, `skills/product-self-knowledge/references/facts.md`), `hayula-siyaq` (`README.md`, `compress.py`), and `hayula-stack` (`README.md`, `QUICKSTART.md`, `QUICKSTART.ar.md`) to **121 skills / 27 stdio MCP tools / 104 Siyaq patterns**.
> 6. **Gitea Mirror Helper** added at `hayula-stack/scripts/sync_gitea.sh` (supports `--dry-run`, SSH/HTTPS, per-repo filtering, and optional reverse mirror of `y7/hayula-terminal`).

---

## ⚠️ UPDATE — THIS DOC IS NOW SUPERSEDED

> **Bottom line up front:** Every 🔴 "critical gap" identified below has since been filled.
> The single "Hayula agent" became a 7-product local-AI platform. Read Section 11 for the
> current verified state; Sections 1–10 are preserved as the original Dec 2026 snapshot.

---

## 1. EXECUTIVE SUMMARY (ORIGINAL — Dec 2026)

| Metric | Claude Box | Hayula Agent | Gap |
|--------|-----------|--------------|-----|
| Total Skills | 66 | 11 | **55 missing** |
| Document Handling | 8 (docx/pdf/xlsx/pptx/file-reading/pdf-reading/frontend-design/product-self-knowledge) | 0 | ❌ Critical |
| Browser/Desktop Automation | 3 (computer-use/chrome-browser/built-in-browser) | 0 | ❌ Critical |
| Research | 1 (deep-research) | 0 | ❌ Critical |
| Meta/Skill Creation | 2 (skill-creator/mcp-builder) | 0 | ❌ Critical |
| Product Management Plugins | 8 | 0 | ⚠️ Low priority |
| Consumer/Convenience | 15+ | 0 | ⚠️ Low priority |
| Platform Widgets | 2 (android/iphone) | 0 | ⚠️ Low priority |
| Creative/Design | 5 (canvas-design/theme-factory/paint/algorithmic-art/web-artifacts-builder) | 0 | ⚠️ Medium |
| Agent Building | 1 (implied in plugins) | 1 (agent-builder) | ✅ Have |
| Core System | Various binaries/tools | 10 modules | ✅ Have |

**Bottom line (original):** Hayula has strong core infrastructure but is missing ALL consumer-facing skills that make Claude useful for everyday tasks. The biggest gaps are document handling, browser automation, and deep research.

---

## 2–10. HISTORICAL SNAPSHOT *(condensed reference)*

- **Original Critical Gaps (all now filled ✅):** `computer-use`, `deep-research`, `docx`/`pdf`/`xlsx`/`pptx`, `file-reading`, `skill-creator`.
- **Original High Priority Gaps (all now filled ✅):** `chrome-browser`/`built-in-browser`, `mcp-builder`, `frontend-design`/`canvas-design`/`web-artifacts-builder`, `google-workspace`, `video-making`, `memory-management`/`import-memory`.
- **Hayula Structural Advantages (still true ✅):** Local-first zero-cloud · no per-token cost · privacy on-premises · custom models (`qwen4`/`ds4flash`/Averroes/Rushd) · Arabic support via Averroes pipeline · CyberStrike 34 modules + CIS benchmarks · FFAM agent mesh · hardware diversity (M2 Ultra / M1 Max / Linux / Android Termux) · open source on Gitea/GitHub · proactive agents (Duet briefs, approval gates).

---

# 🚀 SECTION 11 — VERIFIED LIVE ECOSYSTEM STATE (2026-12-27)

## 11.1 Audit Verification: Original Claims vs. Verified State

| Claim | Verified Reality (2026-12-27) | Verdict |
|---|---|---|
| `hayula-agents` ships 121 builtin skills | 121 `SKILL.md` confirmed at `hayula/builtin_skills/` (and 121 in `uta/skills/`). | ✅ Verified |
| `docx`/`pdf`/`xlsx`/`pptx` all include bundled scripts | All 4 now bundle scripts in both repos: `docx/scripts/validate.py`, `xlsx/scripts/recalc.py`, `pdf/scripts/validate.py`, and `pptx/scripts/validate.py`. | ✅ Closed (2026-12-27) |
| `uta` stdio MCP tools | **27 stdio MCP tools** exposed (`browser_action`, `browser_screenshot`, `deep_research` added and docs aligned in `uta` + `hayula-stack`). | ✅ Verified |
| `hayula-siyaq` "95+ patterns" | Expanded from 43 → **104 regex patterns** across 11 categories (ANSI/control, build/test noise, Docker/K8s, git diffs, secrets/network, paths incl. Termux/macOS/Windows, stacktraces, JSON, logs/telemetry, tables, repeating noise) with `preserve_newlines=True` and pytest suite. | ✅ Closed (2026-12-27) |
| Ports: Uta `:8765` / A2A `:8650`, Dashboard `:5050`, Nabdh `:8777` | Verified directly in `server/api.py`, `a2a_server.py`, `hayula/dashboard/server.py`, `hayula-nabdh/app.py` + `nabdh.toml`. | ✅ Verified |
| `hayula-terminal` 404 on GitHub; `hayula-ide` ~77 MB & `local-ai-studio` on GitHub | Confirmed via `gh api`: terminal → 403/404; ide = 77,285 KB; `local-ai-studio` = 435 KB. | ✅ Verified |
| Interactive Playwright runtime | Full thread-safe interactive Playwright runtime shipped in both `hayula-agents` (`hayula/browser.py`) and `uta` (`tools/browser.py`). | ✅ Closed (2026-12-27) |

## 11.2 Ecosystem Inventory (Verified)

| Repo | Role | Ports / Surface |
|---|---|---|
| [uta](https://github.com/yahyasaqban-lab/uta) (v7.2.2) | AI coding agent platform: CLI, TUI, Web GUI, Tauri Desktop, VS Code/Chrome extensions, 121 skills (incl. all 4 office validator scripts), **27 stdio MCP tools**, Playwright runtime, Siyaq compression, Deep Research | API/Web `:8765` · A2A `:8650` |
| [hayula-agents](https://github.com/yahyasaqban-lab/hayula-agents) (v3.2.0) | Arabic-first autonomous agent: 121 builtin skills (incl. all 4 office validator scripts), parallel sub-agents, SQLite memory, Docker sandbox, MCP client, interactive Playwright runtime | Dashboard `:5050` |
| [hayula-nabdh](https://github.com/yahyasaqban-lab/hayula-nabdh) | Mobile-first personal agent + Pulse PWA + Flutter companion: widgets, Spaces, voice avatar, approval gates, loopback-first LAN security | Pulse PWA `:8777` |
| [hayula-siyaq](https://github.com/yahyasaqban-lab/hayula-siyaq) | Token compression (**104 active patterns**, 11 categories, `preserve_newlines`) + SQLite bullet memory (`remember.py`); wired into `uta` | Python library |
| [hayula-stack](https://github.com/yahyasaqban-lab/hayula-stack) | One-command installer, hardware detector, model recommender, shared deterministic `policy.py`, unified launcher, Gitea mirror sync helper (`scripts/sync_gitea.sh`) | Orchestration CLI |
| [local-ai-studio](https://github.com/yahyasaqban-lab/local-ai-studio) | Offline GGUF + Vision (`mmproj`) workbench (Android/iOS/macOS/Windows), `llama.cpp`-powered | `:8080` |
| [hayula-ide](https://github.com/yahyasaqban-lab/hayula-ide) | Custom VS Code / VSCodium fork v2.1.0 with Hayula Gateway, Continue.dev, Hayula Skills | `:3456` |

## 11.3 Remaining External Operational Step

1. **Run Gitea Mirror Sync on a host with `git.hayula.xyz` credentials:**
   ```bash
   # Preview sync plan
   ./scripts/sync_gitea.sh --dry-run

   # Execute over SSH (or pass --https with GITEA_TOKEN set)
   ./scripts/sync_gitea.sh
   ```
   Optional: add `--mirror-terminal-to-github` to mirror `y7/hayula-terminal` → `yahyasaqban-lab/hayula-terminal`.

---

*Archived in `hayula-stack/docs/CLAUDE_BOX_VS_HAYULA_AUDIT.md` as the verified ecosystem baseline.*
