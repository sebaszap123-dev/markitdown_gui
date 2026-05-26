Name:           markitdown-gui
Version:        0.1.0
Release:        1%{?dist}
Summary:        GTK4 GUI for MarkItDown document-to-Markdown converter
License:        MIT
URL:            https://github.com/sebaszap123-dev/markitdown-gui
Source0:        markitdown_gui-%{version}.tar.gz
BuildArch:      noarch
AutoReqProv:    no

BuildRequires:  python3-devel
BuildRequires:  python3-hatchling

Requires:       python3
Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita
Requires:       gtksourceview5
Requires:       webkitgtk6.0
Requires:       python3-markdown

%description
MarkItDown GUI is a GTK4 desktop application that converts PDF, DOCX,
PPTX, XLSX, and other document formats to Markdown using the markitdown
library. Features a three-panel layout with file list, Markdown editor,
and live HTML preview.

%prep
%autosetup -n markitdown_gui-%{version}

%global __brp_mangle_shebangs_exclude_from markitdown-gui

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files markitdown_gui

install -Dm644 data/io.github.sebaszap123-dev.MarkItDownGUI.desktop \
    %{buildroot}%{_datadir}/applications/io.github.sebaszap123-dev.MarkItDownGUI.desktop

install -Dm644 data/io.github.sebaszap123-dev.MarkItDownGUI.appdata.xml \
    %{buildroot}%{_datadir}/metainfo/io.github.sebaszap123-dev.MarkItDownGUI.appdata.xml

install -Dm644 data/io.github.sebaszap123-dev.MarkItDownGUI.gschema.xml \
    %{buildroot}%{_datadir}/glib-2.0/schemas/io.github.sebaszap123-dev.MarkItDownGUI.gschema.xml

install -Dm644 data/icons/hicolor/scalable/apps/io.github.sebaszap123-dev.MarkItDownGUI.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/io.github.sebaszap123-dev.MarkItDownGUI.svg

%post
/usr/bin/glib-compile-schemas %{_datadir}/glib-2.0/schemas/ &> /dev/null || :
/usr/bin/pip3 install --quiet 'markitdown[pdf,docx,pptx,xlsx]' 2>/dev/null || \
    echo "WARNING: markitdown not installed. Run: sudo pip3 install 'markitdown[pdf,docx,pptx,xlsx]'"

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/markitdown-gui
%{_datadir}/applications/io.github.sebaszap123-dev.MarkItDownGUI.desktop
%{_datadir}/metainfo/io.github.sebaszap123-dev.MarkItDownGUI.appdata.xml
%{_datadir}/icons/hicolor/scalable/apps/io.github.sebaszap123-dev.MarkItDownGUI.svg
%{_datadir}/glib-2.0/schemas/io.github.sebaszap123-dev.MarkItDownGUI.gschema.xml

%changelog
* Sun May 25 2026 Sebastian Zapata <sebaszap123-dev@github.com> - 0.1.0-1
- Initial release
