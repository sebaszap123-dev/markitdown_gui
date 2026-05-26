import gi
from pathlib import Path

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw, Gdk, Gio

from markitdown_gui.conversion.file_item import FileItem
from markitdown_gui.conversion.worker import ConversionWorker
from markitdown_gui.panels.file_list_panel import FileListPanel
from markitdown_gui.panels.editor_panel import EditorPanel
from markitdown_gui.panels.preview_panel import PreviewPanel


class MarkItDownWindow(Adw.ApplicationWindow):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_title("MarkItDown GUI")
        self.set_default_size(1200, 800)

        self._worker = ConversionWorker()
        self._current_item = None

        self._setup_actions()
        self._setup_ui()
        self.connect("destroy", self._on_destroy)

    def _setup_actions(self):
        open_action = Gio.SimpleAction.new("open", None)
        open_action.connect("activate", self._on_open)
        self.add_action(open_action)

        open_folder_action = Gio.SimpleAction.new("open-folder", None)
        open_folder_action.connect("activate", self._on_open_folder)
        self.add_action(open_folder_action)

        convert_all_action = Gio.SimpleAction.new("convert-all", None)
        convert_all_action.connect("activate", self._on_convert_all)
        self.add_action(convert_all_action)

    def _setup_ui(self):
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

        header = Adw.HeaderBar()
        archivo_menu = Gtk.MenuButton()
        archivo_menu.set_label("Archivo")
        archivo_menu.set_menu_model(self._build_archivo_menu())
        header.pack_start(archivo_menu)

        convert_btn = Gtk.Button(label="Convertir todo")
        convert_btn.connect("clicked", self._on_convert_all)
        header.pack_end(convert_btn)

        vbox.append(header)

        self._file_list = FileListPanel()
        self._file_list.connect("file-selected", self._on_file_selected)
        self._file_list.connect("files-added", self._on_files_added)

        self._editor = EditorPanel()
        self._preview = PreviewPanel()

        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        paned.set_start_child(self._editor)
        paned.set_end_child(self._preview)
        paned.set_position(600)
        paned.set_resize_start_child(True)

        content = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        content.append(self._file_list)
        content.append(paned)
        content.set_hexpand(True)

        vbox.append(content)

        self._statusbar = Gtk.Statusbar()
        vbox.append(self._statusbar)

        self.set_content(vbox)
        self._setup_dnd_window()

    def _build_archivo_menu(self):
        menu = Gio.Menu()
        menu.append("Abrir archivo", "win.open")
        menu.append("Abrir carpeta", "win.open-folder")
        menu.append_section(None, Gio.Menu())
        menu.append("Salir", "app.quit")
        return menu

    def _setup_dnd_window(self):
        drop_target = Gtk.DropTarget.new(
            Gdk.FileList, Gdk.DragAction.COPY
        )
        drop_target.connect("drop", self._on_window_drop)
        self.add_controller(drop_target)

    def _on_window_drop(self, target, value, x, y):
        paths = [f.get_path() for f in value if f.get_path()]
        for p in paths:
            self._add_file_to_list(p)
        return True

    def _on_open(self, action, param):
        dialog = Gtk.FileDialog()
        dialog.set_title("Abrir archivos")
        dialog.open_multiple(self, None, self._on_files_opened)

    def _on_files_opened(self, dialog, result):
        try:
            files = dialog.open_multiple_finish(result)
            for gfile in files:
                path = gfile.get_path()
                if path:
                    self._add_file_to_list(path)
        except Exception as e:
            print(f"Error opening files: {e}")

    def _on_open_folder(self, action, param):
        dialog = Gtk.FileDialog()
        dialog.set_title("Abrir carpeta")
        dialog.select_folder(self, None, self._on_folder_selected)

    def _on_folder_selected(self, dialog, result):
        try:
            gfile = dialog.select_folder_finish(result)
            if gfile:
                folder = Path(gfile.get_path())
                supported_exts = {
                    ".pdf", ".docx", ".doc", ".pptx", ".ppt",
                    ".xlsx", ".xls", ".csv", ".json", ".xml",
                    ".html", ".htm", ".md", ".txt", ".epub",
                    ".jpg", ".jpeg", ".png", ".gif", ".bmp",
                    ".webp", ".ipynb", ".msg", ".zip"
                }
                for f in sorted(folder.rglob("*")):
                    if f.is_file() and f.suffix.lower() in supported_exts:
                        self._add_file_to_list(str(f))
        except Exception as e:
            print(f"Error opening folder: {e}")

    def _on_files_added(self, panel, paths):
        for p in paths:
            self._add_file_to_list(p)

    def _add_file_to_list(self, path_str: str):
        item = FileItem(path=Path(path_str))
        self._file_list.add_file(item)

    def _on_file_selected(self, panel, item: FileItem):
        self._current_item = item
        if item.markdown:
            self._editor.set_markdown(item.markdown)
            self._preview.set_markdown(item.markdown)
        else:
            self._editor.clear()
            self._preview.clear()
        self._update_statusbar()

    def _on_convert_all(self, *args):
        items = self._file_list.get_all_items()
        for item in items:
            self._worker.submit(item, self._on_conversion_done)

    def _on_conversion_done(self, item: FileItem):
        self._file_list.update_file_status(item)
        if item == self._current_item:
            self._on_file_selected(None, item)

    def _update_statusbar(self):
        if self._current_item:
            msg = (
                f"{self._current_item.display_name} | "
                f"{len(self._current_item.markdown)} chars"
            )
        else:
            msg = "Ready"
        self._statusbar.remove_all(0)
        self._statusbar.push(0, msg)

    def _on_destroy(self, widget):
        self._worker.shutdown()
