import time
def test(name):
    t0 = time.time()
    print(f"Importing {name}...")
    exec(f"import {name}")
    print(f"DONE {name} in {time.time()-t0:.2f}s")

test("numpy")
test("pandas")
test("sklearn")
test("sklearn.ensemble")
test("recovery_companion_v4")
test("chatbot_engine")
