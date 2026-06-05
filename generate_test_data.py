import os
import numpy as np

def generate_data():
    output_dir = "test_data"
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Generating test NumPy arrays inside: {os.path.abspath(output_dir)}")
    
    # 1. 1D Float array (Sine wave)
    x = np.linspace(0, 4 * np.pi, 100)
    y = np.sin(x)
    np.save(os.path.join(output_dir, "test_1d.npy"), y)
    print(" - Created test_1d.npy (1D float sine wave, shape: (100,))")
    
    # 2. 2D Integer array (Multiplication grid + pattern)
    r = np.arange(10).reshape(10, 1)
    c = np.arange(15).reshape(1, 15)
    grid = r * c
    np.save(os.path.join(output_dir, "test_2d_int.npy"), grid)
    print(" - Created test_2d_int.npy (2D integer multiplication grid, shape: (10, 15))")
    
    # 3. 3D Float array (A set of 5 image slices, shape: (5, 256, 256))
    slices = []
    for i in range(5):
        # Generate some circular pattern that expands with slice index
        y_coord, x_coord = np.ogrid[-128:128, -128:128]
        radius = 40 + i * 20
        mask = (x_coord**2 + y_coord**2 < radius**2).astype(float)
        # Add some noise
        noise = np.random.normal(0, 0.1, (256, 256))
        slices.append(mask + noise)
    vol = np.stack(slices, axis=0)
    np.save(os.path.join(output_dir, "test_3d.npy"), vol)
    print(" - Created test_3d.npy (3D float volume, shape: (5, 256, 256))")
    
    # 4. Large 2D Float array (Shape: (5000, 5000))
    print(" - Generating large array (5000 x 5000)... this may take a brief moment.")
    large_arr = np.random.rand(5000, 5000).astype(np.float32)
    np.save(os.path.join(output_dir, "test_large.npy"), large_arr)
    print(" - Created test_large.npy (5000 x 5000 float32, approx 95MB)")
    
    # 5. NPZ Archive (multiple arrays and a string array)
    np.savez(
        os.path.join(output_dir, "test_archive.npz"),
        matrix_a=np.eye(50) * 5.0,
        vector_b=np.linspace(-10, 10, 200),
        volume_c=np.random.normal(5.0, 2.0, (3, 100, 100)),
        labels=np.array(["apple", "banana", "cherry", "date", "elderberry"])
    )
    print(" - Created test_archive.npz (NPZ archive containing 4 items, including labels and a volume)")
    
    print("All test data generated successfully!")

if __name__ == "__main__":
    generate_data()
