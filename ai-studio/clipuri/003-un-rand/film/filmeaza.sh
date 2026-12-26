#!/bin/bash
# filmeaza.sh NUME FOLDER "mesajul": un singur mesaj scris ca de o mână, apoi Claude Code lucrează singur; totul se înregistrează
A=$(cd "$(dirname "$0")" && pwd); L="$A/luari"; N=$1; D=$2; M=$3; mkdir -p "$L"
tmux start-server \; set-option -g focus-events on 2>/dev/null
date +%s.%N > "$L/$N.start"; tmux new-session -d -s film -x 48 -y 24 "'$A/porneste.sh' '$N' '$D'"
for i in $(seq 40); do sleep .5; tmux capture-pane -p -t film | grep -q '^❯' && break; done; sleep 2.5
python3 - "$M" "$L/$N.taste" <<'P'
import subprocess,sys,time,random
random.seed(7); T=[]
for i,c in enumerate(sys.argv[1]):
    T.append(time.time()); subprocess.run(['tmux','send-keys','-t','film','-l',c]); time.sleep(random.uniform(.035,.085)+(.16 if c in '.:,' else 0)+(.05 if c==' ' else 0))
time.sleep(1.1); T.append(time.time()); subprocess.run(['tmux','send-keys','-t','film','Enter']); open(sys.argv[2],'w').write('\n'.join(f'{t:.4f}' for t in T))
P
