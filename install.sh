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

# 2. Install Hayula Agents
echo "2/4 · Installing Hayula Agents..."
curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-agents/main/install.sh | bash

# 3. Install hayula-stack CLI wrapper
echo "3/4 · Installing hayula-stack orchestrator..."
SCRIPT_DIR=""
if [[ -n "${BASH_SOURCE[0]:-}" && -f "${BASH_SOURCE[0]}" ]]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

if [[ -n "$SCRIPT_DIR" && -f "$SCRIPT_DIR/stack.py" ]]; then
  cp "$SCRIPT_DIR/stack.py" "$STACK_HOME/stack.py"
else
  curl -fsSL https://raw.githubusercontent.com/yahyasaqban-lab/hayula-stack/main/stack.py -o "$STACK_HOME/stack.py"
fi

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

# 4. Wire Uta MCP tools into Hayula Agents & run doctor
echo "4/4 · Integrating Uta ↔ Hayula Agents..."
if command -v uta >/dev/null 2>&1; then
  uta integrate || true
fi

echo ""
echo "✅ Hayula Stack is installed and integrated!"
echo ""
python3 "$STACK_HOME/stack.py" doctor
echo "Next steps:"
echo "  • Run 'hayula-stack recommend' to see the best local model for your machine"
echo "  • Run 'hayula-stack up' to start Uta API (:8765), Uta A2A (:8650), and Hayula Dashboard (:5050)"
echo "  • Or launch Local AI Studio (:8080) and run 'hayula-stack up --base-url http://localhost:8080/v1'"
echo ""
