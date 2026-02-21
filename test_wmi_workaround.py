import platform
# =========================================================================
# WMI DEADLOCK WORKAROUND
# The WMI service on this machine is unresponsive, causing any call to 
# platform.machine() or platform.win32_ver() to hang forever.
# This affects pandas, numpy, and other heavy ML libraries.
# We monkeypatch the platform functions here BEFORE importing anything else.
# =========================================================================
_orig_machine = platform.machine
def safe_machine():
    return "AMD64"  # Hardcoded for Windows 64-bit to prevent WMI hang

def safe_win32_ver(*args, **kwargs):
    return ('10', '10.0', '', 'Multiprocessor Free')

platform.machine = safe_machine
platform.win32_ver = safe_win32_ver
platform.system = lambda: "Windows"
platform.release = lambda: "10"
platform.version = lambda: "10.0"

print("WMI Workaround Applied. Testing pandas import...")
import pandas as pd
print("Pandas imported successfully!")
