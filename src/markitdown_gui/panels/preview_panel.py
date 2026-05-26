import gi

gi.require_version("Gtk", "4.0")
gi.require_version("WebKit", "6.0")

from gi.repository import Gtk, WebKit
import markdown as md_lib


HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #cdd6f4;
            background-color: #1e1e2e;
            padding: 20px;
            max-width: 900px;
            margin: 0 auto;
        }}
        h1, h2, h3, h4, h5, h6 {{
            margin-top: 20px;
            margin-bottom: 10px;
            font-weight: 600;
        }}
        h1 {{ font-size: 2em; color: #89b4fa; }}
        h2 {{ font-size: 1.6em; color: #89b4fa; }}
        h3 {{ font-size: 1.3em; }}
        a {{ color: #89b4fa; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        code {{
            background-color: #313244;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: "Courier New", monospace;
        }}
        pre {{
            background-color: #313244;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            margin: 10px 0;
        }}
        pre code {{
            padding: 0;
            background: none;
        }}
        blockquote {{
            border-left: 4px solid #89b4fa;
            padding-left: 15px;
            margin: 10px 0;
            color: #a6adc8;
        }}
        table {{
            border-collapse: collapse;
            margin: 10px 0;
            width: 100%;
        }}
        th, td {{
            border: 1px solid #45475a;
            padding: 8px 12px;
            text-align: left;
        }}
        th {{
            background-color: #313244;
            font-weight: bold;
        }}
        ul, ol {{
            margin: 10px 0;
            padding-left: 30px;
        }}
        li {{
            margin: 5px 0;
        }}
        img {{
            max-width: 100%;
            height: auto;
            margin: 10px 0;
            border-radius: 5px;
        }}
    </style>
</head>
<body>
{body}
</body>
</html>
"""


class PreviewPanel(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.set_hexpand(True)

        settings = WebKit.Settings()
        settings.set_enable_javascript(False)
        settings.set_enable_write_console_messages_to_stdout(False)

        self._webview = WebKit.WebView(settings=settings)
        self._webview.connect("decide-policy", self._on_decide_policy)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_child(self._webview)
        scrolled.set_hexpand(True)
        scrolled.set_vexpand(True)

        self.append(scrolled)
        self._md = md_lib.Markdown(
            extensions=["tables", "fenced_code", "nl2br"]
        )

    def set_markdown(self, text: str) -> None:
        html_body = self._md.convert(text)
        self._md.reset()
        full_html = HTML_TEMPLATE.format(body=html_body)
        self._webview.load_html(full_html, "about:blank")

    def clear(self) -> None:
        self._webview.load_html("<html><body></body></html>", "about:blank")

    def _on_decide_policy(self, wv, decision, decision_type):
        if decision_type == WebKit.PolicyDecisionType.NAVIGATION_ACTION:
            action = decision.get_navigation_action()
            if (
                action.get_navigation_type()
                != WebKit.NavigationType.OTHER
            ):
                decision.ignore()
                return True
        return False
