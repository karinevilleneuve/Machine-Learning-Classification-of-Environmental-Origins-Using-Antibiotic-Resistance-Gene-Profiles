"""
which ARGs matter most?
=============================================
Run only when if we want the feature importances. It needs 01_split.py to have been
run (it reads train_test_split.csv), but NOT 02 or 03.

It re-trains the chosen model on the training set. Because the seed and settings are
the same as in 03_best_model.py, the forest is identical to the one used there.
Saves arg_importances.csv.
"""

import pandas as pd

from model_setup import load_data, load_split, make_models, safe_save

# ----------------------------------------------------------------------------
# SETTINGS FOR THIS SCRIPT
# ----------------------------------------------------------------------------
# Use the SAME model as BEST_MODEL in 03_best_model.py. Choose one of:
#   "SMOTE"   "No SMOTE"   "Class weights"
MODEL_TO_USE = "No SMOTE"

TOP_N = 20                          # how many top ARGs to print on screen
OUTPUT_FILE = "arg_importances.csv" # the file holds ALL kept ARGs, not only the top N

# ----------------------------------------------------------------------------
# 1. LOAD THE DATA, THE SPLIT AND THE CHOSEN MODEL
# ----------------------------------------------------------------------------
df_all, meta = load_data()                                   # abundance table + metadata
X_train, y_train, X_test, y_test = load_split(df_all, meta)  # the split saved by script 1

all_models = make_models()                                   # dictionary: name -> pipeline
if MODEL_TO_USE not in all_models:
    raise ValueError(f"MODEL_TO_USE must be one of: {list(all_models.keys())}")
model = all_models[MODEL_TO_USE]                             # pick one pipeline by its name
print(f"\nUsing model: {MODEL_TO_USE}")

# ----------------------------------------------------------------------------
# 2. TRAIN THE MODEL ON THE TRAINING SET (the test set is not used here)
# ----------------------------------------------------------------------------
model.fit(X_train, y_train)

# ----------------------------------------------------------------------------
# 3. (OPTIONAL) : ARGS KEPT AFTER PREVALENCE FILTERING
# ----------------------------------------------------------------------------
# keep_mask = model.named_steps["filter"].keep_    # True/False per ARG from the prevalence filter
# kept_args = X_train.columns[keep_mask]           # names of the ARGs that were kept
# print(f"\nARGs kept after prevalence filter: {len(kept_args)} of {X_train.shape[1]}")

# ----------------------------------------------------------------------------
# 3. WHICH FEATURES MATTER MOST?
# ----------------------------------------------------------------------------

importances = pd.Series(model.named_steps["clf"].feature_importances_, index=X_train.columns)
importances = importances.sort_values(ascending=False)
print(f"\nTop {TOP_N} most important ARGs:")
print(importances.head(TOP_N))
safe_save(importances.rename("importance"), OUTPUT_FILE)
