# Shared helpers for handover/kaggle/{run,status,fetch}.sh. Sourced, not executed.
# Credentials are never stored in the repo. The official `kaggle` CLI reads them from
# KAGGLE_USERNAME + KAGGLE_KEY, or from ~/.kaggle/kaggle.json (chmod 600), or (newer CLI versions)
# from an API token; see README_TRAINING.md section K1.

AVX_HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AVX_REPO="$(cd "$AVX_HERE/../.." && pwd)"

die() { echo "ERROR: $*" >&2; exit 1; }

need_cmd() { command -v "$1" >/dev/null 2>&1 || die "'$1' not found on PATH ($2)"; }

# Prints the username of the configured Kaggle credentials, or nothing if it cannot be determined.
kaggle_cred_user() {
  if [ -n "${KAGGLE_USERNAME:-}" ]; then
    printf '%s\n' "$KAGGLE_USERNAME"
    return 0
  fi
  local cfg="${KAGGLE_CONFIG_DIR:-$HOME/.kaggle}/kaggle.json"
  if [ -f "$cfg" ]; then
    python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("username",""))' "$cfg"
  fi
}

check_kaggle_ready() {
  need_cmd kaggle "pip install kaggle (official Kaggle API CLI)"
  need_cmd python3 "needed to render JSON"
  local cfg="${KAGGLE_CONFIG_DIR:-$HOME/.kaggle}/kaggle.json"
  if [ -z "${KAGGLE_USERNAME:-}" ] && [ ! -f "$cfg" ] && [ -z "${KAGGLE_API_TOKEN:-}" ]; then
    die "no Kaggle credentials: set KAGGLE_USERNAME and KAGGLE_KEY, or create $cfg (never inside the repo)"
  fi
  case "$cfg" in
    "$AVX_REPO"/*) die "$cfg is inside the repository; keep Kaggle credentials outside it" ;;
  esac
}

# owner/slug check for kernel and dataset references
is_ref() { [[ "$1" =~ ^[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+$ ]]; }

# Links: depends on README_TRAINING.md (K1), handover/README.md; used by run.sh, status.sh, fetch.sh
