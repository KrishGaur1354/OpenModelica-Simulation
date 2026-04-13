"""
Entry point for the simulation launcher app.
Run with: python -m simulation_app
"""

import sys

from simulation_app.app import ApplicationFactory


def main() -> None:
    """Bootstrap the qt event loop and show the main window."""
    factory = ApplicationFactory(sys.argv)
    sys.exit(factory.run())


if __name__ == "__main__":
    main()
