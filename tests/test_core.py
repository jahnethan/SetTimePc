import unittest
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from time_manager import TimeManager
from startup_manager import StartupManager

class TestSetTimePc(unittest.TestCase):
    def test_internet_time_fetch(self):
        tm = TimeManager()
        time = tm.fetch_internet_time()
        print(f"Fetched time: {time}")
        self.assertIsNotNone(time)

    def test_startup_manager(self):
        sm = StartupManager(app_name="SetTimePcTest")
        # Ensure clean state
        sm.unregister()
        
        # Test Register
        res = sm.register()
        self.assertTrue(res)
        self.assertTrue(sm.is_registered())
        
        # Test Unregister
        res = sm.unregister()
        self.assertTrue(res)
        self.assertFalse(sm.is_registered())

    def test_offline_rescue(self):
        tm = TimeManager()
        # Create a dummy log file
        dummy_log = [
            {"timestamp": "2025-01-01T10:00:00", "internet_time": "2025-01-01T10:00:00", "local_time_before": "2025-01-01T10:00:00", "synced": True}
        ]
        import json
        with open(tm.log_file, "w") as f:
            json.dump(dummy_log, f)
            
        # Test retrieval
        last_known = tm.get_last_known_time()
        print(f"Last known time from log: {last_known}")
        self.assertIsNotNone(last_known)
        self.assertEqual(last_known.year, 2025)


if __name__ == "__main__":
    unittest.main()
