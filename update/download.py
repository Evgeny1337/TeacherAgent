from pathlib import Path
from typing import Optional, Callable

import httpx

from pipeline.common import (
    RAG_PATH_UPDATE_DOWNLOAD,
    UPDATE_SECRET,
    rag_endpoint,
)


async def download_app(on_progress: Optional[Callable[[float], None]] = None):
    if not UPDATE_SECRET:
        raise ValueError("UPDATE_SECRET не задан")

    zip_path = Path.home() / "Library/Caches/TeacherAgent/TeacherAgent.zip"
    zip_path.parent.mkdir(parents=True, exist_ok=True)

    async with httpx.AsyncClient(timeout=httpx.Timeout(30.0, read=600.0)) as client:
        async with client.stream(
            "GET",
            rag_endpoint(RAG_PATH_UPDATE_DOWNLOAD),
            headers={"X-Api-Key": UPDATE_SECRET},
        ) as response:
            response.raise_for_status()

            total_size = int(response.headers.get("Content-Length", 0))
            downloaded = 0

            with zip_path.open("wb") as zip_file:
                async for chunk in response.aiter_bytes(chunk_size=8192):
                    zip_file.write(chunk)
                    downloaded += len(chunk)

                    if total_size > 0 and on_progress:
                        on_progress(downloaded / total_size)

    return zip_path
