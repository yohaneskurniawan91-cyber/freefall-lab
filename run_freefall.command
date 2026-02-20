#!/bin/zsh
cd /Users/yohaneskurniawan || exit 1

APP_PATH="/Users/yohaneskurniawan/streamlit_app.py"
PY_PATH="/Users/yohaneskurniawan/.venv-freefall/bin/python"

if [[ ! -x "$PY_PATH" ]]; then
  echo "Python venv tidak ditemukan di: $PY_PATH"
  echo "Buat ulang venv terlebih dahulu."
  read -k 1 "REPLY?Tekan tombol apa saja untuk keluar..."
  echo
  exit 1
fi

"$PY_PATH" -m streamlit run "$APP_PATH"
