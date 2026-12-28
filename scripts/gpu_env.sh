# Project-local environment for the shared GPU server. Usage (repo root): source scripts/gpu_env.sh
AVX_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$AVX_ROOT/.tools/dl/uv-x86_64-unknown-linux-gnu:$PATH"
export UV_CACHE_DIR="$AVX_ROOT/.tools/uv-cache" UV_PYTHON_INSTALL_DIR="$AVX_ROOT/.tools/python" UV_NO_CONFIG=1
export YOLO_CONFIG_DIR="$AVX_ROOT/.tools/yolo_config" MPLCONFIGDIR="$AVX_ROOT/.tools/mpl" YOLO_AUTOINSTALL=False
export TORCH_HOME="$AVX_ROOT/.tools/torch_home" PYTHONNOUSERSITE=1
[ -f "$AVX_ROOT/.venv/bin/activate" ] && source "$AVX_ROOT/.venv/bin/activate"
