import os
from pathlib import Path

CURRENT_DIR = Path(os.path.dirname(os.path.abspath(__file__)))

ENCM_DIR = os.environ.get(
    "QUTICAL_CHARTS_DIR",
    CURRENT_DIR / ".." / "data"
)

QGIS_SERVER_URL = os.environ.get(
    "QGIS_SERVER_URL",
    "http://127.0.0.1:9080/ows"
)
