import ntplib
import os
import sys
import ctypes
import json
from datetime import datetime
from time import ctime
import pytz

class TimeManager:
    def __init__(self, log_file="time_log.json"):
        self.log_file = log_file
        self.ntp_server = "pool.ntp.org"

    def fetch_internet_time(self):
        """Fetches the current time from an NTP server."""
        try:
            client = ntplib.NTPClient()
            response = client.request(self.ntp_server, version=3)
            return datetime.fromtimestamp(response.tx_time)
        except Exception as e:
            print(f"Error fetching time: {e}")
            return None

    def get_local_time(self):
        """Returns the current system local time."""
        return datetime.now()

    def log_result(self, internet_time, local_time_before, synced):
        """Logs the time check/sync result to a local JSON file."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "internet_time": internet_time.isoformat() if internet_time else None,
            "local_time_before": local_time_before.isoformat(),
            "synced": synced
        }
        
        logs = []
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, "r") as f:
                    logs = json.load(f)
            except:
                pass # corrupted or empty log file

        logs.append(log_entry)
        # Keep only last 100 logs
        if len(logs) > 100:
            logs = logs[-100:]

        with open(self.log_file, "w") as f:
            json.dump(logs, f, indent=4)

    def set_system_time(self, new_time):
        """Sets the system time. Requires Admin privileges."""
        if not new_time:
            return False
            
        print(f"Setting system time to: {new_time}")
        
        # Windows SYSTEMTIME structure
        class SYSTEMTIME(ctypes.Structure):
            _fields_ = [
                ("wYear", ctypes.c_ushort),
                ("wMonth", ctypes.c_ushort),
                ("wDayOfWeek", ctypes.c_ushort),
                ("wDay", ctypes.c_ushort),
                ("wHour", ctypes.c_ushort),
                ("wMinute", ctypes.c_ushort),
                ("wSecond", ctypes.c_ushort),
                ("wMilliseconds", ctypes.c_ushort),
            ]

        # Convert to UTC for SetSystemTime
        # SetTimePc assumes we are setting UTC time and Windows handles the timezone offset
        # OR we convert to local time and use SetLocalTime
        
        # Let's use SetLocalTime for simplicity if we trust the python object is local
        # BUT fetch_internet_time returns a timestamp which is local if using fromtimestamp?
        # Actually ntplib response.tx_time is a timestamp (UTC usually).
        # datetime.fromtimestamp(ts) returns local time unless tz is specified.
        
        # To be safe and handle timezones properly, let's use UTC.
        
        utc_time = new_time.astimezone(pytz.utc)
        
        st = SYSTEMTIME()
        st.wYear = utc_time.year
        st.wMonth = utc_time.month
        st.wDay = utc_time.day
        st.wHour = utc_time.hour
        st.wMinute = utc_time.minute
        st.wSecond = utc_time.second
        st.wMilliseconds = utc_time.microsecond // 1000

        # Call SetSystemTime (expects UTC)
        if not ctypes.windll.shell32.IsUserAnAdmin():
             print("CRITICAL: Cannot set time. Administrator privileges required.")
             return False

        ret = ctypes.windll.kernel32.SetSystemTime(ctypes.byref(st))
        
        if ret == 0:
            err = ctypes.get_last_error()
            print(f"SetSystemTime failed with validation error: {err}")
            return False
            
        return True


    def save_heartbeat(self):
        """Saves current local time to a heartbeat file."""
        now = datetime.now()
        # Only save if time seems reasonable (e.g. > 2024)
        if now.year > 2024:
            try:
                with open("last_known.json", "w") as f:
                    json.dump({"last_alive": now.isoformat()}, f)
            except Exception as e:
                print(f"Failed to save heartbeat: {e}")

    def get_last_known_time(self):
        """Retrieves the last valid internet time from logs or heartbeat."""
        # Check heartbeat first
        if os.path.exists("last_known.json"):
            try:
                with open("last_known.json", "r") as f:
                    data = json.load(f)
                    if data.get("last_alive"):
                        return datetime.fromisoformat(data["last_alive"])
            except Exception as e:
                print(f"Error reading heartbeat: {e}")

        if not os.path.exists(self.log_file):
            return None
        
        try:
            with open(self.log_file, "r") as f:
                logs = json.load(f)
                
            # Iterate backwards to find last internet_time
            for entry in reversed(logs):
                if entry.get("internet_time"):
                    # Parse ISO format
                    # "internet_time": "2026-01-09T08:50:00.123456"
                    # We need to be careful about timezone. stored as string.
                    # fromisoformat returns naive if string is naive.
                    return datetime.fromisoformat(entry["internet_time"])
        except Exception as e:
            print(f"Error reading log for rescue: {e}")
            return None
        return None

    def sync_time(self):
        """Orchestrates the time sync process."""
        local_time = self.get_local_time()
        internet_time = self.fetch_internet_time()
        
        if not internet_time:
            # Internet failed. Try offline rescue.
            last_known = self.get_last_known_time()
            restored = False
            msg = "Offline"
            
            if last_known:
                # Check if current time is suspiciously wrong (e.g. earlier than last known)
                # If local_time is BEFORE last_known, it means we definitely lost time (reset).
                # Or if local_time is WAY behind.
                if local_time < last_known:
                    print("Detected time revert. Restoring to last known good time.")
                    # We need to ensure last_known is treated correctly for set_system_time
                    # The log stores the time as it was. 
                    # set_system_time expects a datetime object.
                    
                    # Assume log stored naive local time (as returned by fetch_internet_time previously)
                    # OR we need to make sure what we stored.
                    # fetch_internet_time returned datetime.fromtimestamp(tx_time) -> local naive.
                    # So last_known is local naive.
                    
                    # set_system_time implementation:
                    # utc_time = new_time.astimezone(pytz.utc)
                    # Naive datetime.astimezone() assumes local system time. which is what we have.
                    
                    try:
                        restored = self.set_system_time(last_known)
                        if restored:
                            msg = "Restored from Log"
                    except Exception as e:
                        print(f"Rescue failed: {e}")
            
            self.log_result(None, local_time, False) # Log the failure
            return {
                "success": False,
                "local_time": local_time,
                "internet_time": last_known if last_known else None,
                "diff_seconds": 0,
                "error": msg
            }

        # Calculate difference
        diff_seconds = abs((internet_time - local_time).total_seconds())
        
        synced = False
        # Sync if difference is more than 2 seconds
        if diff_seconds > 2:
            try:
                client = ntplib.NTPClient()
                response = client.request(self.ntp_server, version=3)
                utc_internet_time = datetime.fromtimestamp(response.tx_time, pytz.utc)
                
                synced = self.set_system_time(utc_internet_time)
            except Exception as e:
                print(f"Failed to set time: {e}")
                synced = False
        
        self.log_result(internet_time, local_time, synced)
        return {
            "success": synced,
            "local_time": local_time,
            "internet_time": internet_time,
            "diff_seconds": diff_seconds,
            "error": None
        }

if __name__ == "__main__":
    tm = TimeManager()
    print("Syncing time...")
    if tm.sync_time():
        print("Time synced successfully.")
    else:
        print("Time sync failed or not needed.")
