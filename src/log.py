"""Print everything: every message goes to the console and to out/log.txt."""
import os, sys, time
PATH = os.environ.get("LOG_FILE", "out/log.txt"); T0 = time.time()
def log(*a):
    line = f"[{time.time()-T0:7.1f}s] " + " ".join(str(x) for x in a)
    print(line, flush=True)
    os.makedirs(os.path.dirname(PATH) or ".", exist_ok=True)
    with open(PATH, "a", encoding="utf-8") as f: f.write(line + "\n")
