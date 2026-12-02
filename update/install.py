import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

CACHE_DIR = Path.home() / "Library/Caches/TeacherAgent"


def install_update(zip_path: Path) -> None:
    if not (getattr(sys, "frozen", False) and getattr(sys, "_MEIPASS", None)):
        raise RuntimeError(
            "Установка обновления доступна только в собранном приложении"
        )

    extract_dir = CACHE_DIR / "new"
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as archive:
        archive.extractall(extract_dir)

    new_app = extract_dir / "TeacherAgent.app"
    if not new_app.is_dir():
        raise FileNotFoundError("В архиве нет TeacherAgent.app")

    old_app = Path(sys.executable).resolve().parents[2]
    if old_app.suffix != ".app":
        raise RuntimeError(f"Не удалось определить путь к .app: {old_app}")

    helper_src = Path(sys._MEIPASS) / "update" / "install_helper.sh"
    helper = CACHE_DIR / "install_helper.sh"
    shutil.copy2(helper_src, helper)
    helper.chmod(0o755)

    subprocess.Popen(
        ["bash", str(helper), str(old_app), str(new_app)],
        start_new_session=True,
    )
