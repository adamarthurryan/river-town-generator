"""`python -m townkit check <scenario>` and `python -m townkit describe`."""

import sys

from townkit.author.commands import main

if __name__ == "__main__":
    sys.exit(main())
