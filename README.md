# MarkItDown GUI

A simple, user-friendly GTK4 desktop application that converts PDF, Word documents, PowerPoint presentations, Excel spreadsheets, and other file formats directly to Markdown.

## Features

- **Drag-and-drop support** — drop files onto the window or sidebar
- **Multiple format support** — PDF, DOCX, PPTX, XLSX, HTML, images, EPUB, CSV, JSON, and more
- **Live preview** — see the rendered Markdown in real-time
- **Syntax-highlighted editor** — GtkSource.View with Markdown language support
- **Batch conversion** — convert multiple files at once
- **Native Wayland support** — first-class support for modern Linux desktops
- **Clean, intuitive UI** — split-panel layout with file list, editor, and preview

## Requirements

- Python 3.12+
- GTK 4.10+
- libadwaita 1.5+
- GtkSource 5+
- WebKit2GTK 4.1+

## Installation

### From source (local development)

```bash
# Clone the repository
git clone https://github.com/sebaszap123-dev/markitdown-gui
cd markitdown_gui

# Install dependencies
sudo /usr/bin/pip3 install 'markitdown[pdf,docx,pptx,xlsx]' Markdown

# Run
PYTHONPATH=src /usr/bin/python3 -m markitdown_gui
```

### Flatpak

```bash
# Build and install
flatpak-builder --user --install --force-clean build-dir \
    packaging/flatpak/io.github.sebaszap123-dev.MarkItDownGUI.json

# Run
flatpak run io.github.sebaszap123-dev.MarkItDownGUI
```

### RPM (Fedora)

```bash
# Build
python3 -m build --sdist
rpmbuild -ba packaging/rpm/markitdown-gui.spec \
    --define "_sourcedir dist/" --define "_topdir $HOME/rpmbuild"

# Install
sudo dnf install ~/rpmbuild/RPMS/noarch/markitdown-gui-*.rpm
```

## Usage

1. **Open files**: Use the "Archivo" menu or drag and drop files onto the window
2. **Select a file**: Click on a file in the left sidebar to view its conversion
3. **Batch convert**: Click "Convertir todo" to convert all files
4. **Copy or save**: Use keyboard shortcuts or right-click to save/copy the Markdown

## Development

```bash
# Install dev dependencies
pip3 install -r requirements-dev.txt

# Run with Wayland backend explicitly
GDK_BACKEND=wayland PYTHONPATH=src /usr/bin/python3 -m markitdown_gui

# Code formatting
black src/

# Type checking
mypy src/

# Tests (when available)
pytest
```

## Architecture

- **conversion/worker.py** — ThreadPoolExecutor-based background conversion (non-blocking UI)
- **panels/** — Modular UI components (file list, editor, preview)
- **application.py** — GTK application entry point
- **window.py** — Main window layout and event handling

## License

MIT License — see LICENSE file for details

## Contributing

Contributions welcome! Please open an issue or submit a pull request on GitHub.

## Roadmap

- [ ] Settings dialog for conversion options
- [ ] Recent files list
- [ ] Theme selection (light/dark)
- [ ] Custom save templates
- [ ] Plugin system for custom converters
