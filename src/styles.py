DARK_STYLESHEET = """
QMainWindow {
    background-color: #1e1e24;
}

/* General widgets */
QWidget {
    font-family: "Segoe UI", Arial, Helvetica, sans-serif;
    font-size: 13px;
    color: #f5f6fa;
}

/* Splitter */
QSplitter::handle {
    background-color: #3e3e4d;
}
QSplitter::handle:horizontal {
    width: 2px;
}
QSplitter::handle:vertical {
    height: 2px;
}

/* ScrollBar styling */
QScrollBar:vertical {
    background-color: #1e1e24;
    width: 10px;
    margin: 0px;
}
QScrollBar::handle:vertical {
    background-color: #4e4e5d;
    min-height: 20px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background-color: #00cec9;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    border: none;
    background: none;
    height: 0px;
}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background-color: #1e1e24;
    height: 10px;
    margin: 0px;
}
QScrollBar::handle:horizontal {
    background-color: #4e4e5d;
    min-width: 20px;
    border-radius: 5px;
}
QScrollBar::handle:horizontal:hover {
    background-color: #00cec9;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    border: none;
    background: none;
    width: 0px;
}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: none;
}

/* Table View styling */
QTableView {
    background-color: #2b2b36;
    gridline-color: #3e3e4d;
    border: 1px solid #3e3e4d;
    border-radius: 6px;
    selection-background-color: rgba(0, 206, 201, 0.2);
    selection-color: #ffffff;
    font-family: "Consolas", monospace;
    font-size: 12px;
}
QTableView::item {
    padding: 4px;
}
QTableView::item:hover {
    background-color: #353544;
}

/* Table Headers */
QHeaderView::section {
    background-color: #1e1e24;
    color: #a0a5b5;
    padding: 6px;
    border: 1px solid #3e3e4d;
    font-weight: bold;
}
QHeaderView::section:horizontal {
    border-top: none;
    border-left: none;
}
QHeaderView::section:vertical {
    border-top: none;
    border-left: none;
}

/* Tab Widget styling */
QTabWidget::pane {
    border: 1px solid #3e3e4d;
    background-color: #2b2b36;
    border-radius: 6px;
    top: -1px;
}
QTabBar::tab {
    background-color: #1e1e24;
    color: #a0a5b5;
    border: 1px solid #3e3e4d;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 16px;
    margin-right: 2px;
}
QTabBar::tab:hover {
    background-color: #252530;
}
QTabBar::tab:selected {
    background-color: #2b2b36;
    color: #f5f6fa;
    border-bottom: 2px solid #00cec9;
}

/* Lists and Lists Views (for NPZ keys) */
QListWidget {
    background-color: #2b2b36;
    border: 1px solid #3e3e4d;
    border-radius: 6px;
    padding: 4px;
}
QListWidget::item {
    padding: 8px;
    border-radius: 4px;
    color: #f5f6fa;
}
QListWidget::item:hover {
    background-color: #353544;
}
QListWidget::item:selected {
    background-color: #6c5ce7;
    color: #ffffff;
}

/* Combo Box & Spin Box styling */
QComboBox, QSpinBox {
    background-color: #3e3e4d;
    border: 1px solid #4e4e5d;
    border-radius: 4px;
    padding: 4px 8px;
    color: #f5f6fa;
    min-width: 80px;
}
QComboBox:hover, QSpinBox:hover {
    border-color: #00cec9;
}
QComboBox::drop-down {
    border: none;
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
}
QComboBox QAbstractItemView {
    background-color: #2b2b36;
    border: 1px solid #4e4e5d;
    selection-background-color: #6c5ce7;
    selection-color: #ffffff;
}

/* Buttons */
QPushButton {
    background-color: #3e3e4d;
    border: 1px solid #4e4e5d;
    border-radius: 4px;
    padding: 6px 12px;
    color: #f5f6fa;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #6c5ce7;
    border-color: #6c5ce7;
}
QPushButton:pressed {
    background-color: #5b4bc4;
}

/* Cards (Frame wrappers) */
QFrame#sidebarCard {
    background-color: #2b2b36;
    border: 1px solid #3e3e4d;
    border-radius: 8px;
    padding: 10px;
}

/* Typography elements */
QLabel#titleLabel {
    font-size: 16px;
    font-weight: bold;
    color: #00cec9;
}
QLabel#subtitleLabel {
    font-size: 12px;
    color: #a0a5b5;
}
QLabel#statKey {
    color: #a0a5b5;
    font-weight: bold;
}
QLabel#statVal {
    color: #f5f6fa;
    font-family: "Consolas", monospace;
}

/* Checkbox styling */
QCheckBox {
    spacing: 5px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #4e4e5d;
    border-radius: 3px;
    background-color: #3e3e4d;
}
QCheckBox::indicator:hover {
    border-color: #00cec9;
}
QCheckBox::indicator:checked {
    background-color: #00cec9;
    border-color: #00cec9;
}

/* Drag & Drop Overlay label */
QLabel#dropOverlay {
    background-color: rgba(0, 206, 201, 0.08);
    border: 2px dashed #00cec9;
    border-radius: 12px;
    color: #00cec9;
    font-size: 20px;
    font-weight: bold;
}
"""
