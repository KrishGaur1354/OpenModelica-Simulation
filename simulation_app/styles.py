"""
Dark theme stylesheet for the OpenModelica Simulation Launcher.
Loaded once at QApplication construction time so every widget inherits it.
"""

DARK_STYLESHEET = """
/* ── Global palette ── */
QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: "Segoe UI", "Noto Sans", sans-serif;
    font-size: 14px;
}

/* ── Group boxes ── */
QGroupBox {
    border: 1px solid #313244;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 12px;
    padding-bottom: 12px;
    padding-left: 16px;
    padding-right: 16px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #89b4fa;
}

/* ── Buttons ── */
QPushButton {
    background-color: #45475a;
    border: 1px solid #585b70;
    border-radius: 6px;
    padding: 8px 18px;
    min-width: 80px;
}
QPushButton:hover {
    background-color: #585b70;
    border-color: #6c7086;
}
QPushButton:pressed {
    background-color: #313244;
}
QPushButton:disabled {
    background-color: #313244;
    color: #6c7086;
    border-color: #313244;
}
QPushButton#primaryButton {
    background-color: #89b4fa;
    color: #1e1e2e;
    border-color: #89b4fa;
    font-weight: 600;
}
QPushButton#primaryButton:hover {
    background-color: #b4befe;
    border-color: #b4befe;
}
QPushButton#primaryButton:pressed {
    background-color: #74c7ec;
    border-color: #74c7ec;
}
QPushButton#dangerButton {
    background-color: #f38ba8;
    color: #1e1e2e;
    border-color: #f38ba8;
    font-weight: 600;
}
QPushButton#dangerButton:hover {
    background-color: #fab387;
    border-color: #fab387;
}

/* ── Line edits / spin boxes ── */
QLineEdit, QSpinBox, QDoubleSpinBox {
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: #89b4fa;
    selection-color: #1e1e2e;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #89b4fa;
}
QSpinBox::up-button, QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 18px;
    border-left: 1px solid #45475a;
    border-top-right-radius: 5px;
    background: #45475a;
}
QSpinBox::down-button, QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 18px;
    border-left: 1px solid #45475a;
    border-bottom-right-radius: 5px;
    background: #45475a;
}

/* ── Plain text edit (log) ── */
QPlainTextEdit {
    background-color: #181825;
    border: 1px solid #313244;
    border-radius: 6px;
    padding: 8px;
    font-family: "Fira Code", "Consolas", "Courier New", monospace;
    font-size: 13px;
    selection-background-color: #89b4fa;
    selection-color: #1e1e2e;
}

/* ── Scroll bars ── */
QScrollBar:vertical {
    background: #181825;
    width: 12px;
    border-radius: 6px;
}
QScrollBar::handle:vertical {
    background: #45475a;
    border-radius: 6px;
    min-height: 24px;
}
QScrollBar::handle:vertical:hover {
    background: #585b70;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background: #181825;
    height: 12px;
    border-radius: 6px;
}
QScrollBar::handle:horizontal {
    background: #45475a;
    border-radius: 6px;
    min-width: 24px;
}
QScrollBar::handle:horizontal:hover {
    background: #585b70;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* ── Labels ── */
QLabel {
    color: #cdd6f4;
}
QLabel#headerLabel {
    font-size: 22px;
    font-weight: 700;
    color: #cba6f7;
}
QLabel#subHeaderLabel {
    font-size: 13px;
    color: #a6adc8;
}
QLabel#statusLabel {
    font-size: 12px;
    color: #a6e3a1;
    font-weight: 600;
    padding: 4px 8px;
    border-radius: 4px;
    background: #313244;
}

/* ── File dialog / misc ── */
QFileDialog QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
}
"""


class StyleSheet:
    """Loads the application-wide stylesheet."""

    @staticmethod
    def load() -> str:
        return DARK_STYLESHEET
