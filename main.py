#!/usr/bin/env python3
"""Nyxora Proxy Gen Checker - entry point."""
import sys

import handler


def main():
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9+ required.")
    try:
        handler.start()
    except KeyboardInterrupt:
        print("\n\n Bye from Nyxora.\n")


if __name__ == "__main__":
    main()
