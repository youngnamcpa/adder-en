# -*- coding: utf-8 -*-
"""English edition: English screen text for the kit tools.

The kit tools print Korean. In the English edition each tool a user runs calls
`en_screen.on()` from its main guard. That loads `scripts/en_messages.py` and
filters what the tool prints to the screen (stdout and stderr) line by line
through its table of Korean message forms. Files, ledgers, exit codes and
workbook values are not touched.

Set ADDER_SCREEN=ko to see the original Korean text.
"""
import os
import sys


def on():
    """Turn the English screen layer on for this process (no effect when it is missing or turned off)."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(os.path.dirname(here), "scripts")
    if path not in sys.path:
        sys.path.append(path)
    try:
        import en_messages
    except ImportError:
        return False
    return en_messages.install()
