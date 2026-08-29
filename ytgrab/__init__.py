import sys

__version__ = "0.1.0"


def launch_tui():
    try:
        from ytgrab.tui import run_tui
    except ImportError:
        sys.exit("pip install textual pillow")
    run_tui()


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] in {"menu", "tui", "--menu"}:
        launch_tui()
        return

    from ytgrab.core import USAGE, main_cli

    if argv[0] in {"-h", "--help", "/?"}:
        print(USAGE, end="")
        return
    main_cli(argv)