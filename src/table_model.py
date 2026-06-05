from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
import numpy as np

class NumpyTableModel(QAbstractTableModel):
    def __init__(self, array2d=None):
        super().__init__()
        self._array = None
        self._is_1d = False
        self.set_array(array2d)

    def set_array(self, array):
        """Sets a new array to display and alerts the view to refresh."""
        self.beginResetModel()
        if array is None:
            self._array = None
            self._is_1d = False
        else:
            # We want to display 1D or 2D arrays
            self._array = array
            self._is_1d = (array.ndim == 1)
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):
        if self._array is None:
            return 0
        if self._is_1d:
            return self._array.shape[0]
        return self._array.shape[0]

    def columnCount(self, parent=QModelIndex()):
        if self._array is None:
            return 0
        if self._is_1d:
            return 1
        return self._array.shape[1]

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or self._array is None:
            return None

        row = index.row()
        col = index.column()

        # Check bounds
        if self._is_1d:
            if row >= self._array.shape[0]:
                return None
            val = self._array[row]
        else:
            if row >= self._array.shape[0] or col >= self._array.shape[1]:
                return None
            val = self._array[row, col]

        if role == Qt.DisplayRole:
            # Format display value
            if isinstance(val, (float, np.floating)):
                # If NaN or Inf, format as string directly
                if np.isnan(val):
                    return "NaN"
                if np.isinf(val):
                    return "Inf" if val > 0 else "-Inf"
                return f"{val:.6g}"
            elif isinstance(val, (complex, np.complexfloating)):
                return f"{val.real:.6g} + {val.imag:.6g}j"
            return str(val)

        elif role == Qt.TextAlignmentRole:
            # Align numeric data to the right, other data to the left
            if self._array.dtype.kind in 'buiufc': # boolean, int, uint, float, complex
                return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            return Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter

        elif role == Qt.ToolTipRole:
            # Display full coordinates and unformatted value in tooltip
            coord = f"[{row}]" if self._is_1d else f"[{row}, {col}]"
            dtype_str = str(self._array.dtype)
            return f"Coord: {coord}\nValue: {val}\nType: {dtype_str}"

        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if self._array is None:
            return None

        if role == Qt.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                if self._is_1d:
                    return "Value"
                return f"Col {section}"
            else:
                return f"Row {section}"

        return None
