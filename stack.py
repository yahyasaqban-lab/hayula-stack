#!/usr/bin/env python3
"""hayula-stack — Unified installer, hardware recommender & launcher for:
  • Uta (coding agent: :8765 API/Web, :8650 A2A, stdio MCP)
  • Hayula Agents (Arabic-first autonomous agent: :5050 Dashboard)
  • Hayula Nabdh / Pulse (mobile-first personal agent & Spaces PWA: :8777)
  • Local AI Studio / Ollama (local LLM provider: :8080 / :11434)

Zero third-party dependencies — stdlib Python 3.9+ only.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

VERSION = "1.1.0"

HOME = Path.home()
STACK_HOME = Path(os.environ.get("HAYULA_STACK_HOME", str(HOME / ".hayula-stack")))
PID_DIR = STACK_HOME / "pids"

SERVICES = {
    "local_ai_studio": ("Local AI Studio", "http://127.0.0.1:8080/v1/models", 8080),
    "ollama": ("Ollama", "http://127.0.0.1:11434/api/tags", 11434),
    "hayula_gateway": ("Hayula Gateway", "http://127.0.0.1:3456/v1/models", 3456),
    "uta_api": ("Uta API / Web", "http://127.0.0.1:8765/api/health", 8765),
    "uta_a2a": ("Uta A2A Server", "http://127.0.0.1:8650/health", 8650),
    "hayula_dash": ("Hayula Dashboard", "http://127.0.0.1:5050/", 5050),
    "hayula_nabdh": ("Hayula Nabdh", "http://127.0.0.1:8777/api/auth/status", 8777),
}


def detect_hardware() -> dict:
    """Detect OS, architecture, CPU cores, total RAM (GB), and GPU hint."""
    os_name = platform.system().lower()
    is_termux = bool(os.environ.get("TERMUX_VERSION") or "com.termux" in os.environ.get("PREFIX", ""))
    if is_termux:
        os_name = "termux"
    arch = platform.machine().lower()
    cpus = os.cpu_count() or 1
    ram_gb = 8.0

    try:
        if os_name == "darwin":
            out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True, timeout=5).strip()
            ram_gb = int(out) / (1024 ** 3)
        elif os_name in ("linux", "termux"):
            with open("/proc/meminfo", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        ram_gb = kb / (1024 ** 2)
                        break
        elif os_name == "windows":
            out = subprocess.check_output(
                ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"],
                text=True,
                timeout=8,
            ).strip()
            ram_gb = int(out) / (1024 ** 3)
    except Exception:
        pass

    gpu = "CPU"
    if os_name == "darwin" and "arm" in arch:
        gpu = "Apple Metal (Unified Memory)"
    elif shutil.which("nvidia-smi"):
        gpu = "NVIDIA CUDA"
    elif shutil.which("rocm-smi"):
        gpu = "AMD ROCm"

    return {
        "os": os_name,
        "arch": arch,
        "cpus": cpus,
        "ram_gb": round(ram_gb, 1),
        "gpu": gpu,
        "is_termux": is_termux,
    }


def recommend_models(hw: dict) -> list[dict]:
    """Recommend best local GGUF / Ollama models that fit the detected machine."""
    ram = hw["ram_gb"]
    if hw["is_termux"] or ram < 6:
        return [
            {"tier": "best", "ollama": "qwen2.5:1.5b", "gguf": "Qwen2.5-1.5B-Instruct Q4_K_M", "ram": "~1.2 GB", "why": "Fastest balanced model for phones / low-RAM devices"},
            {"tier": "tiny", "ollama": "smollm2:1.7b", "gguf": "SmolLM2-1.7B-Instruct Q4_K_M", "ram": "~1.1 GB", "why": "Very light and responsive on mobile CPU"},
            {"tier": "code", "ollama": "qwen2.5-coder:1.5b", "gguf": "Qwen2.5-Coder-1.5B Q4_K_M", "ram": "~1.2 GB", "why": "Best tiny coding model"},
        ]
    if ram < 12:
        return [
            {"tier": "best", "ollama": "qwen2.5:3b", "gguf": "Qwen2.5-3B-Instruct Q4_K_M", "ram": "~2.2 GB", "why": "Strong Arabic + English + tool calling on 8 GB RAM"},
            {"tier": "code", "ollama": "qwen2.5-coder:3b", "gguf": "Qwen2.5-Coder-3B Q4_K_M", "ram": "~2.2 GB", "why": "Great coding speed on 8 GB laptops"},
            {"tier": "chat", "ollama": "llama3.2:3b", "gguf": "Llama-3.2-3B-Instruct Q4_K_M", "ram": "~2.2 GB", "why": "Reliable general assistant"},
        ]
    if ram < 24:
        return [
            {"tier": "best", "ollama": "qwen2.5:7b", "gguf": "Qwen2.5-7B-Instruct Q4_K_M", "ram": "~5.0 GB", "why": "Sweet spot for 16 GB RAM: Arabic, English & tool calling"},
            {"tier": "code", "ollama": "qwen2.5-coder:7b", "gguf": "Qwen2.5-Coder-7B Q4_K_M", "ram": "~5.0 GB", "why": "Top 7B coding model for Uta"},
            {"tier": "vision", "ollama": "gemma3:4b", "gguf": "Gemma-3-4B-it Q4_K_M + mmproj", "ram": "~3.5 GB", "why": "Great multimodal/vision option"},
        ]
    if ram < 48:
        recs = [
            {"tier": "best", "ollama": "qwen3:14b", "gguf": "Qwen3-14B Q4_K_M", "ram": "~9.5 GB", "why": "Strong reasoning, coding & Arabic on 24–32 GB RAM"},
            {"tier": "code", "ollama": "qwen2.5-coder:14b", "gguf": "Qwen2.5-Coder-14B Q4_K_M", "ram": "~9.5 GB", "why": "High-accuracy local coding agent brain"},
        ]
        if ram >= 32:
            recs.append({"tier": "heavy", "ollama": "qwen3:32b", "gguf": "Qwen3-32B Q4_K_M", "ram": "~20 GB", "why": "Maximum quality with 32 GB+ unified memory"})
        else:
            recs.append({"tier": "vision", "ollama": "gemma3:12b", "gguf": "Gemma-3-12B-it Q4_K_M + mmproj", "ram": "~8 GB", "why": "Multimodal/vision model that leaves headroom on 24 GB"})
        return recs
    return [
        {"tier": "best", "ollama": "qwen3:32b", "gguf": "Qwen3-32B Q4_K_M", "ram": "~20 GB", "why": "Best balance of speed, coding, Arabic & tool calling"},
        {"tier": "code", "ollama": "qwen2.5-coder:32b", "gguf": "Qwen2.5-Coder-32B Q4_K_M", "ram": "~19 GB", "why": "Flagship local coding model for Uta"},
        {"tier": "heavy", "ollama": "llama3.3:70b", "gguf": "Llama-3.3-70B-Instruct Q4_K_M", "ram": "~42 GB", "why": "Top-tier local reasoning on 48–64+ GB machines"},
    ]


def check_url(url: str, timeout: float = 1.5) -> bool:
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout):
            return True
    except Exception:
        return False


def cmd_recommend(_args) -> int:
    hw = detect_hardware()
    recs = recommend_models(hw)
    print(f"\n🖥️  Hardware: {hw['os']} ({hw['arch']}) · {hw['cpus']} cores · {hw['ram_gb']} GB RAM · {hw['gpu']}\n")
    print("🎯 Recommended Local Models:")
    for r in recs:
        print(f"  [{r['tier']:<6}] {r['ollama']:<22} {r['ram']:<10} — {r['why']}")
        print(f"           GGUF (Local AI Studio): {r['gguf']}")
    print(f"\n💡 To pull the top pick with Ollama:  ollama pull {recs[0]['ollama']}\n")
    return 0


def cmd_status(_args) -> int:
    print("\n📡 Hayula Stack Service Status:")
    print("  " + "─" * 52)
    for key, (label, url, port) in SERVICES.items():
        up = check_url(url)
        dot = "🟢 online " if up else "⚪ offline"
        print(f"  {label:<20} :{port:<5}  {dot}  ({url})")
    dash_url = _find_hayula_url()
    if dash_url and check_url(SERVICES["hayula_dash"][1]):
        print(f"\n  🔗 Open Hayula Dashboard: {dash_url}")
    if check_url(SERVICES["hayula_nabdh"][1]):
        print("  📱 Open Hayula Nabdh (Pulse PWA): http://127.0.0.1:8777")
    print()
    return 0


def cmd_doctor(_args) -> int:
    hw = detect_hardware()
    recs = recommend_models(hw)
    print(f"\n🩺 Hayula Stack Doctor v{VERSION}")
    print("  " + "─" * 52)
    print(f"  OS / Arch       : {hw['os']} / {hw['arch']} ({hw['cpus']} cores, {hw['ram_gb']} GB RAM)")
    print(f"  Accelerator     : {hw['gpu']}")
    print(f"  Best Local Model: {recs[0]['ollama']} ({recs[0]['gguf']})")
    print("\n  CLIs Installed:")
    for tool in ("python3", "git", "curl", "ollama", "uta", "hayula", "nabdh"):
        found = shutil.which(tool)
        if not found and tool == "nabdh" and _find_nabdh_cmd():
            found = "local checkout"
        print(f"    {tool:<12}: {'✓ ' + found if found else '— missing'}")
    cmd_status(None)
    return 0


def cmd_integrate(_args) -> int:
    """Wire Uta MCP tools into Hayula Agents and link shared config."""
    uta = shutil.which("uta")
    if not uta:
        print("✗ `uta` command not found. Run install.sh / install.ps1 first.")
        return 1
    rc = subprocess.call([uta, "integrate"])
    if rc == 0:
        print("✅ Integrated Uta MCP tools into Hayula Agents config!")
    return rc


def _ensure_private_dir(path: Path) -> None:
    """Create `path` readable only by the current user (logs hold dashboard tokens)."""
    path.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(path, 0o700)
    except OSError:
        pass


def _start_bg(name: str, cmd: list[str], env: dict | None = None) -> None:
    _ensure_private_dir(PID_DIR)
    log_path = PID_DIR / f"{name}.log"
    fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.chmod(log_path, 0o600)  # tighten logs created by older versions
    except OSError:
        pass
    with os.fdopen(fd, "ab") as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=log, env=env, start_new_session=True)
    record = {"pid": proc.pid, "exe": Path(cmd[0]).name}
    (PID_DIR / f"{name}.pid").write_text(json.dumps(record), encoding="utf-8")
    print(f"  ▶ Started {name} (PID {proc.pid}) — log: {log_path}")


def _find_hayula_url() -> str | None:
    """Extract the latest http://.../#token=... URL from the background hayula-dashboard log."""
    import re
    log_path = PID_DIR / "hayula-dashboard.log"
    if not log_path.is_file():
        return None
    try:
        text = log_path.read_text(encoding="utf-8", errors="replace")
        matches = re.findall(r"http://127\.0\.0\.1:\d+/#token=[A-Za-z0-9_-]+", text)
        return matches[-1] if matches else None
    except OSError:
        return None


