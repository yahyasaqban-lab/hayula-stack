#!/usr/bin/env bash
# Sync HayulaLab repositories from GitHub (yahyasaqban-lab) to Gitea (git.hayula.xyz/y7).
#
# Usage:
#   ./scripts/sync_gitea.sh [--dry-run] [--https] [--branch main] [--repo NAME ...]
#                           [--mirror-terminal-to-github]
#
# Environment variables:
#   GITHUB_ORG        Source GitHub owner (default: yahyasaqban-lab)
#   GITEA_HOST        Target Gitea host (default: git.hayula.xyz)
#   GITEA_OWNER       Target Gitea owner/org (default: y7)
#   GITEA_USER        Username for --https auth (default: $GITEA_OWNER)
#   GITEA_TOKEN       Personal access token for --https auth (never printed)
#   GITEA_SSH_PORT    SSH port when using SSH transport (default: 22)
#   WORK_DIR          Optional scratch dir for temporary bare mirrors

set -euo pipefail

GITHUB_ORG="${GITHUB_ORG:-yahyasaqban-lab}"
GITEA_HOST="${GITEA_HOST:-git.hayula.xyz}"
GITEA_OWNER="${GITEA_OWNER:-y7}"
GITEA_USER="${GITEA_USER:-$GITEA_OWNER}"
GITEA_SSH_PORT="${GITEA_SSH_PORT:-22}"

DRY_RUN=0
USE_HTTPS=0
BRANCH="main"
MIRROR_TERMINAL=0
FILTER_REPOS=()

# Source (GitHub repo) -> Target (Gitea repo)
declare -A REPO_MAP=(
  ["hayula-agents"]="hayula-agent"
  ["uta"]="uta"
  ["hayula-siyaq"]="hayula-siyaq"
  ["hayula-nabdh"]="hayula-nabdh"
  ["hayula-stack"]="hayula-stack"
  ["hayula-ide"]="hayula-ide"
  ["local-ai-studio"]="local-ai-studio"
)

ORDERED_REPOS=(
  "hayula-agents"
  "uta"
  "hayula-siyaq"
  "hayula-nabdh"
  "hayula-stack"
  "hayula-ide"
  "local-ai-studio"
)

usage() {
  sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
    --https) USE_HTTPS=1; shift ;;
    --branch) BRANCH="${2:?missing branch}"; shift 2 ;;
    --repo) FILTER_REPOS+=("${2:?missing repo name}"); shift 2 ;;
    --mirror-terminal-to-github) MIRROR_TERMINAL=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

gitea_url() {
  local target_repo="$1"
  if [[ "$USE_HTTPS" -eq 1 ]]; then
    if [[ -n "${GITEA_TOKEN:-}" ]]; then
      printf 'https://%s:%s@%s/%s/%s.git' "$GITEA_USER" "$GITEA_TOKEN" "$GITEA_HOST" "$GITEA_OWNER" "$target_repo"
    else
      printf 'https://%s/%s/%s.git' "$GITEA_HOST" "$GITEA_OWNER" "$target_repo"
    fi
  else
    if [[ "$GITEA_SSH_PORT" == "22" ]]; then
      printf 'git@%s:%s/%s.git' "$GITEA_HOST" "$GITEA_OWNER" "$target_repo"
    else
      printf 'ssh://git@%s:%s/%s/%s.git' "$GITEA_HOST" "$GITEA_SSH_PORT" "$GITEA_OWNER" "$target_repo"
    fi
  fi
}

gitea_display_url() {
  local target_repo="$1"
  if [[ "$USE_HTTPS" -eq 1 ]]; then
    printf 'https://%s/%s/%s.git' "$GITEA_HOST" "$GITEA_OWNER" "$target_repo"
  else
    gitea_url "$target_repo"
  fi
}

SCRATCH_DIR="${WORK_DIR:-$(mktemp -d -t hayula-gitea-sync.XXXXXX)}"
CLEANUP_SCRATCH=0
if [[ -z "${WORK_DIR:-}" ]]; then
  CLEANUP_SCRATCH=1
fi
trap 'if [[ "$CLEANUP_SCRATCH" -eq 1 && -d "$SCRATCH_DIR" ]]; then rm -rf "$SCRATCH_DIR"; fi' EXIT

sync_one() {
  local gh_repo="$1"
  local gt_repo="${REPO_MAP[$gh_repo]:-}"
  if [[ -z "$gt_repo" ]]; then
    echo "Error: unknown repository '$gh_repo'" >&2
    return 1
  fi

  local src_url="https://github.com/${GITHUB_ORG}/${gh_repo}.git"
  local dst_url
  local dst_display
  dst_url="$(gitea_url "$gt_repo")"
  dst_display="$(gitea_display_url "$gt_repo")"

  echo "==> ${GITHUB_ORG}/${gh_repo} (${BRANCH}) -> ${dst_display}"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "    [dry-run] git clone --bare ${src_url} && git push ${dst_display} refs/heads/${BRANCH}:refs/heads/${BRANCH} --tags"
    return 0
  fi

  local bare_dir="${SCRATCH_DIR}/${gh_repo}.git"
  rm -rf "$bare_dir"
  git clone --bare --branch "$BRANCH" "$src_url" "$bare_dir"
  git -C "$bare_dir" push "$dst_url" "refs/heads/${BRANCH}:refs/heads/${BRANCH}" --tags
}

TARGETS=("${ORDERED_REPOS[@]}")
if [[ ${#FILTER_REPOS[@]} -gt 0 ]]; then
  TARGETS=("${FILTER_REPOS[@]}")
fi

for repo in "${TARGETS[@]}"; do
  sync_one "$repo"
done

if [[ "$MIRROR_TERMINAL" -eq 1 ]]; then
  term_src="$(gitea_url "hayula-terminal")"
  term_display="$(gitea_display_url "hayula-terminal")"
  term_dst="https://github.com/${GITHUB_ORG}/hayula-terminal.git"
  echo "==> ${term_display} (${BRANCH}) -> ${term_dst}"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "    [dry-run] git clone --bare ${term_display} && git push ${term_dst} refs/heads/${BRANCH}:refs/heads/${BRANCH} --tags"
  else
    bare_dir="${SCRATCH_DIR}/hayula-terminal.git"
    rm -rf "$bare_dir"
    git clone --bare --branch "$BRANCH" "$term_src" "$bare_dir"
    git -C "$bare_dir" push "$term_dst" "refs/heads/${BRANCH}:refs/heads/${BRANCH}" --tags
  fi
fi

echo "Done."
