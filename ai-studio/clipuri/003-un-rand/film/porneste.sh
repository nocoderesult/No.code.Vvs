#!/bin/bash
# Deschide un Claude Code adevărat într-un terminal înregistrat.  porneste.sh NUME FOLDER
# CLAUDE_CONFIG_DIR: un dosar de setări curat, în care te-ai logat o dată, ca pe ecran să nu apară numele sau proiectele tale.
A=$(cd "$(dirname "$0")" && pwd); cd "$2"
exec env -u CLAUDECODE BASH_DEFAULT_TIMEOUT_MS=1500000 BASH_MAX_TIMEOUT_MS=1500000 TERM=xterm-256color COLORTERM=truecolor script -q -f -O "$A/luari/$1.log" -T "$A/luari/$1.tim" -c "claude --model ${MODEL:-sonnet} --strict-mcp-config --setting-sources project"
