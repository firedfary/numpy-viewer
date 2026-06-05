import matplotlib
matplotlib.use('QtAgg')

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QCheckBox, QSizePolicy
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np

class PlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Define modern colors (Dark Slate / Charcoal Theme)
        self.bg_color = '#2b2b36'
        self.text_color = '#f5f6fa'
        self.accent_color = '#00cec9'
        self.grid_color = '#444454'
        
        # Configure Matplotlib styling defaults for dark theme
        matplotlib.rcParams['text.color'] = self.text_color
        matplotlib.rcParams['axes.labelcolor'] = self.text_color
        matplotlib.rcParams['xtick.color'] = self.text_color
        matplotlib.rcParams['ytick.color'] = self.text_color
        matplotlib.rcParams['figure.facecolor'] = self.bg_color
        matplotlib.rcParams['axes.facecolor'] = self.bg_color
        matplotlib.rcParams['axes.edgecolor'] = self.grid_color
        
        # Set up UI layouts
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(6)
        
        # Controls Toolbar (Horizontal layout at the top of the plot area)
        self.controls_layout = QHBoxLayout()
        self.controls_layout.setContentsMargins(10, 5, 10, 5)
        self.controls_layout.setSpacing(15)
        
        # Colormap selector
        self.controls_layout.addWidget(QLabel("Colormap:", self))
        self.cmap_combo = QComboBox(self)
        self.colormaps = [
            'viridis', 'plasma', 'inferno', 'magma', 'cividis', 
            'gray', 'bone', 'seismic', 'coolwarm', 'RdBu', 'jet'
        ]
        self.cmap_combo.addItems(self.colormaps)
        self.cmap_combo.setCurrentText('viridis')
        self.cmap_combo.currentTextChanged.connect(self.on_settings_changed)
        self.controls_layout.addWidget(self.cmap_combo)
        
        # Aspect Ratio Selector (Auto / Equal)
        self.controls_layout.addWidget(QLabel("Aspect:", self))
        self.aspect_combo = QComboBox(self)
        self.aspect_combo.addItems(['auto', 'equal'])
        self.aspect_combo.setCurrentText('auto')
        self.aspect_combo.currentTextChanged.connect(self.on_settings_changed)
        self.controls_layout.addWidget(self.aspect_combo)
        
        # Grid Checkbox
        self.grid_checkbox = QCheckBox("Show Grid", self)
        self.grid_checkbox.setChecked(True)
        self.grid_checkbox.toggled.connect(self.on_settings_changed)
        self.controls_layout.addWidget(self.grid_checkbox)
        
        # Colorbar Checkbox
        self.colorbar_checkbox = QCheckBox("Show Colorbar", self)
        self.colorbar_checkbox.setChecked(True)
        self.colorbar_checkbox.toggled.connect(self.on_settings_changed)
        self.controls_layout.addWidget(self.colorbar_checkbox)
        
        # Spacer to push everything to the left
        self.controls_layout.addStretch()
        
        self.layout.addLayout(self.controls_layout)
        
        # Matplotlib Figure & Canvas
        self.figure = Figure(figsize=(6, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.ax = self.figure.add_subplot(111)
        
        # Matplotlib Navigation Toolbar (zoom, pan, save)
        self.nav_toolbar = NavigationToolbar(self.canvas, self)
        
        # Apply QSS to navigation toolbar for seamless dark look
        self.nav_toolbar.setStyleSheet("""
            QToolBar {
                background: #1e1e24;
                border: none;
                padding: 4px;
            }
            QToolButton {
                background: transparent;
                border: none;
                border-radius: 4px;
                color: #f5f6fa;
                padding: 4px;
            }
            QToolButton:hover {
                background: #2b2b36;
            }
        """)
        
        self.layout.addWidget(self.canvas)
        self.layout.addWidget(self.nav_toolbar)
        
        # Current data being plotted
        self.current_array = None
        self.colorbar = None
        
        # Initial draw
        self.clear_plot()

    def clear_plot(self, message="No Array Loaded"):
        """Clears the plot and displays a placeholder message."""
        self.ax.clear()
        
        if self.colorbar is not None:
            try:
                self.colorbar.remove()
            except Exception:
                pass
            self.colorbar = None
            
        self.ax.text(0.5, 0.5, message, 
                     color=self.text_color, 
                     fontsize=14, 
                     ha='center', va='center', 
                     transform=self.ax.transAxes)
        
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.canvas.draw()

    def update_plot(self, array):
        """Updates the plot with the new NumPy array (1D or 2D)."""
        self.current_array = array
        
        if array is None or array.size == 0:
            self.clear_plot()
            return
            
        # Mathematical plot ops fail on strings/object arrays
        if array.dtype.kind not in 'iufc': # int, uint, float, complex
            self.clear_plot(f"Cannot plot non-numeric array type: {array.dtype}")
            return
            
        self.ax.clear()
        
        # Clean up existing colorbar
        if self.colorbar is not None:
            try:
                self.colorbar.remove()
            except Exception:
                pass
            self.colorbar = None
            
        try:
            # Check dimensions
            if array.ndim == 1:
                # 1D line plot
                self.ax.plot(array, color=self.accent_color, linewidth=1.5)
                self.ax.grid(self.grid_checkbox.isChecked(), color=self.grid_color, linestyle='--', alpha=0.5)
                # Show axis tickers
                self.ax.set_xlabel("Index")
                self.ax.set_ylabel("Value")
                self.cmap_combo.setEnabled(False)
                self.aspect_combo.setEnabled(False)
                self.colorbar_checkbox.setEnabled(False)
            else:
                # 2D heatmap plot
                self.cmap_combo.setEnabled(True)
                self.aspect_combo.setEnabled(True)
                self.colorbar_checkbox.setEnabled(True)
                
                # Plot matrix
                im = self.ax.imshow(
                    array, 
                    cmap=self.cmap_combo.currentText(), 
                    aspect=self.aspect_combo.currentText(),
                    interpolation='nearest'
                )
                
                self.ax.grid(self.grid_checkbox.isChecked(), color=self.grid_color, linestyle=':', alpha=0.3)
                
                if self.colorbar_checkbox.isChecked():
                    self.colorbar = self.figure.colorbar(im, ax=self.ax)
                    self.colorbar.ax.yaxis.set_tick_params(color=self.text_color, labelcolor=self.text_color)
                    
            self.figure.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            self.clear_plot(f"Plotting Error:\n{str(e)}")

    def on_settings_changed(self, *args):
        """Triggered when colormap, aspect, grid, or colorbar preferences change."""
        if self.current_array is not None:
            self.update_plot(self.current_array)
