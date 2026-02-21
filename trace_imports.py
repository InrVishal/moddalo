import time

print("Init trace module imports...")
t0 = time.time()
print(f"{time.time()-t0:.2f}s: Importing recovery_companion_v4")
import recovery_companion_v4
print(f"{time.time()-t0:.2f}s: Importing chatbot_engine")
import chatbot_engine
print(f"{time.time()-t0:.2f}s: Done!")
