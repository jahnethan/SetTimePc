import winreg
import sys
import os

class StartupManager:
    def __init__(self, app_name="SetTimePc"):
        self.app_name = app_name
        self.key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"

    def is_registered(self):
        """Checks if the app is currently set to run on startup."""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, self.key_path, 0, winreg.KEY_READ)
            winreg.QueryValueEx(key, self.app_name)
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            return False
        except Exception as e:
            print(f"Error checking startup status: {e}")
            return False

    def register(self):
        """Registers the app to run on startup."""
        # execution path should point to the executable or python script
        # If running as script: pythonw.exe "path\to\main.py" --minimized
        # If running as frozen exe: "path\to\exe" --minimized
        
        if getattr(sys, 'frozen', False):
            exe_path = sys.executable
            cmd = f'"{exe_path}" --minimized'
        else:
            # Assume python script
            # Use pythonw to avoid console window on startup
            python_exe = sys.executable.replace("python.exe", "pythonw.exe")
            script_path = os.path.abspath(sys.argv[0]) # main.py usually
            # We need to make sure we point to main.py regardless of where this is imported
            # But let's assume this is called from main handling context or we pass it
            # Re-evaluating: os.path.abspath(__file__) would give startup_manager.py
            # We want the entry point.
            # Best is to pass the path, or deduce it.
            # For now, let's assume we want to run the current process entry point.
            
            # If sys.argv[0] is not absolute, make it absolute
            if not os.path.isabs(sys.argv[0]):
                d = os.getcwd()
                script_path = os.path.join(d, sys.argv[0])
            else:
                script_path = sys.argv[0]
                
            cmd = f'"{python_exe}" "{script_path}" --minimized'

        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, self.key_path, 0, winreg.KEY_SET_VALUE)
            winreg.SetValueEx(key, self.app_name, 0, winreg.REG_SZ, cmd)
            winreg.CloseKey(key)
            return True
        except Exception as e:
            print(f"Error registering startup: {e}")
            return False

    def unregister(self):
        """Removes the app from startup."""
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, self.key_path, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, self.app_name)
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            return True # Already not there
        except Exception as e:
            print(f"Error unregistering startup: {e}")
            return False
