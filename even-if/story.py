"""What the engine loads: SHOT=<id>  -> that shot."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import shots  # noqa: E402


def build():
    return shots.SHOTS[os.environ["SHOT"]]().build()
