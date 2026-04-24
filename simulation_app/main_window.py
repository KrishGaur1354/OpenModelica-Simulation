"""
Main window and UI widget classes for the simulation launcher.
"""

import csv
import os
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from simulation_app.simulation_runner import SimulationRunner


class SimulationLauncherWindow(QMainWindow):
    """
    Primary application window.
    Lets the user pick an executable, set start/stop times,
    run the simulation, watch live output, and view result plots.
    """

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("OpenModelica Simulation Launcher")
        self.setMinimumSize(900, 640)

        self._runner = SimulationRunner(self)
        self._runner.output_received.connect(self._append_output)
        self._runner.simulation_finished.connect(self._on_simulation_finished)
        self._runner.error_occurred.connect(self._on_error)

        self._setup_ui()
        self._reset_status()

    # ── UI construction ───────────────────────────────────────────

    def _setup_ui(self) -> None:
        central = QWidget(self)
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)

        # Header
        header = QLabel("OpenModelica Simulation Launcher")
        header.setObjectName("headerLabel")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        sub = QLabel("Run compiled Modelica executables with configurable start/stop times")
        sub.setObjectName("subHeaderLabel")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(sub)

        layout.addSpacing(8)

        # Executable group
        exe_group = QGroupBox("Executable")
        exe_layout = QHBoxLayout(exe_group)
        exe_layout.setSpacing(10)

        self._exe_edit = QLineEdit()
        self._exe_edit.setPlaceholderText("Select a compiled OpenModelica binary...")
        self._exe_edit.setReadOnly(True)
        exe_layout.addWidget(self._exe_edit, stretch=1)

        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_executable)
        exe_layout.addWidget(browse_btn)

        layout.addWidget(exe_group)

        # Parameters group
        param_group = QGroupBox("Simulation Parameters")
        param_layout = QHBoxLayout(param_group)
        param_layout.setSpacing(20)

        # Start time
        st_layout = QHBoxLayout()
        st_layout.setSpacing(8)
        st_label = QLabel("Start Time:")
        self._start_spin = QSpinBox()
        self._start_spin.setRange(0, 4)
        self._start_spin.setValue(0)
        self._start_spin.setSuffix(" s")
        self._start_spin.setToolTip("0 ≤ start < stop < 5")
        st_layout.addWidget(st_label)
        st_layout.addWidget(self._start_spin)
        param_layout.addLayout(st_layout)

        # Stop time
        sp_layout = QHBoxLayout()
        sp_layout.setSpacing(8)
        sp_label = QLabel("Stop Time:")
        self._stop_spin = QSpinBox()
        self._stop_spin.setRange(1, 4)
        self._stop_spin.setValue(4)
        self._stop_spin.setSuffix(" s")
        self._stop_spin.setToolTip("0 ≤ start < stop < 5")
        sp_layout.addWidget(sp_label)
        sp_layout.addWidget(self._stop_spin)
        param_layout.addLayout(sp_layout)

        # Link start/stop so start < stop always
        self._start_spin.valueChanged.connect(self._enforce_time_bounds)
        self._stop_spin.valueChanged.connect(self._enforce_time_bounds)

        param_layout.addStretch(1)
        layout.addWidget(param_group)

        # Action buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self._run_btn = QPushButton("Run Simulation")
        self._run_btn.setObjectName("primaryButton")
        self._run_btn.setToolTip("Launch the simulation")
        self._run_btn.clicked.connect(self._run_simulation)
        btn_layout.addWidget(self._run_btn)

        self._stop_btn = QPushButton("Stop")
        self._stop_btn.setObjectName("dangerButton")
        self._stop_btn.setToolTip("Kill the running simulation")
        self._stop_btn.setEnabled(False)
        self._stop_btn.clicked.connect(self._stop_simulation)
        btn_layout.addWidget(self._stop_btn)

        self._clear_btn = QPushButton("Clear Log")
        self._clear_btn.setToolTip("Clear the output panel")
        self._clear_btn.clicked.connect(self._clear_log)
        btn_layout.addWidget(self._clear_btn)

        btn_layout.addStretch(1)
        layout.addLayout(btn_layout)

        # Status label
        self._status_label = QLabel("Ready")
        self._status_label.setObjectName("statusLabel")
        layout.addWidget(self._status_label)

        # Tabs: Log + Plot
        self._tabs = QTabWidget()

        # Log tab
        log_container = QWidget()
        log_layout = QVBoxLayout(log_container)
        log_layout.setContentsMargins(8, 8, 8, 8)
        self._log = QPlainTextEdit()
        self._log.setReadOnly(True)
        self._log.setPlaceholderText("Simulation output will appear here...")
        self._log.setMaximumBlockCount(5000)
        log_layout.addWidget(self._log)
        self._tabs.addTab(log_container, "Live Output")

        # Plot tab
        plot_container = QWidget()
        plot_layout = QVBoxLayout(plot_container)
        plot_layout.setContentsMargins(8, 8, 8, 8)
        self._figure = Figure(figsize=(6, 4), dpi=100)
        self._figure.patch.set_facecolor("#181825")
        self._canvas = FigureCanvas(self._figure)
        plot_layout.addWidget(self._canvas)
        self._tabs.addTab(plot_container, "Results Plot")

        layout.addWidget(self._tabs, stretch=1)

    # ── Slots / callbacks ─────────────────────────────────────────

    def _browse_executable(self) -> None:
        home = str(Path.home())
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Compiled OpenModelica Executable",
            home,
            "All Files (*)",
        )
        if file_path:
            self._exe_edit.setText(file_path)
            self._append_output(f"[info] Selected executable: {file_path}")

    def _enforce_time_bounds(self) -> None:
        start = self._start_spin.value()
        stop = self._stop_spin.value()
        if start >= stop:
            if self.sender() is self._start_spin:
                self._stop_spin.setValue(min(start + 1, 4))
            else:
                self._start_spin.setValue(max(stop - 1, 0))

    def _run_simulation(self) -> None:
        exe = self._exe_edit.text().strip()
        start = self._start_spin.value()
        stop = self._stop_spin.value()

        self._log.clear()
        self._figure.clear()
        self._canvas.draw()
        self._tabs.setCurrentIndex(0)
        self._append_output(
            f"[info] Starting simulation: {exe}\n"
            f"       override=startTime={start},stopTime={stop}\n"
        )
        self._set_status("Running...", "#fab387")
        self._run_btn.setEnabled(False)
        self._stop_btn.setEnabled(True)

        self._runner.start(exe, start, stop)

    def _stop_simulation(self) -> None:
        self._runner.stop()
        self._append_output("[info] Stop requested.")
        self._set_status("Stopped", "#f38ba8")
        self._run_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)

    def _clear_log(self) -> None:
        self._log.clear()

    def _append_output(self, text: str) -> None:
        self._log.appendPlainText(text.rstrip("\n"))
        scrollbar = self._log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _on_simulation_finished(self, exit_code: int) -> None:
        self._run_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)
        if exit_code == 0:
            self._set_status("Finished successfully", "#a6e3a1")
            self._append_output(f"[info] Simulation finished (exit code {exit_code}).")
            csv_path = self._runner.result_csv_path
            if csv_path and os.path.isfile(csv_path):
                self._plot_results(csv_path)
        else:
            self._set_status(f"Finished with error (code {exit_code})", "#f38ba8")
            self._append_output(f"[error] Simulation exited with code {exit_code}.")

    def _on_error(self, message: str) -> None:
        self._run_btn.setEnabled(True)
        self._stop_btn.setEnabled(False)
        self._set_status("Error", "#f38ba8")
        self._append_output(f"[error] {message}")
        QMessageBox.critical(self, "Simulation Error", message)

    def _plot_results(self, csv_path: str) -> None:
        try:
            time_data = []
            var_data: dict[str, list[float]] = {}
            with open(csv_path, newline="") as f:
                reader = csv.reader(f)
                header = next(reader)
                for col in header[1:]:
                    var_data[col] = []
                for row in reader:
                    if not row:
                        continue
                    time_data.append(float(row[0]))
                    for i, col in enumerate(header[1:], start=1):
                        var_data[col].append(float(row[i]))

            self._figure.clear()
            ax = self._figure.add_subplot(111)
            ax.set_facecolor("#181825")
            ax.tick_params(colors="#cdd6f4")
            ax.xaxis.label.set_color("#cdd6f4")
            ax.yaxis.label.set_color("#cdd6f4")
            ax.title.set_color("#cba6f7")
            for spine in ax.spines.values():
                spine.set_color("#45475a")

            plotted = False
            for col, values in var_data.items():
                if col.startswith("der("):
                    continue
                ax.plot(time_data, values, label=col, linewidth=1.5)
                plotted = True

            if plotted:
                ax.set_xlabel("Time (s)")
                ax.set_ylabel("Value")
                ax.set_title("Simulation Results")
                ax.legend(facecolor="#1e1e2e", edgecolor="#45475a", labelcolor="#cdd6f4")
                ax.grid(True, alpha=0.3, color="#45475a")
            else:
                ax.text(
                    0.5, 0.5, "No plottable variables found",
                    ha="center", va="center", transform=ax.transAxes,
                    color="#cdd6f4", fontsize=12,
                )

            self._canvas.draw()
            self._tabs.setCurrentIndex(1)
            self._append_output(f"[info] Plot generated from {csv_path}")
        except Exception as exc:
            self._append_output(f"[warning] Could not plot results: {exc}")

    # ── Helpers ───────────────────────────────────────────────────

    def _set_status(self, text: str, color: str) -> None:
        self._status_label.setText(text)
        self._status_label.setStyleSheet(
            f"QLabel#statusLabel {{ color: {color}; background: #313244; }}"
        )

    def _reset_status(self) -> None:
        self._set_status("Ready", "#a6e3a1")
