import os
import numpy as np

class NumpyDataLoader:
    def __init__(self):
        self.file_path = None
        self.is_npz = False
        self.npz_keys = []
        self.current_key = None
        
        # Raw data loaded from file
        self._raw_data = None  # NumPy array (for npy) or np.load object (for npz)
        self.active_array = None  # The currently selected NumPy array
        
        # Slicing state for higher-dimensional active_array
        # Maps axis index (0 to N-3) to current slice index
        self.slice_indices = {}

    def load(self, file_path):
        """Loads a .npy or .npz file."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        self.file_path = file_path
        self.slice_indices = {}
        
        # Reset previous states
        if isinstance(self._raw_data, np.lib.npyio.NpzFile):
            self._raw_data.close()
            
        self._raw_data = None
        self.active_array = None
        
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.npz':
            self.is_npz = True
            # Load with mmap_mode to avoid loading everything into memory at once
            self._raw_data = np.load(file_path, allow_pickle=True)
            self.npz_keys = sorted(list(self._raw_data.keys()))
            if self.npz_keys:
                self.set_active_key(self.npz_keys[0])
            else:
                raise ValueError("NPZ file is empty.")
        else:
            self.is_npz = False
            self.npz_keys = []
            self.current_key = None
            # Use mmap_mode='r' for memory-efficient loading of large files
            try:
                self._raw_data = np.load(file_path, allow_pickle=True, mmap_mode='r')
            except ValueError:
                # Fallback if mmap is not supported (e.g. object arrays)
                self._raw_data = np.load(file_path, allow_pickle=True)
            self.active_array = self._raw_data
            self._init_slicing()

    def set_active_key(self, key):
        """Switches the active array in an .npz file."""
        if not self.is_npz or not self._raw_data:
            return
        if key not in self._raw_data:
            raise KeyError(f"Key '{key}' not found in NPZ archive.")
        self.current_key = key
        # Read the array from the NPZ container (mmap is handled internally by npz)
        self.active_array = self._raw_data[key]
        self.slice_indices = {}
        self._init_slicing()

    def _init_slicing(self):
        """Initializes slice indices to 0 for all dimensions before the last two."""
        if self.active_array is None:
            return
        ndim = self.active_array.ndim
        if ndim > 2:
            # Slices all dimensions up to N-2
            for axis in range(ndim - 2):
                self.slice_indices[axis] = 0

    def set_slice_index(self, axis, index):
        """Sets the slice index for a specific axis of a multi-dimensional array."""
        if self.active_array is None:
            return
        if axis < 0 or axis >= self.active_array.ndim - 2:
            raise ValueError(f"Invalid axis {axis} for slicing.")
        
        max_idx = self.active_array.shape[axis]
        if index < 0 or index >= max_idx:
            raise ValueError(f"Slice index {index} out of bounds for axis {axis} with size {max_idx}.")
            
        self.slice_indices[axis] = index

    def get_current_2d_slice(self):
        """
        Extracts a 2D view of the active array based on slice_indices.
        If array is 1D: returns it as 1D.
        If array is 2D: returns it directly.
        If array is N-D: returns a 2D slice matching the last two dimensions.
        """
        if self.active_array is None:
            return None
            
        ndim = self.active_array.ndim
        if ndim <= 2:
            return self.active_array
            
        # Build indexing tuple
        # e.g., for 4D array, index_tuple will be (slice_indices[0], slice_indices[1], slice(:, :))
        idx_list = []
        for axis in range(ndim - 2):
            idx_list.append(self.slice_indices.get(axis, 0))
        
        idx_list.append(slice(None)) # Height (H)
        idx_list.append(slice(None)) # Width (W)
        
        # Use tuple indexing to slice
        sliced = self.active_array[tuple(idx_list)]
        
        # If it's a memory-mapped array, convert to in-memory array for visual ops
        if hasattr(sliced, 'base') and sliced.base is not None:
            return np.array(sliced)
        return sliced

    def get_metadata(self):
        """Returns metadata about the active array."""
        if self.active_array is None:
            return {}
            
        shape = self.active_array.shape
        dtype = self.active_array.dtype
        size = self.active_array.size
        itemsize = self.active_array.itemsize
        total_bytes = size * itemsize
        
        # Human-readable size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if total_bytes < 1024.0:
                readable_size = f"{total_bytes:.2f} {unit}"
                break
            total_bytes /= 1024.0
        else:
            readable_size = f"{total_bytes:.2f} TB"
            
        return {
            "shape": shape,
            "ndim": self.active_array.ndim,
            "dtype": str(dtype),
            "size": size,
            "readable_size": readable_size,
        }

    def get_statistics(self, sliced_only=True):
        """
        Computes basic statistics for the active array/slice.
        If sliced_only is True, stats are computed only on the current 2D/1D slice (faster for large arrays).
        """
        arr = self.get_current_2d_slice() if sliced_only else self.active_array
        if arr is None or arr.size == 0:
            return {}
            
        # For object arrays or strings, mathematical stats fail
        if arr.dtype.kind not in 'iufc':  # integer, unsigned, float, complex
            return {
                "min": "N/A",
                "max": "N/A",
                "mean": "N/A",
                "std": "N/A",
                "non_zero": "N/A",
                "non_zero_ratio": "N/A",
                "nan_count": "N/A",
                "nan_ratio": "N/A"
            }
            
        try:
            # Use nan-safe versions to avoid crashing on arrays with NaNs
            arr_min = np.nanmin(arr)
            arr_max = np.nanmax(arr)
            arr_mean = np.nanmean(arr)
            arr_std = np.nanstd(arr)
            non_zero = np.count_nonzero(arr)
            
            # Non-zero ratio
            total_elements = arr.size
            non_zero_pct = (non_zero / total_elements) * 100 if total_elements > 0 else 0.0
            
            # Count NaNs (only check for float/complex arrays)
            if np.issubdtype(arr.dtype, np.floating) or np.issubdtype(arr.dtype, np.complexfloating):
                nan_count = np.isnan(arr).sum()
            else:
                nan_count = 0
            nan_pct = (nan_count / total_elements) * 100 if total_elements > 0 else 0.0
            
            # Formatting values nicely
            fmt = lambda v: f"{v:.6g}" if isinstance(v, (float, np.floating)) else str(v)
            pct_fmt = lambda v: f"{v:.2f}%"
            
            return {
                "min": fmt(arr_min),
                "max": fmt(arr_max),
                "mean": fmt(arr_mean),
                "std": fmt(arr_std),
                "non_zero": str(non_zero),
                "non_zero_ratio": pct_fmt(non_zero_pct),
                "nan_count": str(nan_count),
                "nan_ratio": pct_fmt(nan_pct)
            }
        except Exception as e:
            return {
                "error": str(e),
                "min": "Error",
                "max": "Error",
                "mean": "Error",
                "std": "Error",
                "non_zero": "Error",
                "non_zero_ratio": "Error",
                "nan_count": "Error",
                "nan_ratio": "Error"
            }

    def close(self):
        """Closes the NPZ file if open."""
        if isinstance(self._raw_data, np.lib.npyio.NpzFile):
            self._raw_data.close()
        self._raw_data = None
        self.active_array = None
        self.file_path = None
