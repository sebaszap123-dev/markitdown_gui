import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, Pango

from markitdown_gui.conversion.file_item import FileItem, ConversionStatus
from markitdown_gui.utils.mime_utils import get_badge_text


class FileRow(Gtk.ListBoxRow):
    def __init__(self, item: FileItem):
        super().__init__()
        self.item = item

        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        box.set_margin_start(8)
        box.set_margin_end(8)
        box.set_margin_top(6)
        box.set_margin_bottom(6)

        self._spinner = Gtk.Spinner()
        self._status_icon = Gtk.Image.new_from_icon_name("emblem-ok-symbolic")
        self._badge = Gtk.Label(label=get_badge_text(item.display_name))
        self._badge.add_css_class("caption")
        self._badge.add_css_class("badge")

        self._name_label = Gtk.Label(label=item.display_name, xalign=0)
        self._name_label.set_hexpand(True)
        self._name_label.set_ellipsize(Pango.EllipsizeMode.MIDDLE)

        box.append(self._badge)
        box.append(self._name_label)
        box.append(self._spinner)
        box.append(self._status_icon)
        self.set_child(box)
        self.update_status(item)

    def update_status(self, item: FileItem):
        match item.status:
            case ConversionStatus.CONVERTING:
                self._spinner.start()
                self._spinner.set_visible(True)
                self._status_icon.set_visible(False)
            case ConversionStatus.DONE:
                self._spinner.stop()
                self._spinner.set_visible(False)
                self._status_icon.set_from_icon_name("emblem-ok-symbolic")
                self._status_icon.set_visible(True)
            case ConversionStatus.ERROR:
                self._spinner.stop()
                self._spinner.set_visible(False)
                self._status_icon.set_from_icon_name("dialog-warning-symbolic")
                self._status_icon.set_visible(True)
            case ConversionStatus.PENDING:
                self._spinner.stop()
                self._spinner.set_visible(False)
                self._status_icon.set_visible(False)


class FileListPanel(Gtk.Box):
    __gsignals__ = {
        "file-selected": (0, None, (object,)),
        "files-added": (0, None, (object,)),
    }

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_size_request(250, -1)

        self._items: dict[str, FileItem] = {}
        self._rows: dict[str, FileRow] = {}

        self._list = Gtk.ListBox()
        self._list.connect("row-selected", self._on_row_selected)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(self._list)
        scrolled.set_vexpand(True)

        self.append(scrolled)
        self._setup_dnd()

    def _setup_dnd(self):
        drop_target = Gtk.DropTarget.new(
            Gdk.FileList, Gdk.DragAction.COPY
        )
        drop_target.connect("drop", self._on_drop)
        self.add_controller(drop_target)

    def _on_drop(self, target, value, x, y):
        paths = [f.get_path() for f in value if f.get_path()]
        if paths:
            self.emit("files-added", paths)
        return True

    def add_file(self, item: FileItem) -> None:
        path_str = str(item.path)
        if path_str not in self._items:
            self._items[path_str] = item
            row = FileRow(item)
            self._rows[path_str] = row
            self._list.append(row)

    def remove_file(self, path_str: str) -> None:
        if path_str in self._rows:
            row = self._rows.pop(path_str)
            row.get_parent().remove(row)
            del self._items[path_str]

    def update_file_status(self, item: FileItem) -> None:
        path_str = str(item.path)
        if path_str in self._rows:
            self._items[path_str] = item
            self._rows[path_str].update_status(item)

    def get_selected_item(self) -> FileItem | None:
        selected_row = self._list.get_selected_row()
        if selected_row:
            path_str = str(selected_row.item.path)
            return self._items.get(path_str)
        return None

    def get_all_items(self) -> list[FileItem]:
        return list(self._items.values())

    def _on_row_selected(self, listbox, row):
        if row:
            self.emit("file-selected", row.item)
