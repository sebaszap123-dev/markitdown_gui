.PHONY: help install-deps run run-wayland run-x11 flatpak-install flatpak-build flatpak-run rpm-build rpm-install test clean clean-all

help:
	@echo "MarkItDown GUI — Build Targets"
	@echo ""
	@echo "Local (Fedora native):"
	@echo "  make install-deps    Install system GTK4 + Python deps"
	@echo "  make run             Run app (Wayland or X11)"
	@echo "  make run-wayland     Force Wayland backend"
	@echo "  make run-x11         Force X11 backend with Wayland fallback"
	@echo ""
	@echo "Flatpak:"
	@echo "  make flatpak-install Install flatpak-builder + GNOME runtime"
	@echo "  make flatpak-build   Build Flatpak from source"
	@echo "  make flatpak-run     Run installed Flatpak"
	@echo ""
	@echo "RPM:"
	@echo "  make rpm-build       Build RPM package"
	@echo "  make rpm-install     Install built RPM"
	@echo ""
	@echo "Utility:"
	@echo "  make clean           Remove build artifacts"
	@echo "  make clean-all       Remove build artifacts + uninstall app + Python deps"
	@echo "  make test            Run test_imports.py"

# ============================================================================
# LOCAL FEDORA DEVELOPMENT
# ============================================================================

install-deps:
	@echo "Installing GTK4 system dependencies..."
	sudo dnf install gtk4-devel libadwaita-devel gtksourceview5-devel webkitgtk6.0 python3-gobject
	@echo ""
	@echo "Installing Python dependencies..."
	sudo /usr/bin/pip3 install 'markitdown[pdf,docx,pptx,xlsx]' Markdown
	@echo ""
	@echo "✓ Dependencies installed"

run:
	@echo "Running MarkItDown GUI..."
	PYTHONPATH=src /usr/bin/python3 -m markitdown_gui

run-wayland:
	@echo "Running on Wayland backend..."
	GDK_BACKEND=wayland PYTHONPATH=src /usr/bin/python3 -m markitdown_gui

run-x11:
	@echo "Running with Wayland->X11 fallback..."
	GDK_BACKEND=wayland,x11 PYTHONPATH=src /usr/bin/python3 -m markitdown_gui

test:
	@echo "Testing imports..."
	PYTHONPATH=src /usr/bin/python3 test_imports.py

# ============================================================================
# FLATPAK
# ============================================================================

flatpak-install:
	@echo "Installing flatpak + builder..."
	sudo dnf install flatpak flatpak-builder
	@echo ""
	@echo "Installing GNOME SDK/Platform runtime..."
	flatpak install flathub org.gnome.Sdk//47 org.gnome.Platform//47
	@echo ""
	@echo "✓ Flatpak tools installed"

flatpak-build: flatpak-install
	@echo "Building Flatpak..."
	flatpak-builder --user --install --force-clean build-dir \
		packaging/flatpak/io.github.sebaszap123dev.MarkItDownGUI.json
	@echo ""
	@echo "✓ Flatpak built and installed"

flatpak-run:
	@echo "Running Flatpak..."
	flatpak run io.github.sebaszap123dev.MarkItDownGUI

# ============================================================================
# RPM
# ============================================================================

rpm-build:
	@echo "Installing RPM build tools..."
	sudo dnf install rpm-build python3-hatchling python3-build
	@echo ""
	@echo "Building source distribution..."
	/usr/bin/python3 -m build --sdist
	@echo ""
	@echo "Building RPM..."
	rpmbuild -ba packaging/rpm/markitdown-gui.spec \
		--define="_sourcedir $(PWD)/dist" \
		--define="_topdir $(PWD)/rpmbuild"
	@echo ""
	@echo "✓ RPM built at rpmbuild/RPMS/noarch/markitdown-gui-*.noarch.rpm"

rpm-install:
	@echo "Installing RPM..."
	sudo dnf install -y rpmbuild/RPMS/noarch/markitdown-gui-*.noarch.rpm
	@echo "Patching shebang (remove -sP flag added by RPM build)..."
	sudo sed -i 's|/usr/bin/python3 -sP|/usr/bin/python3|' /usr/bin/markitdown-gui
	@echo ""
	@echo "✓ RPM installed. Run: markitdown-gui"

# ============================================================================
# UTILITY
# ============================================================================

clean:
	@echo "Cleaning build artifacts..."
	rm -rf build dist rpmbuild build-dir .pytest_cache __pycache__
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@echo "✓ Cleaned"

clean-all: clean
	@echo "Removing installed Flatpak..."
	flatpak uninstall --user io.github.sebaszap123dev.MarkItDownGUI 2>/dev/null || true
	@echo "Removing installed RPM..."
	sudo dnf remove -y markitdown-gui 2>/dev/null || true
	@echo "Removing Python deps..."
	sudo /usr/bin/pip3 uninstall -y markitdown Markdown 2>/dev/null || true
	@echo "✓ Full clean done"
