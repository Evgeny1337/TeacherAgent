import json
import sys
from datetime import datetime
from pathlib import Path

import httpx

from pipeline.common import (
    RAG_PATH_UPDATE_INFO,
    UPDATE_SECRET,
    rag_endpoint,
)


def compare_version() -> bool:
    if not UPDATE_SECRET:
        raise ValueError("UPDATE_SECRET не задан")

    if getattr(sys, "frozen", False) and getattr(sys, "_MEIPASS", None):
        about = Path(sys._MEIPASS) / "about.json"
    else:
        about = Path(__file__).resolve().parents[1] / "about.json"

    local_date = datetime.fromisoformat(
        json.loads(about.read_text(encoding="utf-8"))["date"].replace("Z", "+00:00")
    )

    response = httpx.get(
        rag_endpoint(RAG_PATH_UPDATE_INFO),
        headers={"X-Api-Key": UPDATE_SECRET},
        timeout=30.0,
    )
    response.raise_for_status()
    remote_date = datetime.fromisoformat(
        response.json()["date"].replace("Z", "+00:00")
    )
    return remote_date > local_date
