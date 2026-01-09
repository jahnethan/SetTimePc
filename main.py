import sys
import argparse
import ctypes
import os
from gui import App

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def main():
    if not is_admin():
        # Re-run the program with admin rights
        print("Requesting Administrator privileges...")
        try:

             if getattr(sys, 'frozen', False):
                 # Running as compiled exe
                 executable = sys.executable
                 # Arguments
                 params = " ".join([f'"{arg}"' for arg in sys.argv[1:]])
                 ctypes.windll.shell32.ShellExecuteW(None, "runas", executable, params, None, 1)
             else:
                 # Running as script
                 # Use pythonw.exe to avoid console window when elevating
                 python_exe = sys.executable.replace("python.exe", "pythonw.exe")
                 if not os.path.exists(python_exe):
                     python_exe = sys.executable

                 # Ensure absolute path for robustness
                 script = os.path.abspath(sys.argv[0])
                 
                 # Quote arguments
                 params = " ".join([f'"{arg}"' for arg in sys.argv[1:]])
                 cmd_params = f'"{script}" {params}'
                 
                 # SW_SHOWNORMAL (1) is fine because pythonw doesn't have a window
                 ctypes.windll.shell32.ShellExecuteW(None, "runas", python_exe, cmd_params, None, 1)
                 
             sys.exit() # Exit this non-admin instance
        except Exception as e:
            print(f"Failed to elevate: {e}")
            # Continue anyway, let the app fail gracefully or show error in GUI
    
    parser = argparse.ArgumentParser(description="SetTimePc - Auto Time Sync")
    parser.add_argument("--minimized", action="store_true", help="Start the application minimized to tray")
    args = parser.parse_args()

    app = App(minimize_on_start=args.minimized)
    app.mainloop()

if __name__ == "__main__":
    main()
