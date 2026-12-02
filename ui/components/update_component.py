import asyncio

from nicegui import app, ui

from update.download import download_app
from update.install import install_update
from update.version import compare_version


def mount_update_controls() -> None:
    status = ui.label("").classes("text-white text-caption")
    progress = (
        ui.linear_progress(value=0, show_value=False)
        .classes("w-40")
        .props("color=white")
    )
    progress.set_visibility(False)
    update_btn = ui.button("Обновить").props("flat dense color=white")
    update_btn.set_visibility(False)

    async def check() -> None:
        try:
            needs = await asyncio.to_thread(compare_version)
        except Exception as exc:
            status.text = ""
            ui.notify(f"Проверка обновлений: {exc}", type="warning")
            return
        if needs:
            status.text = "Доступно обновление"
            update_btn.set_visibility(True)
        else:
            status.text = ""
            update_btn.set_visibility(False)

    async def run_update() -> None:
        update_btn.disable()
        progress.set_visibility(True)
        progress.value = 0
        status.text = "Скачивание…"

        try:
            zip_path = await download_app(on_progress=lambda v: setattr(progress, "value", v))
            status.text = "Установка…"
            await asyncio.to_thread(install_update, zip_path)
            ui.notify("Перезапуск…", type="info")
            app.shutdown()
        except Exception as exc:
            status.text = "Доступно обновление"
            update_btn.enable()
            progress.set_visibility(False)
            ui.notify(f"Обновление не удалось: {exc}", type="negative")

    update_btn.on_click(run_update)
    ui.timer(0.1, check, once=True)
