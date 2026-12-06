#!/usr/bin/env python

import logging

"""
The main entry point. Invoke as `python_module_project' or
 `python -m python_module_project'.
"""

import sys


def main() -> None:
    logging.basicConfig(level=logging.INFO)

    try:
        from .cli import main as cli_main

        cli_main()
        sys.exit(0)
    except KeyboardInterrupt:
        sys.exit(1)


if __name__ == "__main__":
    main()
