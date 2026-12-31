# EcoSlop reads the fresh rewrites while more are being written. It stops itself when memory runs low and picks up again later.
R=runs/round1
while true; do
  last=1; pgrep -f "[n]ative_round.py write" >/dev/null && last=0
  if ls $R/write*/samples.jsonl >/dev/null 2>&1; then
    PYTHONPATH=src:scripts .venv/bin/python scripts/native_round.py signal || exit 1
    HF_HUB_OFFLINE=1 runs/ecoslop/venv/bin/python scripts/human_signal.py scan --texts $R/signal-texts.jsonl --scores $R/signal-scores.jsonl 2>>$R/signal.log &
    job=$!
    while kill -0 $job 2>/dev/null; do
      free=$(memory_pressure | tail -1 | grep -oE "[0-9]+")
      if [ "${free:-100}" -lt 8 ]; then kill $job; echo "paused: $free% memory free"; sleep 120; fi
      sleep 3
    done
    a=$(wc -l < $R/signal-texts.jsonl); b=$(cat $R/signal-scores.jsonl 2>/dev/null | wc -l)
    echo "$(date -u +%H:%M) scored $b of $a"
    [ $last = 1 ] && [ $b -ge $a ] && break
  elif [ $last = 1 ]; then echo "no rewrites"; exit 1
  fi
  sleep 45
done
