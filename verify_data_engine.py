import os
import sys
import numpy as np

sys.path.insert(0, os.path.abspath("src"))
from data_loader import NumpyDataLoader
from table_model import NumpyTableModel

def test_data_loader():
    print("Testing NumpyDataLoader...")
    loader = NumpyDataLoader()
    
    # 1. Test 1D array
    loader.load("test_data/test_1d.npy")
    meta = loader.get_metadata()
    assert meta["shape"] == (100,)
    assert meta["dtype"] == "float64"
    stats = loader.get_statistics()
    assert float(stats["min"]) >= -1.0 and float(stats["max"]) <= 1.0
    assert "non_zero_ratio" in stats
    assert "nan_count" in stats
    assert "nan_ratio" in stats
    print("[OK] 1D array loaded and verified successfully.")
    
    # 2. Test 2D array
    loader.load("test_data/test_2d_int.npy")
    meta = loader.get_metadata()
    assert meta["shape"] == (10, 15)
    stats = loader.get_statistics()
    assert stats["min"] == "0"
    assert stats["max"] == str(9 * 14)
    print("[OK] 2D array loaded and verified successfully.")
    
    # 3. Test 3D array (Slicing)
    loader.load("test_data/test_3d.npy")
    meta = loader.get_metadata()
    assert meta["shape"] == (5, 256, 256)
    assert meta["ndim"] == 3
    assert len(loader.slice_indices) == 1
    assert loader.slice_indices[0] == 0  # Initial index
    
    # Slice 2D shape check
    slice_2d = loader.get_current_2d_slice()
    assert slice_2d.shape == (256, 256)
    
    # Change slice index
    loader.set_slice_index(0, 3)
    assert loader.slice_indices[0] == 3
    slice_2d_new = loader.get_current_2d_slice()
    assert slice_2d_new.shape == (256, 256)
    print("[OK] 3D array slicing verified successfully.")
    
    # 4. Test NPZ Archive
    loader.load("test_data/test_archive.npz")
    assert loader.is_npz
    assert "matrix_a" in loader.npz_keys
    assert "labels" in loader.npz_keys
    
    # Active array should be the first key ("labels" alphabetically)
    assert loader.current_key == "labels"
    meta_lbl = loader.get_metadata()
    assert meta_lbl["shape"] == (5,)
    assert any(x in meta_lbl["dtype"] for x in ['str', '<U', 'U'])
    
    # String stats check
    stats_lbl = loader.get_statistics()
    assert stats_lbl["min"] == "N/A"
    
    # Switch key to matrix_a
    loader.set_active_key("matrix_a")
    assert loader.current_key == "matrix_a"
    meta_a = loader.get_metadata()
    assert meta_a["shape"] == (50, 50)
    print("[OK] NPZ archive key switching and string types verified successfully.")
    
    loader.close()

def test_table_model():
    print("Testing NumpyTableModel...")
    loader = NumpyDataLoader()
    loader.load("test_data/test_2d_int.npy")
    
    slice_2d = loader.get_current_2d_slice()
    model = NumpyTableModel(slice_2d)
    
    assert model.rowCount() == 10
    assert model.columnCount() == 15
    
    # Check values
    # For (row 2, col 3) expected value = 2 * 3 = 6
    index = model.index(2, 3)
    assert model.data(index) == "6"
    print("[OK] NumpyTableModel virtual grid mapping verified successfully.")
    
    loader.close()

if __name__ == "__main__":
    try:
        test_data_loader()
        test_table_model()
        print("\nAll Core Engine Tests Passed Successfully!")
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)
