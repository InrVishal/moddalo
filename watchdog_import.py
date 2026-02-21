import time
import threading
import sys

def watchdog():
    start = time.time()
    while True:
        time.sleep(1)
        print(f"Still active... {time.time()-start:.1f}s")
        sys.stdout.flush()

t = threading.Thread(target=watchdog, daemon=True)
t.start()

print("Importing pandas now...")
sys.stdout.flush()
import pandas as pd
print("Pandas imported!")
sys.stdout.flush()

import sklearn
print("Sklearn imported!")
sys.stdout.flush()
