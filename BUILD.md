# MarkItDown GUI — Build and Test Guide

## Local Development (Requires GTK4 System Libraries)

### Prerequisites

```bash
# Install system dependencies
sudo dnf install gtk4-devel libadwaita-devel gtksourceview5-devel webkitgtk6.0

# Install Python dependencies
sudo /usr/bin/pip3 install 'markitdown[pdf,docx,pptx,xlsx]' Markdown
```

### Run Locally

```bash
# From repo root
cd /home/darknight/Documentos/dev/tools/markitdown_gui

# Run with PYTHONPATH
PYTHONPATH=src /usr/bin/python3 -m markitdown_gui

# Or run on Wayland explicitly
GDK_BACKEND=wayland PYTHONPATH=src /usr/bin/python3 -m markitdown_gui

# Or run with X11 fallback
GDK_BACKEND=wayland,x11 PYTHONPATH=src /usr/bin/python3 -m markitdown_gui
```

## Flatpak Build

Flatpak bundles all dependencies, so no system GTK4 needed.

### Generate pip deps (one-time)

```bash
# Install flatpak-builder-tools
pip install flatpak-builder-tools

# Generate the deps JSON file (Flatpak will download and cache these wheels)
flatpak-pip-generator --runtime=org.gnome.Platform//47 \
    'markitdown[pdf,docx,pptx,xlsx]' Markdown \
    -o packaging/flatpak/python3-markitdown-deps

# Commit result to git
git add packaging/flatpak/python3-markitdown-deps.json
git commit -m "Generate Flatpak pip dependencies"
```

### Build and install Flatpak

```bash
# Install Flatpak and GNOME runtime/SDK (one-time)
sudo dnf install flatpak flatpak-builder
flatpak install flathub org.gnome.Sdk//47 org.gnome.Platform//47

# Build from repo root
flatpak-builder --user --install --force-clean build-dir \
    packaging/flatpak/io.github.sebaszap123-dev.MarkItDownGUI.json

# Run the Flatpak version
flatpak run io.github.sebaszap123-dev.MarkItDownGUI
```

### Test Flatpak on Wayland

```bash
# Flatpak respects the host's Wayland socket and GDK_BACKEND
# If host is running Wayland, Flatpak will use Wayland automatically
# Verify with:
flatpak run io.github.sebaszap123-dev.MarkItDownGUI --help

# Check debug info
flatpak run --env=GTK_DEBUG=all io.github.sebaszap123-dev.MarkItDownGUI 2>&1 | grep -i wayland
```

## RPM Build (Fedora)

```bash
# Install build tools
sudo dnf install rpm-build python3-hatchling

# Build from repo root
python3 -m build --sdist  # Creates dist/markitdown-gui-0.1.0.tar.gz

rpmbuild -ba packaging/rpm/markitdown-gui.spec \
    --define="_sourcedir $(pwd)/dist" \
    --define="_topdir $(pwd)/rpmbuild"

# Install
sudo dnf install rpmbuild/RPMS/noarch/markitdown-gui-0.1.0-1.fc44.noarch.rpm

# Run
markitdown-gui
```

## Functional Testing Checklist

### Basic Operations
- [ ] Drag PDF file onto window → appears in left sidebar with "PDF" badge
- [ ] Click on file → markdown appears in center panel, preview on right
- [ ] Click "Convertir todo" → spinner appears, then checkmark
- [ ] Open folder → all supported files are added to list

### File Format Support (test each)
- [ ] PDF → converts correctly
- [ ] DOCX → converts tables and formatting
- [ ] PPTX → extracts text from slides
- [ ] XLSX → converts as Markdown tables
- [ ] HTML → preserves links and structure
- [ ] Images → metadata extracted or LLM description (if set)
- [ ] Unsupported file → error icon, error message shown

### UI Responsiveness
- [ ] Large PDF (50+ pages) → UI stays responsive during conversion
- [ ] Multiple files → batch conversion doesn't freeze UI
- [ ] No "not responding" indicators during conversion

### Wayland-Specific
- [ ] Run on Wayland: `GDK_BACKEND=wayland markitdown-gui`
- [ ] Drag-drop works (GTK4 DnD)
- [ ] Window resizing is smooth
- [ ] Keyboard shortcuts work (Ctrl+O, etc)

### Preview Panel
- [ ] HTML renders correctly (no JS evaluation)
- [ ] Code blocks syntax-colored
- [ ] Tables render with borders
- [ ] Images display (if embedded)
- [ ] Clicking links does NOT open in browser (policy-controlled)

### Editor Panel
- [ ] Markdown syntax highlighting active
- [ ] Line numbers visible
- [ ] Word wrap enabled
- [ ] Can scroll large documents smoothly

## Troubleshooting

### "Namespace Gtk not available for version 4"
- GTK4 system libraries not installed. Run: `sudo dnf install gtk4-devel`
- For Flatpak builds, this is not needed — the runtime provides GTK4

### Wayland preview shows blank
- WebKit2GTK might not be accelerated. In Flatpak, ensure `--device=dri` is set (already configured)
- Try X11 fallback: `GDK_BACKEND=wayland,x11 markitdown-gui`

### Flatpak build fails at "Compiling WebKit"
- This is expected if you didn't use the shared-modules approach
- Use pre-built WebKit from: https://github.com/flathub/shared-modules
- Alternative: Use the simplified manifest that bundles wheels only

### "Permission denied" on DnD or file open
- Flatpak sandbox needs `--filesystem=home` (already configured)
- Verify with: `flatpak info --show io.github.sebaszap123-dev.MarkItDownGUI`

### markitdown conversion fails with "Missing dependency"
- Some formats require optional extras. Ensure Flatpak/system has `markitdown[all]` or selective extras
- Check: `/usr/bin/python3 -c "from markitdown import MarkItDown; print(MarkItDown.__doc__)"`

## Performance Notes

- Conversion runs in background thread (ThreadPoolExecutor, max 2 workers)
- GLib.idle_add used to return results to GTK main loop
- No blocking operations on main thread
- Large PDF conversions (100+ pages) should take 2-5 seconds

## CI/CD Integration

(For future GitHub Actions, etc.)

```yaml
- name: Run tests
  run: pytest

- name: Build Flatpak
  run: flatpak-builder --dry-run build-dir packaging/flatpak/*.json

- name: Build RPM
  run: rpmbuild -ba packaging/rpm/markitdown-gui.spec
```
