"""`python -m townkit <command>`: see `--help`."""

import sys

from townkit.author.commands import main

if __name__ == "__main__":
    sys.exit(main())