def _find_nabdh_cmd(lan: bool = False, port: int = 8777) -> list[str] | None:
    """Locate the Hayula Nabdh CLI or local repository entrypoint (never binds 0.0.0.0)."""
    extra = ["--lan"] if lan else ["--host", "127.0.0.1"]
    nabdh = shutil.which("nabdh")
    if nabdh:
        return [nabdh, "serve", *extra, "--port", str(port)]
    candidates = []
    env_dir = os.environ.get("HAYULA_NABDH_DIR")
    if env_dir:
        candidates.append(Path(env_dir) / "app.py")
    candidates.extend([
        Path(__file__).resolve().parent.parent / "hayula-nabdh" / "app.py",
        HOME / "hayula-nabdh" / "app.py",
        STACK_HOME / "hayula-nabdh" / "app.py",
    ])
    for app_py in candidates:
        if app_py.is_file():
            return [sys.executable, str(app_py), "--headless", *extra, "--port", str(port)]
    return None


def cmd_up(args) -> int:
    env = os.environ.copy()
    uta = shutil.which("uta")
    hayula = shutil.which("hayula")
    if args.base_url:
        env["OPENAI_BASE_URL"] = args.base_url
    if uta and not check_url(SERVICES["uta_api"][1]):
        api_cmd = [uta, "api"]
        if args.base_url:
            api_cmd += ["--base-url", args.base_url]
        if args.model:
            api_cmd += ["--model", args.model]
        _start_bg("uta-api", api_cmd, env=env)
    if uta and not check_url(SERVICES["uta_a2a"][1]):
        _start_bg("uta-a2a", [uta, "a2a"], env=env)
    if hayula and not check_url(SERVICES["hayula_dash"][1]):
        _start_bg("hayula-dashboard", [hayula, "dashboard"], env=env)
        import time
        for _ in range(8):
            if _find_hayula_url():
                break
            time.sleep(0.5)
    use_lan = bool(getattr(args, "lan", False))
    nabdh_cmd = _find_nabdh_cmd(lan=use_lan, port=8777)
    if nabdh_cmd and not check_url(SERVICES["hayula_nabdh"][1]):
        _start_bg("hayula-nabdh", nabdh_cmd, env=env)
    dash_url = _find_hayula_url()
    if dash_url:
        print(f"\n  🔗 Hayula Dashboard link (with auto-token):\n     {dash_url}")
    if nabdh_cmd or check_url(SERVICES["hayula_nabdh"][1]):
        note = " (private LAN IP + API key enforced)" if use_lan else " (localhost only)"
        print(f"  📱 Hayula Nabdh (Pulse PWA): http://127.0.0.1:8777{note}")
    print("\n✅ Stack launch triggered. Check status with:  hayula-stack status\n")
    return 0


