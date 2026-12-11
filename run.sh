#!/bin/bash
cd "$(dirname "$0")" || exit 1

P='\033[38;5;135m'; C='\033[38;5;51m'; G='\033[38;5;83m'
Y='\033[38;5;220m'; RD='\033[38;5;203m'; D='\033[2m'; B='\033[1m'; N='\033[0m'

clear
echo -e "${P}${B}"
cat << 'ART'
 _   _
| \ | |_   ___  _____  _ __ __ _
|  \| | | | \ \/ / _ \| '__/ _` |
| |\  | |_| |>  < (_) | | | (_| |
|_| \_|\__, /_/\_\___/|_|  \__,_|
       |___/   PROXY GEN CHECKER
ART
echo -e "${N}${D}────────────────────────────────────────${N}\n"

spin() {
  local pid=$1 msg=$2 f='⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏' i=0
  while kill -0 "$pid" 2>/dev/null; do
    printf "\r ${C}${f:i++%${#f}:1}${N} %s" "$msg"
    sleep 0.1
  done
  wait "$pid"; return $?
}

# python check
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ]; then
  echo -e " ${RD}[-] Python not found.${N} Termux: ${Y}pkg install python${N}"
  exit 1
fi
echo -e " ${G}[+]${N} Python: $($PY --version 2>&1)"

# dependencies
"$PY" -m pip install -q -r requirements.txt >/dev/null 2>&1 &
spin $! "Installing dependencies..."
if [ $? -ne 0 ]; then
  printf "\r ${RD}[-]${N} Dependency install failed. Run: pip install -r requirements.txt\n"
  exit 1
fi
printf "\r ${G}[+]${N} Dependencies ready          \n"

mkdir -p output
echo -e " ${G}[+]${N} Launching Nyxora...\n"
sleep 0.8
exec "$PY" main.py
