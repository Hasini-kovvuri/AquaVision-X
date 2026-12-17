#!/usr/bin/env bash
# BUG-006 / FIX-006 acceptance test for scripts/wsl.sh (Testing agent, TR-003).
# Run from Git Bash on Windows (the environment agents use):   bash tests/wsl/wsl_wrapper_acceptance.sh
# (tests/test_wsl_wrapper.py runs it through Git Bash's bash.exe when pytest runs inside WSL.)
# The tricky arguments are literal in THIS file, so the only hops tested are the real ones:
# Git Bash -> scripts/wsl.sh -> wsl.exe --exec -> Linux. Exit 0 = every check passed.
set -u
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "${here}/../.." && pwd)"
W="${AVX_WSL_WRAPPER_UNDER_TEST:-${repo}/scripts/wsl.sh}"  # override only for mutation checks
fails=0
check() {  # name expected observed
    if [ "$2" = "$3" ]; then echo "PASS $1"; else echo "FAIL $1: expected [$2] observed [$3]"; fails=$((fails + 1)); fi
}

# 1. exit codes are the Linux command's own (non-zero and zero), read in Git Bash after the wrapper
bash "$W" false;                                  check exit_false_is_1 1 "$?"
bash "$W" sh -c 'exit 7';                         check exit_7 7 "$?"
bash "$W" true;                                   check exit_true_is_0 0 "$?"
bash "$W" python -c 'import sys; sys.exit(3)';    check exit_python_venv_3 3 "$?"
bash "$W" sh -c 'exit 0';                         check exit_sh_0 0 "$?"
bash "$W" definitely-not-a-command-xyz 2>/dev/null; rc=$?
if [ "$rc" -ne 0 ]; then echo "PASS exit_missing_command_nonzero ($rc)"; else echo "FAIL exit_missing_command_nonzero: 0"; fails=$((fails + 1)); fi
# a failing command inside a script run by the wrapper keeps its status through a pipeline there
bash "$W" bash -c 'set -o pipefail; false | cat'; check exit_pipeline_pipefail_1 1 "$?"
# the original BUG-006 symptom: $? read INSIDE the wrapped shell must be the real status (was 0)
check inner_status_not_preexpanded 'inner=1' "$(bash "$W" bash -c 'false; echo "inner=$?"')"

# 2. arguments arrive verbatim: spaces, quotes, backslashes, $, empty, newline escape text, glob chars
out="$(bash "$W" python -c 'import json, sys; print(json.dumps(sys.argv[1:]))' \
    'a b' "c'd" 'e"f' 'g\h' '$HOME' '' 'x\ny' '*' '  lead' 'semi;colon' '`tick`' 'end\')"
check args_verbatim '["a b", "c'"'"'d", "e\"f", "g\\h", "$HOME", "", "x\\ny", "*", "  lead", "semi;colon", "`tick`", "end\\"]' "$out"

# 3. environment: repo root as cwd, GLIBC_TUNABLES set, python -> .venv-linux, also from another dir
check cwd_is_repo_root "$(bash "$W" wslpath -a -u "$(cygpath -m "$repo")" | tr -d '\r')" "$(bash "$W" pwd)"
check glibc_tunables glibc.rtld.execstack=2 "$(bash "$W" printenv GLIBC_TUNABLES)"
check python_is_venv "$(bash "$W" pwd)/.venv-linux/bin/python" \
    "$(bash "$W" python -c 'import sys; print(sys.executable)')"
check runs_from_other_dir 5 "$(cd / && bash "$W" sh -c 'exit 5'; echo $?)"

# 4. no arguments -> usage, exit 2
bash "$W" 2>/dev/null;                            check no_args_exit_2 2 "$?"

echo "wsl_wrapper_acceptance: ${fails} failure(s)"
[ "$fails" -eq 0 ]
