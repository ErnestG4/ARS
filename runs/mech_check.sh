#!/bin/bash
# H1 mech M4: one snapshot of production health (runs/MECH_MONITOR_M4.md §3). Read-only everywhere: it never starts,
# stops or touches a job. Liveness is read from processes and chunk counts, not from the last log line.
#   bash runs/mech_check.sh
R=/home/combust/fmexplorer/ARSv2; M=$R/reread/results/H1/mech
CK="ssh -o BatchMode=yes -o ConnectTimeout=10 -i $HOME/.ssh/id_ed25519_char3080 char@10.0.0.31"
echo "== $(date -Is)"
echo "-- workstation: launchers=$(ps -eo args | grep -c '^bash runs/[m]ech_run.sh') workers=$(ps -eo args | grep -c '[j]obs.py --worker') load=$(cut -d' ' -f1-3 /proc/loadavg)"
echo "   chunks ws=$(find $M/chunks -name '*__workstation.npz' -newer $M/MECH_JOBS.json | wc -l) (M4, since manifest) char_merged=$(find $M/chunks -name '*__char.npz' | wc -l) drain=$(ls $M/chunks/DRAIN_* 2>/dev/null | xargs -n1 basename 2>/dev/null | tr '\n' ' ') stops=$(ls $M/chunks/STOP_* 2>/dev/null | xargs -n1 basename 2>/dev/null | tr '\n' ' ')"
echo "   log: $(grep -E 'checkpoint|exit=|DRAIN|STOP|Traceback|Error' $M/workstation_m4_blocks.log 2>/dev/null | tail -2 | tr '\n' ' ')"
echo "   sync: $(tail -1 $M/sync.log 2>/dev/null)"
echo "   disk: $(df -h $M | tail -1 | awk '{print $4" free"}'); mem: $(free -g | awk '/Mem/{print $7" GB avail"}')"
echo "-- char:"
timeout 40 $CK 'M=~/tmp/claude/ARSv2/reread/results/H1/mech; echo "   up: $(uptime | sed "s/.*load/load/") net: $(ip -br link | awk "\$2==\"UP\"{print \$1}" | tr "\n" " ")"; echo "   firstwave=$(ps -u char -o args | grep -c "[f]irstwave.py") workers=$(ps -u char -o args | grep -c "[j]obs.py --worker") fw_chunks=$(find $M/fw_char/chunks -name "*.npz" 2>/dev/null | wc -l) prod_chunks=$(find $M/chunks -name "*__char.npz" -newer $M/MECH_JOBS.json | wc -l)"; echo "   fw: $(tail -1 $M/firstwave_char.log 2>/dev/null)"; echo "   log: $(grep -E "checkpoint|exit=|DRAIN|STOP|Traceback|Error" $M/char_m4_blocks.log 2>/dev/null | tail -2 | tr "\n" " ")"; echo "   disk: $(df -h ~ | tail -1 | awk "{print \$4}") free; mem: $(free -g | awk "/Mem/{print \$7}") GB avail"' \
  || echo "   UNREACHABLE (ssh exit $?)"
echo "-- spot (read-only):"
timeout 40 ssh -o BatchMode=yes -o ConnectTimeout=10 spot 'echo "   $(uptime | sed "s/.*load/load/") cores=$(nproc) mem_avail=$(free -g | awk "/Mem/{print \$7}")GB who=$(who | wc -l)"; pueue status --json 2>/dev/null | python3 -c "
import json,sys,collections
d=json.load(sys.stdin); c=collections.Counter()
for t in d[\"tasks\"].values():
    s=t[\"status\"]; c[s if isinstance(s,str) else next(iter(s))]+=1
print(\"   pueue:\", dict(c), \"groups:\", {g:(v[\"status\"],v[\"parallel_tasks\"]) for g,v in d[\"groups\"].items()})
" 2>&1 | tail -1' || echo "   UNREACHABLE"
