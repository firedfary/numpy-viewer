import sys
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QSplitter, QFileDialog, QTabWidget, QTableView, QListWidget, 
    QLabel, QSlider, QFrame, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QAction

# Import local components
from data_loader import NumpyDataLoader
from table_model import NumpyTableModel
from plot_widget import PlotWidget
from styles import DARK_STYLESHEET

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Window settings
        self.setWindowTitle("NumPy Viewer")
        self.resize(1100, 750)
        self.setMinimumSize(800, 500)
        
        # Enable drag and drop
        self.setAcceptDrops(True)
        
        # Core data engine and model
        self.data_loader = NumpyDataLoader()
        self.table_model = NumpyTableModel()
        
        # Initialize UI components
        self.init_menu()
        self.init_ui()
        
        # Apply custom stylesheet
        self.setStyleSheet(DARK_STYLESHEET)
        
        # Drag & Drop overlay setup
        self.overlay = QLabel("Drop .npy or .npz file here", self)
        self.overlay.setObjectName("dropOverlay")
        self.overlay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.overlay.hide()
        
        # Open file if path is passed via CLI / Windows "Open With"
        if len(sys.argv) > 1:
            file_path = sys.argv[1]
            # PyInstaller sometimes passes arguments we should ignore, check extension
            if os.path.exists(file_path) and os.path.splitext(file_path)[1].lower() in ['.npy', '.npz']:
                self.load_file(file_path)

    def init_menu(self):
        """Creates the application menu bar."""
        menubar = self.menuBar()
        
        # File Menu
        file_menu = menubar.addMenu("File")
        
        open_action = QAction("Open File...", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.select_file)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Help Menu
        help_menu = menubar.addMenu("Help")
        
        assoc_action = QAction("Windows File Association Info", self)
        assoc_action.triggered.connect(self.show_association_info)
        help_menu.addAction(assoc_action)
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def init_ui(self):
        """Builds the main layout and widgets."""
        # Main central splitter
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.setCentralWidget(main_splitter)
        
        # --- LEFT SIDEBAR PANEL (Scrollable) ---
        sidebar_scroll = QScrollArea(self)
        sidebar_scroll.setWidgetResizable(True)
        sidebar_scroll.setFrameShape(QFrame.Shape.NoFrame)
        sidebar_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        sidebar_widget = QWidget()
        sidebar_layout = QVBoxLayout(sidebar_widget)
        sidebar_layout.setContentsMargins(10, 10, 10, 10)
        sidebar_layout.setSpacing(12)
        
        # File Path & Info Card
        info_card = QFrame()
        info_card.setObjectName("sidebarCard")
        info_layout = QVBoxLayout(info_card)
        info_layout.setSpacing(6)
        
        self.title_lbl = QLabel("No File Loaded")
        self.title_lbl.setObjectName("titleLabel")
        self.title_lbl.setWordWrap(True)
        
        self.path_lbl = QLabel("Drag & drop a file here or use File menu")
        self.path_lbl.setObjectName("subtitleLabel")
        self.path_lbl.setWordWrap(True)
        
        info_layout.addWidget(self.title_lbl)
        info_layout.addWidget(self.path_lbl)
        
        info_layout.addSpacing(6)
        
        # Meta info grids
        self.meta_shape = self.create_meta_row(info_layout, "Shape:")
        self.meta_dtype = self.create_meta_row(info_layout, "Data Type:")
        self.meta_size = self.create_meta_row(info_layout, "Total Size:")
        
        sidebar_layout.addWidget(info_card)
        
        # NPZ Archive Keys Card
        self.npz_card = QFrame()
        self.npz_card.setObjectName("sidebarCard")
        npz_layout = QVBoxLayout(self.npz_card)
        
        npz_title = QLabel("NPZ Archive Keys")
        npz_title.setObjectName("statKey")
        npz_layout.addWidget(npz_title)
        
        self.keys_list = QListWidget()
        self.keys_list.setMinimumHeight(120)
        self.keys_list.currentTextChanged.connect(self.on_npz_key_selected)
        npz_layout.addWidget(self.keys_list)
        
        sidebar_layout.addWidget(self.npz_card)
        self.npz_card.hide() # Hidden by default, shown for .npz
        
        # Slicing Sliders Card (for dimensions > 2)
        self.slice_card = QFrame()
        self.slice_card.setObjectName("sidebarCard")
        self.slice_layout = QVBoxLayout(self.slice_card)
        
        slice_title = QLabel("Dimension Slice Controls")
        slice_title.setObjectName("statKey")
        self.slice_layout.addWidget(slice_title)
        
        self.slider_container = QWidget()
        self.slider_layout = QVBoxLayout(self.slider_container)
        self.slider_layout.setContentsMargins(0, 0, 0, 0)
        self.slider_layout.setSpacing(10)
        self.slice_layout.addWidget(self.slider_container)
        
        sidebar_layout.addWidget(self.slice_card)
        self.slice_card.hide() # Hidden by default
        
        # Statistics Card
        stats_card = QFrame()
        stats_card.setObjectName("sidebarCard")
        stats_layout = QVBoxLayout(stats_card)
        stats_layout.setSpacing(6)
        
        stats_title = QLabel("Active Slice Statistics")
        stats_title.setObjectName("titleLabel")
        stats_title.setStyleSheet("font-size: 14px; color: #6c5ce7;")
        stats_layout.addWidget(stats_title)
        stats_layout.addSpacing(4)
        
        self.stat_min = self.create_meta_row(stats_layout, "Min:")
        self.stat_max = self.create_meta_row(stats_layout, "Max:")
        self.stat_mean = self.create_meta_row(stats_layout, "Mean:")
        self.stat_std = self.create_meta_row(stats_layout, "Std Dev:")
        self.stat_nonzero = self.create_meta_row(stats_layout, "Non-zeros:")
        self.stat_nonzero_ratio = self.create_meta_row(stats_layout, "Non-zero %:")
        self.stat_nan_count = self.create_meta_row(stats_layout, "NaN Count:")
        self.stat_nan_ratio = self.create_meta_row(stats_layout, "NaN %:")
        
        sidebar_layout.addWidget(stats_card)
        sidebar_layout.addStretch() # Push everything up
        
        sidebar_scroll.setWidget(sidebar_widget)
        main_splitter.addWidget(sidebar_scroll)
        
        # --- RIGHT WORKSPACE TAB PANEL ---
        self.tabs = QTabWidget()
        main_splitter.addWidget(self.tabs)
        
        # Tab 1: Table View
        table_container = QWidget()
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(6, 6, 6, 6)
        
        self.table_view = QTableView(self)
        self.table_view.setModel(self.table_model)
        self.table_view.setAlternatingRowColors(False)
        table_layout.addWidget(self.table_view)
        self.tabs.addTab(table_container, "Table View")
        
        # Tab 2: Visual Plot View
        self.plot_widget = PlotWidget(self)
        self.tabs.addTab(self.plot_widget, "Visualization View")
        
        # Set splitter layout ratios (300px sidebar, remainder workspace)
        main_splitter.setSizes([300, 800])

    def create_meta_row(self, layout, label_text):
        """Creates a grid row for metadata or stats."""
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)
        
        key_lbl = QLabel(label_text)
        key_lbl.setObjectName("statKey")
        val_lbl = QLabel("-")
        val_lbl.setObjectName("statVal")
        val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        row_layout.addWidget(key_lbl)
        row_layout.addWidget(val_lbl)
        layout.addWidget(row_widget)
        return val_lbl

    # --- DRAG AND DROP HANDLERS ---
    def resizeEvent(self, event):
        """Adjusts drag & drop overlay size to match the window size."""
        super().resizeEvent(event)
        self.overlay.setGeometry(0, 0, self.width(), self.height())

    def dragEnterEvent(self, event: QDragEnterEvent):
        """Triggered when dragging files over the window."""
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            # Ensure it is a file and ends with .npy or .npz
            if urls and urls[0].isLocalFile():
                ext = os.path.splitext(urls[0].toLocalFile())[1].lower()
                if ext in ['.npy', '.npz']:
                    event.acceptProposedAction()
                    self.overlay.show()
                    self.overlay.raise_()

    def dragLeaveEvent(self, event):
        """Triggered when dragging leaves the window boundary."""
        self.overlay.hide()

    def dropEvent(self, event: QDropEvent):
        """Triggered when file is dropped."""
        self.overlay.hide()
        urls = event.mimeData().urls()
        if urls and urls[0].isLocalFile():
            file_path = urls[0].toLocalFile()
            self.load_file(file_path)

    # --- FILE ACTIONS ---
    def select_file(self):
        """Opens a QFileDialog to select a .npy or .npz file."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open NumPy File", "", 
            "NumPy Files (*.npy *.npz);;All Files (*)"
        )
        if file_path:
            self.load_file(file_path)

    def load_file(self, file_path):
        """Instructs the data loader to load the file and updates GUI."""
        try:
            self.data_loader.load(file_path)
            
            # Update path labels
            self.title_lbl.setText(os.path.basename(file_path))
            self.path_lbl.setText(file_path)
            
            if self.data_loader.is_npz:
                self.npz_card.show()
                # Populate keys
                self.keys_list.blockSignals(True)
                self.keys_list.clear()
                self.keys_list.addItems(self.data_loader.npz_keys)
                self.keys_list.setCurrentRow(0)
                self.keys_list.blockSignals(False)
            else:
                self.npz_card.hide()
                
            self.update_active_array_display()
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.title_lbl.setText("Error Loading File")
            self.path_lbl.setText(str(e))
            self.clear_displays()

    def on_npz_key_selected(self, key):
        """Triggered when user clicks a different array key in NPZ list."""
        if not key:
            return
        try:
            self.data_loader.set_active_key(key)
            self.update_active_array_display()
        except Exception as e:
            self.title_lbl.setText("Error Switching Key")
            self.path_lbl.setText(str(e))
            self.clear_displays()

    def update_active_array_display(self):
        """Refreshes sidebar details, slicing sliders, table view and plot view."""
        meta = self.data_loader.get_metadata()
        if not meta:
            self.clear_displays()
            return
            
        # Update sidebar file details
        self.meta_shape.setText(str(meta["shape"]))
        self.meta_dtype.setText(meta["dtype"])
        self.meta_size.setText(meta["readable_size"])
        
        # Build slicing sliders if dimensions > 2
        self.build_slicing_sliders(meta["shape"])
        
        # Refresh table and plots
        self.refresh_views()

    def build_slicing_sliders(self, shape):
        """Clears existing slicing controls and rebuilds them for higher dimensional arrays."""
        # Clear previous sliders
        while self.slider_layout.count():
            item = self.slider_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        ndim = len(shape)
        if ndim <= 2:
            self.slice_card.hide()
            return
            
        self.slice_card.show()
        
        # Generate a slider for each dimension up to N-2
        for axis in range(ndim - 2):
            axis_size = shape[axis]
            
            slider_row = QWidget()
            row_lay = QVBoxLayout(slider_row)
            row_lay.setContentsMargins(0, 0, 0, 5)
            row_lay.setSpacing(2)
            
            # Label
            lbl = QLabel(f"Dim {axis} (size {axis_size}): slice 0")
            lbl.setObjectName("subtitleLabel")
            row_lay.addWidget(lbl)
            
            # Slider
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setMinimum(0)
            slider.setMaximum(axis_size - 1)
            slider.setValue(0)
            
            # Keep index captured in lambda
            slider.valueChanged.connect(
                lambda val, ax=axis, label=lbl, size=axis_size: self.on_slice_changed(ax, val, label, size)
            )
            
            row_lay.addWidget(slider)
            self.slider_layout.addWidget(slider_row)

    def on_slice_changed(self, axis, val, label, size):
        """Triggered when a slider is moved to slice N-D arrays."""
        label.setText(f"Dim {axis} (size {size}): slice {val}")
        self.data_loader.set_slice_index(axis, val)
        self.refresh_views()

    def refresh_views(self):
        """Re-reads the current slice and updates both table and plot panels."""
        slice_2d = self.data_loader.get_current_2d_slice()
        
        # Update table model
        self.table_model.set_array(slice_2d)
        
        # Update plotting widget
        self.plot_widget.update_plot(slice_2d)
        
        # Update statistics card
        stats = self.data_loader.get_statistics(sliced_only=True)
        if stats:
            self.stat_min.setText(stats.get("min", "-"))
            self.stat_max.setText(stats.get("max", "-"))
            self.stat_mean.setText(stats.get("mean", "-"))
            self.stat_std.setText(stats.get("std", "-"))
            self.stat_nonzero.setText(stats.get("non_zero", "-"))
            self.stat_nonzero_ratio.setText(stats.get("non_zero_ratio", "-"))
            self.stat_nan_count.setText(stats.get("nan_count", "-"))
            self.stat_nan_ratio.setText(stats.get("nan_ratio", "-"))
        else:
            self.clear_stats_labels()

    def clear_displays(self):
        """Resets all display components back to blank states."""
        self.table_model.set_array(None)
        self.plot_widget.clear_plot()
        self.meta_shape.setText("-")
        self.meta_dtype.setText("-")
        self.meta_size.setText("-")
        self.clear_stats_labels()
        self.slice_card.hide()

    def clear_stats_labels(self):
        """Resets statistics labels to dashes."""
        self.stat_min.setText("-")
        self.stat_max.setText("-")
        self.stat_mean.setText("-")
        self.stat_std.setText("-")
        self.stat_nonzero.setText("-")
        self.stat_nonzero_ratio.setText("-")
        self.stat_nan_count.setText("-")
        self.stat_nan_ratio.setText("-")

    # --- HELP ACTIONS ---
    def show_association_info(self):
        """Displays dialog explaining file association steps in Windows."""
        from PySide6.QtWidgets import QMessageBox
        
        info = (
            "<h3>Windows File Association Instructions</h3>"
            "<p>To open <b>.npy</b> and <b>.npz</b> files directly by double-clicking:</p>"
            "<ol>"
            "<li>Right-click any <b>.npy</b> file in Windows Explorer.</li>"
            "<li>Select <b>Open With</b> &rarr; <b>Choose another app</b>.</li>"
            "<li>Browse and select the compiled <b>numpy_viewer.exe</b>.</li>"
            "<li>Check the box <b>'Always use this app to open .npy files'</b>.</li>"
            "<li>Repeat the same process for <b>.npz</b> files.</li>"
            "</ol>"
            "<p><i>Note: We also provide a automatic registry script <b>register_association.py</b> in the codebase.</i></p>"
        )
        QMessageBox.information(self, "Windows File Association Help", info)

    def show_about(self):
        """Displays About Dialog."""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.about(
            self, "About NumPy Viewer",
            "<h3>NumPy Viewer v1.0</h3>"
            "<p>A premium desktop visualization tool for NumPy array files (.npy, .npz).</p>"
            "<p>Built with PySide6 & Matplotlib.</p>"
        )

    def closeEvent(self, event):
        """Safely cleans up file resources on application exit."""
        self.data_loader.close()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