# Executable names `_start_bg` launches, used to check PID files written before
# they recorded the executable.
_KNOWN_EXES = {
    "uta-api": "uta",
    "uta-a2a": "uta",
    "hayula-dashboard": "hayula",
    "hayula-nabdh": "nabdh",
    "ollama": "ollama",
}


def _read_pid_file(pid_file: Path) -> tuple[int, str]:
    raw = pid_file.read_text(encoding="utf-8").strip()
    if raw.startswith("{"):
        data = json.loads(raw)
        return int(data["pid"]), str(data.get("exe", ""))
    return int(raw), _KNOWN_EXES.get(pid_file.stem, "")


def _pid_runs(pid: int, exe: str) -> bool:
    """True if `pid` is alive and still runs `exe` (guards against PID reuse)."""
    if os.name == "nt":
        try:
            out = subprocess.check_output(
                ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], text=True, timeout=5
            )
        except Exception:
            return False
        return str(pid) in out and (not exe or exe.lower() in out.lower())
    try:
        out = subprocess.check_output(["ps", "-p", str(pid), "-o", "command="], text=True, timeout=5)
    except Exception:
        return False
    out = out.strip()
    return bool(out) and (not exe or exe in out)


def cmd_stop(_args) -> int:
    if not PID_DIR.exists():
        print("No background stack PIDs found.")
        return 0
    import signal
    for pid_file in sorted(PID_DIR.glob("*.pid")):
        name = pid_file.stem
        try:
            pid, exe = _read_pid_file(pid_file)
        except (OSError, ValueError, KeyError):
            print(f"  ○ {name}: unreadable PID file, removed")
            pid_file.unlink(missing_ok=True)
            continue
        if not _pid_runs(pid, exe):
            print(f"  ○ {name} already stopped")
            pid_file.unlink(missing_ok=True)
            continue
        try:
            if hasattr(os, "killpg"):
                # start_new_session=True made pid the group leader: stop its children too.
                os.killpg(pid, signal.SIGTERM)
            else:
                subprocess.call(["taskkill", "/PID", str(pid), "/T", "/F"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  ■ Stopped {name} (PID {pid})")
        except ProcessLookupError:
            print(f"  ○ {name} already stopped")
        except PermissionError:
            print(f"  ✗ {name} (PID {pid}): permission denied")
        pid_file.unlink(missing_ok=True)
    return 0


def _ensure_ollama_and_model(model: str, hw: dict) -> bool:
    """Ensure Ollama is installed (where possible), running, and has `model` pulled."""
    ollama = shutil.which("ollama")
    if not ollama:
        print("  📦 Ollama not found — attempting automatic install...")
        if hw["is_termux"] and shutil.which("pkg"):
            subprocess.call(["pkg", "install", "-y", "ollama"])
        elif hw["os"] == "darwin" and shutil.which("brew"):
            subprocess.call(["brew", "install", "ollama"])
        elif hw["os"] == "linux":
            subprocess.call("curl -fsSL https://ollama.com/install.sh | sh", shell=True)
        elif hw["os"] == "windows" and shutil.which("winget"):
            subprocess.call(["winget", "install", "-e", "--id", "Ollama.Ollama", "--accept-source-agreements", "--accept-package-agreements", "--silent"])
        ollama = shutil.which("ollama")

    if not ollama:
        print("  ⚠️  Could not auto-install Ollama. Install it from https://ollama.com or run Local AI Studio (:8080).")
        return False

    if not check_url(SERVICES["ollama"][1]):
        print("  ▶ Starting Ollama server in background...")
        _start_bg("ollama", [ollama, "serve"])
        import time
        for _ in range(15):
            if check_url(SERVICES["ollama"][1]):
                break
            time.sleep(1)

    if not check_url(SERVICES["ollama"][1]):
        print("  ⚠️  Ollama server did not respond on :11434 yet.")
        return False

    print(f"  ⬇️  Downloading best model for your device: {model} (one-time)...")
    rc = subprocess.call([ollama, "pull", model])
    return rc == 0


def _configure_hayula_model(provider: str, model: str, base_url: str) -> None:
    """Write model.provider, model.model, and model.base_url into ~/hayula-agents/config.yaml."""
    hayula_home = Path(os.environ.get("HAYULA_HOME", str(HOME / "hayula-agents")))
    hayula_home.mkdir(parents=True, exist_ok=True)
    cfg_file = hayula_home / "config.yaml"
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(cfg_file.read_text(encoding="utf-8")) or {} if cfg_file.is_file() else {}
        data.setdefault("model", {})
        data["model"]["provider"] = provider
        data["model"]["model"] = model
        data["model"]["base_url"] = base_url
        cfg_file.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
        print(f"  ✅ Configured Hayula Agents → {provider}/{model} ({cfg_file})")
    except Exception:
        # Fallback without PyYAML: use hayula venv python if available
        venv_py = hayula_home / "venv" / "bin" / "python"
        if venv_py.is_file():
            code = (
                "import yaml, pathlib; "
                f"p=pathlib.Path({str(cfg_file)!r}); "
                "d=yaml.safe_load(p.read_text()) or {} if p.is_file() else {}; "
                f"m=d.setdefault('model',{{}}); m['provider']={provider!r}; m['model']={model!r}; m['base_url']={base_url!r}; "
                "p.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True))"
            )
            subprocess.call([str(venv_py), "-c", code])
            print(f"  ✅ Configured Hayula Agents → {provider}/{model} ({cfg_file})")


def cmd_auto(_args) -> int:
    """Zero-config beginner mode: detect hardware, install/start Ollama, pull best model, configure Uta + Hayula, start stack."""
    hw = detect_hardware()
    best = recommend_models(hw)[0]
    model = best["ollama"]
    print(f"\n🚀 Hayula Stack Auto-Setup")
    print(f"  Detected: {hw['os']} ({hw['arch']}) · {hw['cpus']} cores · {hw['ram_gb']} GB RAM · {hw['gpu']}")
    print(f"  Best model for your device: {model} ({best['ram']})\n")

    # If Local AI Studio is already running on :8080, use it directly without pulling Ollama
    base_url = ""
    provider = "ollama"
    if check_url(SERVICES["local_ai_studio"][1]):
        print("  ✅ Local AI Studio detected on :8080 — connecting everything to it!")
        base_url = "http://localhost:8080/v1"
        provider = "custom"
    else:
        ok = _ensure_ollama_and_model(model, hw)
        if ok:
            base_url = "http://localhost:11434/v1"
            provider = "ollama"
        else:
            print("\n  ⚠️  Continuing without a downloaded local model for now.")
            print("     You can still open the Hayula Dashboard or add cloud API keys in menu option 7.")

    uta = shutil.which("uta")
    if uta:
        print("  ⚙️  Configuring Uta...")
        if base_url:
            subprocess.call([uta, "config", "set", "model.provider", provider])
            subprocess.call([uta, "config", "set", "model.model", model])
            subprocess.call([uta, "config", "set", "model.base_url", base_url])
        subprocess.call([uta, "integrate"])

    if base_url:
        print("  ⚙️  Configuring Hayula Agents...")
        _configure_hayula_model(provider, model, base_url)

    print("  ▶️  Starting Uta API (:8765), Uta A2A (:8650), Hayula Dashboard (:5050), and Hayula Nabdh (:8777)...")
    ns = argparse.Namespace(base_url=base_url, model=model if base_url else "", lan=False)
    cmd_up(ns)

    print("🎉 All set! Everything is configured and running.")
    print(f"   • Chat in terminal :  uta")
    print(f"   • Arabic agent UI  :  hayula dashboard  (or open http://127.0.0.1:5050)")
    print(f"   • Mobile Pulse PWA :  http://127.0.0.1:8777  (Hayula Nabdh)")
    print(f"   • Check status     :  hayula-stack status\n")
    return 0


def _write_secret_env(key: str, value: str) -> Path:
    """Save a token or API key into ~/.uta/secrets.env with mode 0600 (shared by Uta & Hayula)."""
    uta_home = Path(os.environ.get("UTA_HOME", str(HOME / ".uta")))
    uta_home.mkdir(parents=True, exist_ok=True)
    sec_file = uta_home / "secrets.env"
    vals: dict[str, str] = {}
    if sec_file.is_file():
        for line in sec_file.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            vals[k.strip()] = v.strip().strip('"').strip("'")
    vals[key] = value.strip()
    body = "# Hayula Stack secrets (mode 0600) — never commit this file.\n" + "".join(
        f"{k}={v}\n" for k, v in vals.items()
    )
    fd = os.open(sec_file, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(body)
    try:
        os.chmod(sec_file, 0o600)
    except OSError:
        pass
    return sec_file


def cmd_secrets(_args) -> int:
    """Interactive prompt for Telegram/Discord bot tokens & cloud API keys (saved with mode 0600)."""
    import getpass

    keys = [
        ("TELEGRAM_BOT_TOKEN", "Telegram Bot Token (from @BotFather)"),
        ("DISCORD_BOT_TOKEN", "Discord Bot Token"),
        ("DEEPSEEK_API_KEY", "DeepSeek API Key"),
        ("GEMINI_API_KEY", "Google Gemini API Key"),
        ("OPENAI_API_KEY", "OpenAI API Key"),
        ("ANTHROPIC_API_KEY", "Anthropic Claude API Key"),
    ]
    print("\n🔑 Bot Tokens & API Keys (stored safely in ~/.uta/secrets.env, mode 0600)")
    print("   Press Enter to skip any key.\n")
    saved_any = False
    for env_key, label in keys:
        try:
            val = getpass.getpass(f"  {label} [{env_key}]: ").strip() if sys.stdin.isatty() else input(f"  {label} [{env_key}]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if val:
            path = _write_secret_env(env_key, val)
            print(f"    ✓ Saved {env_key} → {path}")
            saved_any = True
    if not saved_any:
        print("  (No changes made.)")
    print()
    return 0


def cmd_menu(_args) -> int:
    """Friendly interactive launcher menu for beginners."""
    if not sys.stdin.isatty():
        return cmd_doctor(_args)

    while True:
        print("\n╔══════════════════════════════════════════════════╗")
        print("║       HAYULA AI LAB · Stack Launcher Menu        ║")
        print("╠══════════════════════════════════════════════════╣")
        print("║  1) 💬 Chat with Uta (AI coding agent)           ║")
        print("║  2) 🤖 Start Hayula Agents (interactive chat)    ║")
        print("║  3) 🌐 Open Hayula Dashboard (:5050)             ║")
        print("║  4) 🚀 Auto-Setup & Start All (best local model) ║")
        print("║  5) ⚙️  Configure Uta (model / keys / gateways)   ║")
        print("║  6) ⚙️  Configure Hayula Agents                   ║")
        print("║  7) 🔑 Bot Tokens & API Keys (Telegram/Discord)  ║")
        print("║  8) 🩺 Doctor & Live Status                      ║")
        print("║  9) ■  Stop Background Services                  ║")
        print("║ 10) 🔄 Update All (Uta, Hayula Agents & Stack)   ║")
        print("║  0) Exit                                         ║")
        print("╚══════════════════════════════════════════════════╝")
        try:
            choice = input("  Choose [0-10]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice == "0" or choice.lower() in ("q", "exit", "quit"):
            return 0
        if choice == "1":
            uta = shutil.which("uta")
            if uta:
                subprocess.call([uta])
            else:
                print("  ✗ `uta` not found. Run install.sh / install.ps1.")
        elif choice == "2":
            hayula = shutil.which("hayula")
            if hayula:
                subprocess.call([hayula, "-i"])
            else:
                print("  ✗ `hayula` not found. Run install.sh / install.ps1.")
        elif choice == "3":
            hayula = shutil.which("hayula")
            if hayula:
                subprocess.call([hayula, "dashboard"])
            else:
                print("  ✗ `hayula` not found. Run install.sh / install.ps1.")
        elif choice == "4":
            cmd_auto(_args)
        elif choice == "5":
            uta = shutil.which("uta")
            if uta:
                subprocess.call([uta, "setup"])
            else:
                print("  ✗ `uta` not found.")
        elif choice == "6":
            hayula = shutil.which("hayula")
            if hayula:
                subprocess.call([hayula, "setup"])
            else:
                print("  ✗ `hayula` not found.")
        elif choice == "7":
            cmd_secrets(_args)
        elif choice == "8":
            cmd_doctor(_args)
        elif choice == "9":
            cmd_stop(_args)
        elif choice.lower() in ("10", "u", "update", "upgrade"):
            cmd_update(_args)
        else:
            print("  Please enter a number from 0 to 10.")


def cmd_policy(args) -> int:
    """Show deterministic policy/budgets or check a command against it."""
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:  # -I / PYTHONSAFEPATH drop the script dir from sys.path
        sys.path.insert(0, here)
    import policy as pol_mod

    pol_path = pol_mod.save_default_policy()
    pol = pol_mod.load_policy()
    if args.check:
        res = pol_mod.check_command(args.check, pol)
        pol_mod.audit_log("cli", "policy.check", args.check, res["decision"], res["reason"])
        icon = {"allow": "🟢", "ask": "🟡", "deny": "🔴"}.get(res["decision"], "⚪")
        print(f"{icon} {res['decision'].upper()} — {res['reason']}")
        return 0 if res["decision"] != "deny" else 2

    b = pol.get("budgets", {})
    print(f"\n🛡️  Hayula Stack Policy ({pol_path})")
    print("  " + "─" * 52)
    print(f"  Budgets      : max_steps={b.get('max_steps')} · max_tokens={b.get('max_tokens')} · max_seconds={b.get('max_seconds')}")
    print(f"  Deny rules   : {len(pol.get('commands', {}).get('deny_patterns', []))}")
    print(f"  Ask rules    : {len(pol.get('commands', {}).get('ask_patterns', []))}")
    print(f"  Audit log    : {pol_mod.AUDIT_FILE}")
    print("\n  Test any command:  hayula-stack policy --check \"rm -rf /\"\n")
    return 0


RAW_ROOT = "https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack"
STACK_MAIN_API = "https://api.github.com/repos/yahyasaqban-lab/hayula-stack/commits/main"
STACK_COMPARE_API = "https://api.github.com/repos/yahyasaqban-lab/hayula-stack/compare/{base}...{head}"
STACK_COMMIT_FILE = "installed-commit"


def _github_api(url: str, accept: str = "application/vnd.github+json", timeout: float = 15) -> bytes:
    """GET a GitHub API URL. Uses GITHUB_TOKEN / GH_TOKEN when set: 5,000 requests/hour
    instead of 60 per IP. Rate-limit errors are turned into a readable message."""
    headers = {"User-Agent": "hayula-stack", "Accept": accept}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=timeout) as r:  # noqa: S310
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 429) and e.headers.get("x-ratelimit-remaining") == "0":
            reset = e.headers.get("x-ratelimit-reset", "")
            when = time.strftime("%H:%M", time.localtime(int(reset))) if reset.isdigit() else "later"
            raise RuntimeError(f"GitHub API rate limit reached; try again after {when} "
                               "or set GITHUB_TOKEN") from None
        raise
HAYULA_RELEASES_API = "https://api.github.com/repos/yahyasaqban-lab/hayula-agents/releases/latest"
UTA_MAIN_API = "https://api.github.com/repos/yahyasaqban-lab/uta/commits/main"
UTA_ARCHIVE_ROOT = "https://github.com/yahyasaqban-lab/uta/archive"
UTA_COMMIT_FILE = ".installed-commit"
HAYULA_MAIN_API = "https://api.github.com/repos/yahyasaqban-lab/hayula-agents/commits/main"
HAYULA_ARCHIVE_ROOT = "https://github.com/yahyasaqban-lab/hayula-agents/archive"
HAYULA_COMMIT_FILE = "hayula-installed-commit"


def _git_head(repo: Path) -> str:
    try:
        return subprocess.check_output(["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""


def _latest_repo_commit(api_url: str) -> str:
    """Resolve the latest 40-char commit SHA from a GitHub commits/main endpoint, or ''."""
    try:
        sha = _github_api(api_url, accept="application/vnd.github.sha").decode("ascii", "replace").strip()
    except Exception:
        return ""
    return sha if re.fullmatch(r"[0-9a-f]{40}", sha) else ""


def _update_uta() -> tuple[bool, str]:
    uta_app = Path(os.environ.get("UTA_HOME", str(HOME / ".uta"))) / "app"
    if not (uta_app / ".git").is_dir():
        if not uta_app.is_dir():
            return False, "Uta is not installed (no ~/.uta/app)"
        commit_file = uta_app / UTA_COMMIT_FILE
        installed = commit_file.read_text(encoding="utf-8").strip() if commit_file.is_file() else ""
        sha = _latest_repo_commit(UTA_MAIN_API)
        if sha and installed == sha:
            return True, f"already up to date ({sha[:7]})"
        zip_url = f"{UTA_ARCHIVE_ROOT}/{sha}.zip" if sha else f"{UTA_ARCHIVE_ROOT}/refs/heads/main.zip"
        try:
            data = _download(zip_url, timeout=60)
        except Exception as e:
            return False, f"could not download Uta archive ({e})"
        tmp_dir = uta_app.parent / ".uta-update-tmp"
        backup_dir = uta_app.parent / ".uta-app-old"
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        try:
            tmp_root = tmp_dir.resolve()
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                for member in zf.infolist():
                    target = (tmp_root / member.filename).resolve()
                    if target != tmp_root and tmp_root not in target.parents:
                        raise ValueError(f"Unsafe path in archive: {member.filename}")
                zf.extractall(tmp_root)
            entries = [p for p in tmp_dir.iterdir() if p.is_dir()]
            if not entries:
                return False, "downloaded Uta archive was empty"
            extracted_root = entries[0]
            if sha:
                (extracted_root / UTA_COMMIT_FILE).write_text(sha + "\n", encoding="utf-8")
            if backup_dir.exists():
                shutil.rmtree(backup_dir)
            os.replace(uta_app, backup_dir)
            try:
                os.replace(extracted_root, uta_app)
            except Exception:
                os.replace(backup_dir, uta_app)
                raise
            shutil.rmtree(backup_dir, ignore_errors=True)
        except Exception as e:
            return False, f"HTTPS zip upgrade failed ({e}); kept existing {uta_app}"
        finally:
            if tmp_dir.exists():
                shutil.rmtree(tmp_dir, ignore_errors=True)
        prefix = f"{installed[:7]} → " if installed and sha else ""
        return True, f"{prefix}updated via HTTPS ({sha[:7] if sha else 'main'})"
    if not shutil.which("git"):
        return False, "git is not installed"
    before = _git_head(uta_app)
    rc = subprocess.call(["git", "-C", str(uta_app), "pull", "--ff-only", "-q"])
    if rc != 0:
        return False, f"git pull failed in {uta_app} (local changes or diverged history?)"
    after = _git_head(uta_app)
    return True, (f"{before} → {after}" if before != after else f"already up to date ({after})")


def _download(url: str, timeout: float = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "hayula-stack"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed https URLs
        return r.read()


def _latest_stack_commit() -> str:
    """SHA of hayula-stack main from the GitHub API, or "" if it can't be reached.

    raw.githubusercontent.com caches /main/ for up to 5 minutes per edge, so right
    after a push different requests can get different versions. Files fetched by
    commit SHA never change, so every file comes from the same commit."""
    return _latest_repo_commit(STACK_MAIN_API)


def _is_older(candidate: str, installed: str) -> bool:
    """True if `candidate` is an ancestor of `installed` (installing it would downgrade).

    GitHub's API can briefly report the previous commit for main right after a push.
    Comparing two fixed SHAs is not affected by that, so this catches it."""
    try:
        data = json.loads(_github_api(STACK_COMPARE_API.format(base=installed, head=candidate)))
    except Exception:
        return False  # can't tell (e.g. installed commit unknown to GitHub): don't block updates
    return data.get("status") == "behind"


def _update_stack_cli() -> tuple[bool, str]:
    """Fetch stack.py + policy.py from one commit, check they compile, then swap them in."""
    sha = _latest_stack_commit()
    commit_file = STACK_HOME / STACK_COMMIT_FILE
    installed = commit_file.read_text(encoding="utf-8").strip() if commit_file.is_file() else ""
    files = ("stack.py", "policy.py")
    if sha and installed == sha and all((STACK_HOME / f).is_file() for f in files):
        return True, f"already up to date ({sha[:7]})"
    if sha and installed and _is_older(sha, installed):
        return True, (f"kept {installed[:7]}: GitHub reported older commit {sha[:7]} for main "
                      "(its cache lags right after a push); run update again in a minute")
    ref = sha or "main"  # API unreachable or rate-limited: fall back to the (cached) branch
    fetched: dict[str, bytes] = {}
    for fname in files:
        try:
            data = _download(f"{RAW_ROOT}/{ref}/{fname}")
            compile(data, fname, "exec")
        except SyntaxError as e:
            return False, f"downloaded {fname} does not compile ({e}); kept the current version"
        except Exception as e:
            return False, f"could not download {fname} ({e}); kept the current version"
        fetched[fname] = data
    STACK_HOME.mkdir(parents=True, exist_ok=True)
    changed = []
    for fname, data in fetched.items():
        dest = STACK_HOME / fname
        if dest.is_file() and dest.read_bytes() == data:
            continue
        tmp = dest.with_name(dest.name + ".new")
        tmp.write_bytes(data)
        os.replace(tmp, dest)
        changed.append(fname)
    if sha:
        commit_file.write_text(sha + "\n", encoding="utf-8")
    where = sha[:7] if sha else "main (GitHub API unreachable, file cache may be up to 5 min old)"
    if changed:
        old = f"{installed[:7]} → " if installed and sha else ""
        return True, f"updated {', '.join(changed)} ({old}{where})"
    return True, f"already up to date ({where})"


def _version_tuple(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def _update_hayula(edge: bool = False) -> tuple[bool, str]:
    """Upgrade Hayula Agents to its latest release (or latest main commit when edge=True)."""
    hayula = shutil.which("hayula")
    if not hayula:
        return False, "`hayula` not found — re-run install.sh / install.ps1"
    use_edge = edge or os.environ.get("HAYULA_UPDATE_CHANNEL", "").strip().lower() == "main"
    if use_edge:
        sha = _latest_repo_commit(HAYULA_MAIN_API)
        if not sha:
            return False, "could not resolve Hayula main commit from GitHub API"
        commit_file = STACK_HOME / HAYULA_COMMIT_FILE
        installed_sha = commit_file.read_text(encoding="utf-8").strip() if commit_file.is_file() else ""
        if installed_sha == sha:
            return True, f"already up to date (main@{sha[:7]})"
        try:
            tar_bytes = _download(f"{HAYULA_ARCHIVE_ROOT}/{sha}.tar.gz", timeout=60)
        except Exception as e:
            return False, f"could not download Hayula main@{sha[:7]} ({e})"
        digest = hashlib.sha256(tar_bytes).hexdigest()
        rc = subprocess.call([hayula, "update", "--ref", sha, "--sha256", digest])
        if rc != 0:
            return False, f"`hayula update --ref {sha}` failed (exit {rc})"
        STACK_HOME.mkdir(parents=True, exist_ok=True)
        commit_file.write_text(sha + "\n", encoding="utf-8")
        return True, f"updated to main@{sha[:7]} (checksum verified)"
    try:
        out = subprocess.check_output([hayula, "--version"], text=True, stderr=subprocess.STDOUT, timeout=30)
        installed = re.search(r"\d+\.\d+\.\d+", out).group(0)
    except Exception:
        installed = ""
    try:
        rel = json.loads(_github_api(HAYULA_RELEASES_API))
    except Exception as e:
        return False, f"could not reach GitHub releases ({e})"
    tag = rel.get("tag_name", "")
    if installed and tag and _version_tuple(tag) <= _version_tuple(installed):
        return True, f"already up to date (v{installed}) (use --edge for latest main)"
    m = re.search(r"--ref\s+(\S+)\s+--sha256\s+([0-9a-fA-F]{64})", rel.get("body") or "")
    if not m or m.group(1) != tag:
        return False, (f"release {tag} has no checksum in its notes — not installing it unverified; "
                       f"run `hayula update --ref {tag} --sha256 <hash>` yourself")
    rc = subprocess.call([hayula, "update", "--ref", tag, "--sha256", m.group(2)])
    if rc != 0:
        return False, f"`hayula update --ref {tag}` failed (exit {rc})"
    return True, f"v{installed or '?'} → {tag} (checksum verified)"


def cmd_update(args) -> int:
    """Update Uta, Hayula Agents, and hayula-stack in one command."""
    print("\n🔄 Updating Hayula Stack...")
    edge = bool(getattr(args, "edge", False))
    hayula_fn = (lambda: _update_hayula(edge=True)) if edge else _update_hayula
    results = []
    for label, fn in (("Uta", _update_uta), ("hayula-stack CLI", _update_stack_cli), ("Hayula Agents", hayula_fn)):
        print(f"  → {label}...")
        try:
            ok, msg = fn()
        except Exception as e:  # keep going so one failure doesn't hide the others
            ok, msg = False, f"unexpected error: {e}"
        results.append(ok)
        print(f"    {'✓' if ok else '✗'} {msg}")
    if all(results):
        print("✅ Update complete!\n")
        return 0
    print("⚠️  Update finished with problems (see ✗ above).\n")
    return 1


def main() -> int:
    p = argparse.ArgumentParser(
        prog="hayula-stack",
        description="Unified installer, hardware model recommender & launcher for Uta + Hayula Agents + Local AI Studio.",
    )
    p.add_argument("-V", "--version", action="version", version=f"hayula-stack {VERSION}")
    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("menu", help="Interactive launcher menu (default in a terminal)")
    sub.add_parser("secrets", help="Configure Telegram/Discord bot tokens & cloud API keys (0600)")
    sub.add_parser("doctor", help="Inspect hardware, installed CLIs, and running services")
    sub.add_parser("recommend", help="Recommend the best local model for this machine")
    sub.add_parser("auto", help="Zero-config setup: install/start Ollama, pull best model, configure & launch all")
    sub.add_parser("status", help="Show live status of all stack endpoints")
    sub.add_parser("integrate", help="Register Uta MCP tools into Hayula Agents")
    p_up = sub.add_parser("up", help="Start Uta API, Uta A2A, Hayula Dashboard, and Hayula Nabdh")
    p_up.add_argument("--base-url", default="", help="Override local LLM base URL (e.g. http://localhost:8080/v1)")
    p_up.add_argument("--model", default="", help="Override model name")
    p_up.add_argument("--lan", action="store_true", help="Bind Hayula Nabdh to the single private LAN IP with mandatory API key auth (never 0.0.0.0)")
    p_upd = sub.add_parser("update", aliases=["upgrade"], help="Update Uta, Hayula Agents, and hayula-stack")
    p_upd.add_argument("--edge", action="store_true", help="Update Hayula Agents to latest main commit instead of latest release tag")
    p_pol = sub.add_parser("policy", help="Show or test deterministic policy, budgets & audit log")
    p_pol.add_argument("--check", default="", help="Check a command against deny/ask/allow policy rules")
    sub.add_parser("stop", help="Stop background services started by `hayula-stack up`")

    args = p.parse_args()
    handlers = {
        "menu": cmd_menu,
        "secrets": cmd_secrets,
        "doctor": cmd_doctor,
        "recommend": cmd_recommend,
        "auto": cmd_auto,
        "status": cmd_status,
        "integrate": cmd_integrate,
        "up": cmd_up,
        "update": cmd_update,
        "upgrade": cmd_update,
        "policy": cmd_policy,
        "stop": cmd_stop,
    }
    default_cmd = "menu" if sys.stdin.isatty() else "doctor"
    return handlers.get(args.cmd or default_cmd, cmd_doctor)(args)


if __name__ == "__main__":
    raise SystemExit(main())
