import gi

gi.require_version("Gtk", "4.0")
gi.require_version("GtkSource", "5")

from gi.repository import Gtk, GtkSource


class EditorPanel(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_hexpand(True)

        self._buf = GtkSource.Buffer()
        lang_mgr = GtkSource.LanguageManager.get_default()
        lang = lang_mgr.get_language("markdown")
        if lang:
            self._buf.set_language(lang)

        scheme_mgr = GtkSource.StyleSchemeManager.get_default()
        scheme = scheme_mgr.get_scheme("Adwaita-dark")
        if scheme:
            self._buf.set_style_scheme(scheme)

        self._view = GtkSource.View(buffer=self._buf)
        self._view.set_editable(False)
        self._view.set_monospace(True)
        self._view.set_show_line_numbers(True)
        self._view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(self._view)
        scrolled.set_hexpand(True)
        scrolled.set_vexpand(True)

        self.append(scrolled)

    def set_markdown(self, text: str) -> None:
        self._buf.set_text(text)

    def get_markdown(self) -> str:
        start = self._buf.get_start_iter()
        end = self._buf.get_end_iter()
        return self._buf.get_text(start, end, False)

    def clear(self) -> None:
        self._buf.set_text("")
