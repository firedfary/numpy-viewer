import os
import sys
import subprocess
import shutil

def main():
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"Starting build process in: {workspace_dir}")
    
    # 1. Clean previous build artifacts if they exist
    for folder in ["build", "dist"]:
        path = os.path.join(workspace_dir, folder)
        if os.path.exists(path):
            print(f"Cleaning existing '{folder}' directory...")
            shutil.rmtree(path)
            
    spec_file = os.path.join(workspace_dir, "numpy_viewer.spec")
    if os.path.exists(spec_file):
        os.remove(spec_file)

    # 2. Find pyinstaller in the conda environment
    pyinstaller_bin = os.path.join(sys.prefix, "Scripts", "pyinstaller.exe")
    if not os.path.exists(pyinstaller_bin):
        # Fallback to calling pyinstaller from PATH
        pyinstaller_bin = "pyinstaller"

    print(f"Using PyInstaller executable: {pyinstaller_bin}")

    # 3. Build the PyInstaller command
    # --onefile: Bundles everything into a single .exe
    # --noconsole: Prevents a black cmd prompt window from showing
    # --paths=src: Adds src folder to search path so local imports resolve
    cmd = [
        pyinstaller_bin,
        "--onefile",
        "--noconsole",
        "--name=numpy_viewer",
        "--paths=src",
        "src/main.py"
    ]
    
    print(f"Running command: {' '.join(cmd)}")
    
    # Run the build process
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("PyInstaller output:\n", result.stdout)
        print("\nBuild completed successfully!")
        
        exe_path = os.path.join(workspace_dir, "dist", "numpy_viewer.exe")
        if os.path.exists(exe_path):
            print(f"Standalone executable generated at: {exe_path}")
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)
            print(f"Executable Size: {size_mb:.2f} MB")
        else:
            print("Error: build complete but executable not found in 'dist'!")
            
    except subprocess.CalledProcessError as e:
        print("Error during build process:")
        print("STDOUT:\n", e.stdout)
        print("STDERR:\n", e.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
