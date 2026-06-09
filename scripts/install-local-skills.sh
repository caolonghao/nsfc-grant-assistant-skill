#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  scripts/install-local-skills.sh [all|nsfc|ndrc] --workspace DIR [--copy] [--force]
  scripts/install-local-skills.sh [all|nsfc|ndrc] --target DIR [--copy] [--force]

Install this repository's skill directories into a directory-level Codex skills
folder for a separate workspace. By default it creates symlinks.

Examples:
  scripts/install-local-skills.sh all --workspace ../some-project
  scripts/install-local-skills.sh ndrc --workspace /path/to/bid-project
  scripts/install-local-skills.sh nsfc --target /path/to/grant-project/.codex/skills
  scripts/install-local-skills.sh all --workspace ../some-project --copy --force

Options:
  all|nsfc|ndrc    Skill selection. Default: all.
  --workspace DIR  Target workspace; installs into DIR/.codex/skills.
  --target DIR     Destination skills directory directly.
  --copy           Copy directories instead of creating symlinks.
  --force          Replace an existing destination entry.
  -h, --help       Show this help.
EOF
}

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
target_dir=""
target_kind=""
mode="link"
force="false"
selection="all"
selection_set="false"

require_value() {
  local flag="$1"
  local value="${2-}"
  if [[ -z "$value" || "$value" == -* ]]; then
    echo "error: $flag requires a non-empty path value" >&2
    exit 2
  fi
}

set_target() {
  local kind="$1"
  local value="$2"
  if [[ -n "$target_kind" ]]; then
    echo "error: choose only one of --workspace or --target" >&2
    exit 2
  fi
  target_kind="$kind"
  target_dir="$value"
}

physical_path() {
  local path="$1"
  if [[ -e "$path" ]]; then
    (cd "$path" && pwd -P)
    return
  fi

  local parent
  parent="$(dirname "$path")"
  local base
  base="$(basename "$path")"
  mkdir -p -- "$parent"
  printf '%s/%s\n' "$(cd "$parent" && pwd -P)" "$base"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    all|nsfc|ndrc)
      if [[ "$selection_set" == "true" ]]; then
        echo "error: choose only one skill selection: all, nsfc, or ndrc" >&2
        exit 2
      fi
      selection="$1"
      selection_set="true"
      shift
      ;;
    --target)
      if [[ $# -lt 2 ]]; then
        echo "error: --target requires a directory" >&2
        exit 2
      fi
      require_value "$1" "$2"
      set_target "target" "$2"
      shift 2
      ;;
    --workspace)
      if [[ $# -lt 2 ]]; then
        echo "error: --workspace requires a directory" >&2
        exit 2
      fi
      require_value "$1" "$2"
      set_target "workspace" "$2/.codex/skills"
      shift 2
      ;;
    --copy)
      mode="copy"
      shift
      ;;
    --force)
      force="true"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "error: unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "$selection" in
  all)
    skills=("nsfc-grant-assistant" "ndrc-bid-assistant")
    ;;
  nsfc)
    skills=("nsfc-grant-assistant")
    ;;
  ndrc)
    skills=("ndrc-bid-assistant")
    ;;
esac

if [[ -z "$target_dir" ]]; then
  echo "error: choose a target workspace with --workspace DIR, or pass --target DIR" >&2
  echo >&2
  usage >&2
  exit 2
fi

target_dir="$(physical_path "$target_dir")"
repo_real="$(physical_path "$repo_root")"

case "$target_dir" in
  "$repo_real"|"$repo_real"/*)
    if [[ "$target_dir" != "$repo_real/.codex/skills"* ]]; then
      echo "error: target must not be inside the skill source repository except .codex/skills" >&2
      echo "       use --workspace /path/to/your-project or --target /path/to/your-project/.codex/skills" >&2
      exit 2
    fi
    ;;
esac

mkdir -p -- "$target_dir"

for skill in "${skills[@]}"; do
  src="$repo_root/$skill"
  dest="$target_dir/$skill"
  src_real="$(physical_path "$src")"
  dest_parent_real="$(physical_path "$(dirname "$dest")")"
  dest_real="$dest_parent_real/$(basename "$dest")"

  if [[ ! -f "$src/SKILL.md" ]]; then
    echo "error: missing $src/SKILL.md" >&2
    exit 1
  fi

  case "$dest_real" in
    "$src_real"|"$src_real"/*)
      echo "error: refusing to install $skill into its own source directory: $dest_real" >&2
      exit 2
      ;;
  esac

  if [[ "$dest_real" == "$repo_real/$skill" ]]; then
    echo "error: refusing to replace source skill directory: $dest_real" >&2
    exit 2
  fi

  if [[ -e "$dest" || -L "$dest" ]]; then
    if [[ "$force" != "true" ]]; then
      echo "skip: $dest already exists (use --force to replace)"
      continue
    fi
    rm -rf -- "$dest"
  fi

  if [[ "$mode" == "copy" ]]; then
    cp -R -- "$src" "$dest"
    echo "installed copy: $dest"
  else
    ln -s -- "$src" "$dest"
    echo "installed link: $dest -> $src"
  fi
done

cat <<EOF

Done.
Directory-level skills path:
  $target_dir

Restart Codex or reload the workspace so the skill index is refreshed.
EOF
