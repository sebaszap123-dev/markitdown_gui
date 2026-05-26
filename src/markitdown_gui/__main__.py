import sys
from markitdown_gui.application import MarkItDownApplication


def main():
    app = MarkItDownApplication()
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
