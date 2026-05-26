#!/usr/bin/env python3
import sys
import gi

gi.require_version('GLib', '2.0')
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('GtkSource', '5')
gi.require_version('WebKit', '6.0')

from gi.repository import Gtk, Adw, GtkSource, WebKit

print("✓ GTK4 stack loaded successfully")

# Test internal modules
sys.path.insert(0, 'src')

try:
    from markitdown_gui.conversion.file_item import FileItem, ConversionStatus
    from markitdown_gui.conversion.worker import ConversionWorker
    print("✓ Conversion layer imports OK")
except Exception as e:
    print(f"✗ Conversion layer failed: {e}")
    sys.exit(1)

try:
    from markitdown_gui.panels.file_list_panel import FileListPanel
    from markitdown_gui.panels.editor_panel import EditorPanel
    from markitdown_gui.panels.preview_panel import PreviewPanel
    print("✓ UI panels imports OK")
except Exception as e:
    print(f"✗ UI panels failed: {e}")
    sys.exit(1)

try:
    from markitdown_gui.application import MarkItDownApplication
    print("✓ Application class imports OK")
except Exception as e:
    print(f"✗ Application failed: {e}")
    sys.exit(1)

print("\n✓ All imports successful!")
