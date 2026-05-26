EXTENSION_DISPLAY = {
    ".pdf": "PDF",
    ".docx": "DOCX",
    ".doc": "DOC",
    ".pptx": "PPTX",
    ".ppt": "PPT",
    ".xlsx": "XLSX",
    ".xls": "XLS",
    ".csv": "CSV",
    ".json": "JSON",
    ".xml": "XML",
    ".html": "HTML",
    ".htm": "HTML",
    ".md": "MD",
    ".txt": "TXT",
    ".epub": "EPUB",
    ".jpg": "JPG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".gif": "GIF",
    ".bmp": "BMP",
    ".webp": "WEBP",
    ".ipynb": "IPYNB",
    ".msg": "MSG",
    ".zip": "ZIP",
}


def get_badge_text(filename: str) -> str:
    import os

    ext = os.path.splitext(filename)[1].lower()
    return EXTENSION_DISPLAY.get(ext, ext.upper().lstrip(".") or "FILE")
