"""
Entry point: starts Flask API in a background thread,
then opens pywebview pointing at the built React app.
"""
import sys
import logging
import threading
from pathlib import Path

Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.WARNING,
    handlers=[logging.FileHandler("logs/cleaner.log", encoding="utf-8")],
)

from server import app as flask_app
import webview


def _run_flask():
    flask_app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


if __name__ == "__main__":
    # Start Flask
    t = threading.Thread(target=_run_flask, daemon=True)
    t.start()

    # Wait briefly for Flask to be ready
    import time; time.sleep(0.8)

    webview.create_window(
        "Windows Cleaner Pro",
        url="http://127.0.0.1:5000",
        width=1200,
        height=760,
        min_size=(960, 620),
        frameless=False,
        easy_drag=False,
    )
    webview.start(debug=False)
