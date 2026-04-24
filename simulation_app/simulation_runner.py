"""
Simulation runner — wraps QProcess to execute the OpenModelica binary
asynchronously and stream output back to the UI via signals.
"""

import os

from PyQt6.QtCore import QObject, QProcess, pyqtSignal

from simulation_app.validators import SimulationValidator, ValidationResult


class SimulationRunner(QObject):
    """
    Manages a single simulation subprocess.

    Uses QProcess instead of subprocess so the Qt event loop stays
    responsive — pyqt6 doesn't allow ui updates from worker threads,
    so signals are the right mechanism here.
    """

    # emitted when stdout / stderr data arrives
    output_received = pyqtSignal(str)
    # emitted when the process finishes; carries exit code
    simulation_finished = pyqtSignal(int)
    # emitted on validation or process-start errors
    error_occurred = pyqtSignal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._process: QProcess | None = None
        self._validator = SimulationValidator()
        self._result_csv_path: str = ""

    @property
    def is_running(self) -> bool:
        """True while a simulation subprocess is alive."""
        return (
            self._process is not None
            and self._process.state() != QProcess.ProcessState.NotRunning
        )

    @property
    def result_csv_path(self) -> str:
        """Path to the generated CSV result file after a successful run."""
        return self._result_csv_path

    def start(
        self, executable_path: str, start_time: int, stop_time: int
    ) -> None:
        """
        Validate inputs, then launch the simulation executable.

        The override flag format comes from the OpenModelica docs:
        ./executable -override=startTime=X,stopTime=Y
        """
        if self.is_running:
            self.error_occurred.emit("A simulation is already running.")
            return

        # cross-validate all params before touching the process
        result: ValidationResult = self._validator.validate_all(
            executable_path, start_time, stop_time
        )
        if not result.is_valid:
            self.error_occurred.emit(result.error_message)
            return

        self._process = QProcess(self)

        # wire signals before starting so we don't miss early output
        self._process.readyReadStandardOutput.connect(self._on_stdout)
        self._process.readyReadStandardError.connect(self._on_stderr)
        self._process.finished.connect(self._on_finished)
        self._process.errorOccurred.connect(self._on_error)

        # the executable expects its init.xml and writes results
        # in the current working directory, so cd there first
        exe_dir = os.path.dirname(executable_path) or "."
        self._process.setWorkingDirectory(exe_dir)

        # predict where the result csv will land so the ui can plot it
        exe_name = os.path.splitext(os.path.basename(executable_path))[0]
        self._result_csv_path = os.path.join(exe_dir, f"{exe_name}_res.csv")

        # build arguments per openmodelica docs
        override_arg = (
            f"-override=startTime={start_time},stopTime={stop_time}"
        )

        self._process.start(executable_path, [override_arg, "-outputFormat=csv"])

    def stop(self) -> None:
        """Kill a running simulation if one exists."""
        if self.is_running and self._process is not None:
            self._process.kill()

    def _on_stdout(self) -> None:
        """Forward decoded stdout chunks to the ui."""
        if self._process is None:
            return
        data = self._process.readAllStandardOutput()
        text = bytes(data).decode("utf-8", errors="replace")
        self.output_received.emit(text)

    def _on_stderr(self) -> None:
        """Forward stderr separately — errors often show up here."""
        if self._process is None:
            return
        data = self._process.readAllStandardError()
        text = bytes(data).decode("utf-8", errors="replace")
        self.output_received.emit(f"[stderr] {text}")

    def _on_finished(self, exit_code: int, _status: QProcess.ExitStatus) -> None:
        """Notify the ui that the process exited."""
        self.simulation_finished.emit(exit_code)

    def _on_error(self, error: QProcess.ProcessError) -> None:
        """Map QProcess errors to human-readable messages."""
        messages = {
            QProcess.ProcessError.FailedToStart: (
                "Failed to start the executable. "
                "Check that the file exists and is executable."
            ),
            QProcess.ProcessError.Crashed: "The simulation process crashed.",
            QProcess.ProcessError.Timedout: "The simulation process timed out.",
            QProcess.ProcessError.WriteError: "Write error communicating with process.",
            QProcess.ProcessError.ReadError: "Read error communicating with process.",
            QProcess.ProcessError.UnknownError: "An unknown error occurred.",
        }
        msg = messages.get(error, f"Process error: {error}")
        self.error_occurred.emit(msg)
