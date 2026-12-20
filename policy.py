#!/usr/bin/env python3
"""Deterministic policy, budget cap, and JSONL audit layer for Hayula Stack.

Lives outside the LLM so models only propose actions while deterministic code
enforces what is allowed, tracks step/token/time budgets, and writes an audit trail.
Zero third-party dependencies.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

HOME = Path.home()
STACK_HOME = Path(os.environ.get("HAYULA_STACK_HOME", str(HOME / ".hayula-stack")))
POLICY_FILE = STACK_HOME / "policy.json"
AUDIT_FILE = STACK_HOME / "audit.jsonl"

DEFAULT_POLICY: dict = {
    "version": 1,
    "budgets": {
        "max_steps": 50,
        "max_tokens": 200_000,
        "max_seconds": 900,
    },
    "commands": {
        "deny_patterns": [
            r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\s+/\s*$",
            r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\s+/\*",
            r":\(\)\s*\{\s*:\|\s*:&\s*\};\s*:",
            r"\bmkfs(\.\w+)?\b",
            r"\bdd\b.*\bof=/dev/",
            r"\b(curl|wget)\b[^|]*\|\s*(sh|bash|zsh)\b",
        ],
        "ask_patterns": [
            r"\bsudo\b",
            r"\brm\s+-[a-zA-Z]*r",
            r"\bgit\s+push\b.*(--force|-f)\b",
            r"\bchmod\s+777\b",
            r"\b(pip|npm|pkg|brew|apt|apt-get|winget)\s+install\b",
        ],
    },
    "redact_keys": [
        r"(sk-[A-Za-z0-9_-]{12,})",
        r"(ghp_[A-Za-z0-9]{20,})",
        r"([0-9]{8,12}:[A-Za-z0-9_-]{30,})",
    ],
}


def load_policy() -> dict:
    STACK_HOME.mkdir(parents=True, exist_ok=True)
    if POLICY_FILE.is_file():
        try:
            data = json.loads(POLICY_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return DEFAULT_POLICY


def save_default_policy() -> Path:
    STACK_HOME.mkdir(parents=True, exist_ok=True)
    if not POLICY_FILE.is_file():
        POLICY_FILE.write_text(json.dumps(DEFAULT_POLICY, indent=2) + "\n", encoding="utf-8")
    return POLICY_FILE


def redact(text: str, policy: dict | None = None) -> str:
    pol = policy or load_policy()
    out = text
    for pat in pol.get("redact_keys", []):
        out = re.sub(pat, "[REDACTED]", out)
    return out


def check_command(command: str, policy: dict | None = None) -> dict:
    """Return {'decision': 'allow'|'ask'|'deny', 'reason': str}."""
    pol = policy or load_policy()
    cmd = (command or "").strip()
    if not cmd:
        return {"decision": "deny", "reason": "Empty command"}

    for pat in pol.get("commands", {}).get("deny_patterns", []):
        if re.search(pat, cmd, re.IGNORECASE):
            return {"decision": "deny", "reason": f"Blocked by deny rule: {pat}"}

    for pat in pol.get("commands", {}).get("ask_patterns", []):
        if re.search(pat, cmd, re.IGNORECASE):
            return {"decision": "ask", "reason": f"Requires approval: {pat}"}

    return {"decision": "allow", "reason": "Passed deterministic policy checks"}


def audit_log(actor: str, action: str, target: str, decision: str, reason: str = "") -> None:
    """Append a structured, secret-redacted JSONL audit record."""
    STACK_HOME.mkdir(parents=True, exist_ok=True)
    entry = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "actor": actor,
        "action": action,
        "target": redact(target)[:500],
        "decision": decision,
        "reason": reason,
    }
    with open(AUDIT_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


class BudgetTracker:
    """Hard step / token / wall-clock budget enforced outside the LLM."""

    def __init__(self, policy: dict | None = None):
        b = (policy or load_policy()).get("budgets", {})
        self.max_steps = int(b.get("max_steps", 50))
        self.max_tokens = int(b.get("max_tokens", 200_000))
        self.max_seconds = int(b.get("max_seconds", 900))
        self.steps = 0
        self.tokens = 0
        self.started = time.time()

    def record(self, tokens_delta: int = 0) -> tuple[bool, str]:
        self.steps += 1
        self.tokens += max(0, int(tokens_delta))
        elapsed = time.time() - self.started
        if self.steps > self.max_steps:
            return False, f"Budget exceeded: steps {self.steps} > {self.max_steps}"
        if self.tokens > self.max_tokens:
            return False, f"Budget exceeded: tokens {self.tokens} > {self.max_tokens}"
        if elapsed > self.max_seconds:
            return False, f"Budget exceeded: elapsed {int(elapsed)}s > {self.max_seconds}s"
        return True, "ok"
