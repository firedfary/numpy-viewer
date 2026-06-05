import os
import sys
import winreg
import ctypes

def is_admin():
    # We do not need admin since we are writing to HKEY_CURRENT_USER (HKCU)
    return True

def refresh_windows_shell():
    """Notifies Windows Explorer that file associations have changed to refresh icons."""
    print("Refreshing Windows Shell to apply associations...")
    try:
        # SHCNE_ASSOCCHANGED = 0x08000000, SHCNF_IDLIST = 0
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
        print("Shell refreshed successfully!")
    except Exception as e:
        print(f"Warning: Could not refresh Explorer shell: {e}")

def register_association(ext, prog_id, description, command_str):
    """Registers an extension and its opening command in HKCU classes."""
    try:
        # 1. Register extension pointing to ProgID
        # HKCU\Software\Classes\.ext -> prog_id
        ext_key_path = f"Software\\Classes\\{ext}"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, ext_key_path) as key:
            winreg.SetValue(key, "", winreg.REG_SZ, prog_id)
            
        # 2. Register ProgID and open command
        # HKCU\Software\Classes\prog_id -> description
        # HKCU\Software\Classes\prog_id\shell\open\command -> command_str
        prog_key_path = f"Software\\Classes\\{prog_id}"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, prog_key_path) as key:
            winreg.SetValue(key, "", winreg.REG_SZ, description)
            
        cmd_key_path = f"{prog_key_path}\\shell\\open\\command"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, cmd_key_path) as key:
            winreg.SetValue(key, "", winreg.REG_SZ, command_str)
            
        print(f"Successfully registered {ext} to: {command_str}")
    except Exception as e:
        print(f"Error registering {ext}: {e}")

def main():
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Path candidates
    dist_exe_path = os.path.join(workspace_dir, "dist", "numpy_viewer.exe")
    dist_dir_exe_path = os.path.join(workspace_dir, "dist", "numpy_viewer", "numpy_viewer.exe")
    
    executable_path = None
    if os.path.exists(dist_exe_path):
        executable_path = dist_exe_path
    elif os.path.exists(dist_dir_exe_path):
        executable_path = dist_dir_exe_path
        
    if executable_path:
        print(f"Found compiled executable at: {executable_path}")
        # Command template for compiled exe: "path" "%1"
        command = f'"{executable_path}" "%1"'
        mode_str = "Compiled Executable"
    else:
        # Fallback to source mode using current pythonw.exe in environment
        pythonw_exe = os.path.join(sys.prefix, "pythonw.exe")
        if not os.path.exists(pythonw_exe):
            # Fallback to normal python if pythonw is missing
            pythonw_exe = sys.executable
            
        main_script = os.path.join(workspace_dir, "src", "main.py")
        print("Compiled executable not found. Registering in Source Python Mode...")
        print(f" Python Interpreter: {pythonw_exe}")
        print(f" Main Script: {main_script}")
        
        # Command template: "pythonw.exe" "main.py" "%1"
        command = f'"{pythonw_exe}" "{main_script}" "%1"'
        mode_str = "Python Source Code"

    # Register for both .npy and .npz
    register_association(
        ext=".npy",
        prog_id="NumPyViewer.NpyFile",
        description="NumPy Binary Data File",
        command_str=command
    )
    
    register_association(
        ext=".npz",
        prog_id="NumPyViewer.NpzFile",
        description="NumPy Compressed Archive",
        command_str=command
    )
    
    refresh_windows_shell()
    print(f"\nFile associations registered under HKEY_CURRENT_USER in {mode_str} mode.")
    print("You can now double-click .npy and .npz files to view them!")

if __name__ == "__main__":
    main()
