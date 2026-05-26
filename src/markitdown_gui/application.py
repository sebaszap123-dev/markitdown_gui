import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw, Gdk, Gio

from markitdown_gui.window import MarkItDownWindow


class MarkItDownApplication(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="io.github.sebaszap123-dev.MarkItDownGUI",
            flags=Gio.ApplicationFlags.HANDLES_OPEN,
        )
        self.connect("activate", self._on_activate)
        self.connect("open", self._on_open)
        self._setup_css()

    def _setup_css(self):
        css_provider = Gtk.CssProvider()
        css_data = b"""
.badge {
    background-color: alpha(@accent_color, 0.2);
    color: @accent_color;
    border-radius: 4px;
    padding: 2px 6px;
    font-size: 0.8em;
    font-weight: bold;
    min-width: 2.5em;
}
        """
        css_provider.load_from_data(css_data)
        display = Gdk.Display.get_default()
        if display:
            Gtk.StyleContext.add_provider_for_display(
                display,
                css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

    def _on_activate(self, app):
        win = MarkItDownWindow(application=app)
        win.present()

    def _on_open(self, app, files, n_files, hint):
        win = self.get_active_window() or MarkItDownWindow(application=app)
        for gfile in files:
            path = gfile.get_path()
            if path:
                win._add_file_to_list(path)
        win.present()
