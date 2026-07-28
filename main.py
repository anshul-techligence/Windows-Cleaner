"""Entry point for Windows Cleaner Pro."""
import sys
import logging
from pathlib import Path

# Setup logging
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("logs/cleaner.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ]
)

from gui.app import App

if __name__ == "__main__":
    app = App()
    app.mainloop()
