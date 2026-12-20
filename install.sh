#!/usr/bin/env bash
# Hayula Stack One-Command Installer (macOS / Linux / Android Termux)
# Installs & integrates:
#   • Uta (coding agent: :8765 API/Web, :8650 A2A, stdio MCP)
#   • Hayula Agents (Arabic-first autonomous agent: :5050 Dashboard)
#   • Local model recommender & unified launcher (`hayula-stack`)
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/install.sh | bash

set -euo pipefail

STACK_HOME="${HAYULA_STACK_HOME:-$HOME/.hayula-stack}"
IS_TERMUX=0
if [[ -n "${TERMUX_VERSION:-}" ]] || [[ "${PREFIX:-}" == *"com.termux"* ]]; then
  IS_TERMUX=1
  BIN_DIR="$PREFIX/bin"
else
  BIN_DIR="$HOME/.local/bin"
fi

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║   🐉 Hayula Stack — All-in-One Local AI Installer    ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

mkdir -p "$STACK_HOME" "$BIN_DIR"

if [[ "$IS_TERMUX" -eq 1 ]]; then
  echo "📱 Termux detected — installing python, curl, unzip..."
  pkg install -y python curl unzip >/dev/null 2>&1 || true
fi

# 1. Install Uta
echo "1/4 · Installing Uta..."
curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/uta/main/install.sh | bash

# 2. Install Hayula Agents (with mcp extra so `uta integrate` works out of the box)
echo "2/4 · Installing Hayula Agents..."
HAYULA_EXTRAS="${HAYULA_EXTRAS:-mcp}" bash -c "$(curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-agents/main/install.sh)"

# 3. Install hayula-stack CLI wrapper
echo "3/4 · Installing hayula-stack orchestrator..."
SCRIPT_DIR=""
if [[ -n "${BASH_SOURCE[0]:-}" && -f "${BASH_SOURCE[0]}" ]]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

for f in stack.py policy.py; do
  if [[ -n "$SCRIPT_DIR" && -f "$SCRIPT_DIR/$f" ]]; then
    cp "$SCRIPT_DIR/$f" "$STACK_HOME/$f"
  else
    curl -fsSL "https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/$f" -o "$STACK_HOME/$f"
  fi
done

cat > "$BIN_DIR/hayula-stack" << EOF
#!/usr/bin/env bash
exec python3 "$STACK_HOME/stack.py" "\$@"
EOF
chmod +x "$BIN_DIR/hayula-stack"

# Ensure ~/.local/bin is in PATH on desktop Unix
if [[ "$IS_TERMUX" -eq 0 ]]; then
  for rc in "$HOME/.zshrc" "$HOME/.bashrc"; do
    if [[ -f "$rc" ]] && ! grep -q '.local/bin' "$rc"; then
      echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$rc"
    fi
  done
  export PATH="$HOME/.local/bin:$PATH"
fi

# 4. Wire Uta MCP tools into Hayula Agents, install/start local AI, pull best model & launch
echo "4/4 · Running zero-config auto-setup (model + integration + launch)..."
if [[ "${HAYULA_SKIP_AUTO:-0}" -eq 1 ]]; then
  command -v uta >/dev/null 2>&1 && uta integrate || true
  python3 "$STACK_HOME/stack.py" doctor
else
  python3 "$STACK_HOME/stack.py" auto || python3 "$STACK_HOME/stack.py" doctor
fi

echo ""
echo "✅ Hayula Stack is ready!"
echo "  • Type 'hayula-stack' anytime for the launcher menu (Uta, Hayula, Bot Tokens, Doctor)"
echo "  • Type 'uta' to jump straight into the coding agent"
echo ""

if [[ "${HAYULA_SKIP_MENU:-0}" -ne 1 && -e /dev/tty ]]; then
  exec python3 "$STACK_HOME/stack.py" menu </dev/tty
fi
