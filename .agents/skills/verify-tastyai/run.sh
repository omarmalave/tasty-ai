set -euo pipefail
mkdir -p outputs
python3 -B evaluate.py
python3 -B - <<'PY' 2>&1 | tee outputs/browser-check.log
import os, subprocess, sys, threading
from chat import Handler, HTTPServer
with HTTPServer(("127.0.0.1", 0), Handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        env = dict(os.environ, CHAT_URL=f"http://127.0.0.1:{server.server_port}/",
                   CHECK_VECTORS="1", LIVE_INTENT="0")
        subprocess.run([sys.executable, "-B", "verify_chat.py"], env=env, check=True)
    finally:
        server.shutdown()
PY
