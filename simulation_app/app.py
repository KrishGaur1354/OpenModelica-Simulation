"""
Application factory — creates and configures the QApplication instance.
"""

from PyQt6.QtWidgets import QApplication

from simulation_app.main_window import SimulationLauncherWindow
from simulation_app.styles import StyleSheet


class ApplicationFactory:
    """Owns the QApplication lifecycle and wires up the main window."""

    def __init__(self, argv: list[str]) -> None:
        self._app = QApplication(argv)
        self._app.setApplicationName("OpenModelica Simulation Launcher")
        self._app.setApplicationVersion("1.0.0")

        # apply the dark theme globally so every widget inherits it
        self._app.setStyleSheet(StyleSheet.load())

        self._window = SimulationLauncherWindow()

    def run(self) -> int:
        """Show the window and enter the event loop. Returns exit code."""
        self._window.show()
        return self._app.exec()
