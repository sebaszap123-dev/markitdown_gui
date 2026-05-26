from concurrent.futures import ThreadPoolExecutor
from gi.repository import GLib
from markitdown import MarkItDown

from .file_item import FileItem, ConversionStatus


class ConversionWorker:
    def __init__(self, max_workers: int = 2):
        self._executor = ThreadPoolExecutor(max_workers=max_workers)

    def submit(self, item: FileItem, on_done: callable) -> None:
        item.status = ConversionStatus.CONVERTING
        future = self._executor.submit(self._run, item)
        future.add_done_callback(
            lambda f: GLib.idle_add(self._deliver, item, f, on_done)
        )

    def _run(self, item: FileItem) -> str:
        md = MarkItDown()
        result = md.convert(str(item.path))
        return result.markdown

    def _deliver(self, item: FileItem, future, on_done: callable) -> bool:
        exc = future.exception()
        if exc:
            item.status = ConversionStatus.ERROR
            item.error_message = str(exc)
        else:
            item.status = ConversionStatus.DONE
            item.markdown = future.result()
        on_done(item)
        return GLib.SOURCE_REMOVE

    def shutdown(self) -> None:
        self._executor.shutdown(wait=False, cancel_futures=True)
