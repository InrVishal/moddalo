import time
t0 = time.time()
print(f"{time.time()-t0:.2f}s: import numpy")
import numpy as np
print(f"{time.time()-t0:.2f}s: import pandas")
import pandas as pd
print(f"{time.time()-t0:.2f}s: import pickle")
import pickle
print(f"{time.time()-t0:.2f}s: import warnings")
import warnings
print(f"{time.time()-t0:.2f}s: import os")
import os
print(f"{time.time()-t0:.2f}s: From sklearn.model_selection import ...")
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
print(f"{time.time()-t0:.2f}s: From sklearn.ensemble import ...")
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, ExtraTreesClassifier
print(f"{time.time()-t0:.2f}s: From sklearn.linear_model import LogisticRegression")
from sklearn.linear_model import LogisticRegression
print(f"{time.time()-t0:.2f}s: From sklearn.preprocessing import StandardScaler, RobustScaler")
from sklearn.preprocessing import StandardScaler, RobustScaler
print(f"{time.time()-t0:.2f}s: From sklearn.calibration import CalibratedClassifierCV")
from sklearn.calibration import CalibratedClassifierCV
print(f"{time.time()-t0:.2f}s: Done sklearn imports!")
