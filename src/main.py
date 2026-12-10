"""Start the expense tracker."""

import sys

if __name__ == "__main__":
    if "--console" in sys.argv:
        from console import run
    else:
        from interface import run

    run()
