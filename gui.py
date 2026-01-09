import customtkinter as ctk
import threading
import pystray
from PIL import Image
import sys
import os
from datetime import datetime, timedelta
from time_manager import TimeManager
from startup_manager import StartupManager

class App(ctk.CTk):
    def __init__(self, minimize_on_start=False):
        super().__init__()

        self.title("SetTimePc")
        self.geometry("400x500")
        self.resizable(False, False)

        # Initialize Managers
        self.time_manager = TimeManager()
        self.startup_manager = StartupManager()
        
        # Assets
        self.icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.png")
        if os.path.exists(self.icon_path):
            self.iconbitmap(self.icon_path)
            self.app_icon_image = Image.open(self.icon_path)
        else:
            self.app_icon_image = Image.new('RGB', (64, 64), color = (73, 109, 137))


        # UI Layout
        self.create_widgets()
        
        # Initial State
        self.check_startup_status()
        
        # Minimize logic
        self.protocol("WM_DELETE_WINDOW", self.hide_window)
        self.tray_icon = None
        
        # Start Auto Sync Loop (1 hour = 3600000 ms)
        self.auto_sync_interval = 3600000
        # self.auto_sync_interval = 60000 # Testing: 1 min
        self.schedule_next_sync()

        if minimize_on_start:
            self.hide_window()
            # If starting minimized, maybe run a sync immediately?
            self.sync_time_thread()
        else:
             # Sync on open too
            self.sync_time_thread()
            
        # Start Heartbeat (Every minute)
        self.heartbeat_loop()

    def heartbeat_loop(self):
        self.time_manager.save_heartbeat()
        self.after(60000, self.heartbeat_loop)

    def schedule_next_sync(self):
        # Schedule next check
        self.after(self.auto_sync_interval, self.auto_sync_loop)
        
        # Update UI for next check time
        next_check = datetime.now() + timedelta(milliseconds=self.auto_sync_interval)
        self.label_next_check.configure(text=f"Next Check: {next_check.strftime('%H:%M:%S')}")

    def auto_sync_loop(self):
        self.sync_time_thread()
        self.schedule_next_sync()

    def create_widgets(self):
        # Title
        self.label_title = ctk.CTkLabel(self, text="Time Synchronization", font=ctk.CTkFont(size=20, weight="bold"))
        self.label_title.pack(pady=20)

        # Status Frame
        self.frame_status = ctk.CTkFrame(self)
        self.frame_status.pack(pady=10, padx=20, fill="x")

        self.label_time = ctk.CTkLabel(self.frame_status, text="Waiting for sync...", font=ctk.CTkFont(size=14))
        self.label_time.pack(pady=10)

        self.label_last_sync = ctk.CTkLabel(self.frame_status, text="Last Sync: Never", text_color="gray")
        self.label_last_sync.pack(pady=5)
        
        # Comparison Labels
        self.label_local = ctk.CTkLabel(self.frame_status, text="Local: --", font=ctk.CTkFont(size=12))
        self.label_local.pack(pady=2)
        
        self.label_internet = ctk.CTkLabel(self.frame_status, text="Internet: --", font=ctk.CTkFont(size=12))
        self.label_internet.pack(pady=2)
        
        self.label_next_check = ctk.CTkLabel(self.frame_status, text="Next Check: --", text_color="#1f6aa5")
        self.label_next_check.pack(pady=5)

        # Controls
        self.btn_sync = ctk.CTkButton(self, text="Sync Now", command=self.sync_time_thread)
        self.btn_sync.pack(pady=10)

        # Settings
        self.switch_startup = ctk.CTkSwitch(self, text="Run on Startup", command=self.toggle_startup)
        self.switch_startup.pack(pady=10)

        self.label_info = ctk.CTkLabel(self, text="Version 1.0", text_color="gray", font=ctk.CTkFont(size=10))
        self.label_info.pack(side="bottom", pady=10)

    def check_startup_status(self):
        if self.startup_manager.is_registered():
            self.switch_startup.select()
        else:
            self.switch_startup.deselect()

    def toggle_startup(self):
        if self.switch_startup.get() == 1:
            if self.startup_manager.register():
                print("Registered for startup")
            else:
                self.switch_startup.deselect() # Failed
                print("Failed to register")
        else:
            if self.startup_manager.unregister():
                print("Unregistered from startup")
            else:
                self.switch_startup.select() # Failed
                print("Failed to unregister")

    def sync_time_thread(self):
        # Run sync in thread to avoid freezing UI
        threading.Thread(target=self.sync_time, daemon=True).start()

    def sync_time(self):
        self.label_time.configure(text="Syncing...", text_color="orange")
        result = self.time_manager.sync_time()
        
        self.after(0, lambda: self.update_ui_after_sync(result))

    def update_ui_after_sync(self, result):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        success = result.get("success", False)
        local_t = result.get("local_time")
        internet_t = result.get("internet_time")
        error_msg = result.get("error")
        
        if success:
            self.label_time.configure(text=f"Time Synced: {now}", text_color="green")
        else:
            if error_msg == "Restored from Log":
                self.label_time.configure(text=f"Restored (Offline): {now}", text_color="orange")
            elif list(result.keys()) and internet_t is None: # Offline and no backup
                 self.label_time.configure(text=f"Offline: {now}", text_color="red")
            elif internet_t:
                 self.label_time.configure(text=f"Checked: {now} (Accurate)", text_color="#1f6aa5")
            else:
                 self.label_time.configure(text=f"Check Failed", text_color="red")

        self.label_last_sync.configure(text=f"Last Check: {now}")
        
        if local_t:
            self.label_local.configure(text=f"Local: {local_t.strftime('%H:%M:%S.%f')[:-3]}")
        if internet_t:
            self.label_internet.configure(text=f"Source: {internet_t.strftime('%H:%M:%S.%f')[:-3]}")
        else:
            self.label_internet.configure(text="Source: Unreachable")

    def update_time_display(self):
        # Optional: Update a clock on the UI? 
        # For now, just static status is fine as per requirements.
        pass

    # Tray Icon Logic
    def hide_window(self):
        self.withdraw()
        if not self.tray_icon:
            self.create_tray_icon()
        else:
            # Check if thread is alive, if not create new?
            # actually pystray run() is blocking, so we need to run it in a thread.
            pass

    def create_tray_icon(self):
        menu = (pystray.MenuItem('Show', self.show_window), pystray.MenuItem('Quit', self.quit_app))
        self.tray_icon = pystray.Icon("name", self.app_icon_image, "SetTimePc", menu)
        
        # Run tray icon in separate thread
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def show_window(self, icon, item):
        self.tray_icon.stop() # This stops the tray loop
        self.tray_icon = None # clear it so we recreate next time
        self.after(0, self.deiconify)

    def quit_app(self, icon, item):
        self.tray_icon.stop()
        self.after(0, self.quit)


if __name__ == "__main__":
    app = App()
    app.mainloop()
