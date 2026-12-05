#!/usr/bin/python3
"""Program entry point: start with `python .` or `python __main__.py`.

Owner: alicanli09
"""

from banner import print_banner
from cli import main

if __name__ == "__main__":
    print_banner()
    try:
        main()
    except KeyboardInterrupt:
        # Ctrl+C: quit quietly, without a traceback.
        print("\nGoodbye.")
        raise SystemExit(130)
