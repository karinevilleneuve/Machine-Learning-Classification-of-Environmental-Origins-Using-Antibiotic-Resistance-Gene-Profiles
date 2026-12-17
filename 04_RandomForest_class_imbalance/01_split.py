"""
SCRIPT 1: split the samples into a training set and a test set (70/30)
==============================================================
Run first and only once (re-running with the same SEED gives the same split).
Writes train_test_split.csv, which scripts 2 and 3 read.
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

# Load setup parameters set by script (setup.py)
from model_setup import (load_data, safe_save,
                        TRAIN_FRACTION, SPLIT_METHOD, SPLIT_FILE, SEED)

# ----------------------------------------------------------------------------
# 1. LOAD THE DATA (function defined in arg_setup.py)
# ----------------------------------------------------------------------------
df_all, meta = load_data()

print("\nSamples per class:")
print(meta["class"].value_counts())
print("\nSamples per origin:")
print(meta["origin"].value_counts())
print(f"\nNumber of ARG subtypes (features): {df_all.shape[1]}")

# ----------------------------------------------------------------------------
# 2. STRATIFIED SPLIT
# ----------------------------------------------------------------------------
def stratified_split(meta, train_fraction, seed):
    """Split 70/30 within every origin, so each origin is in both sets."""
    train_ids, test_ids = train_test_split(
        meta.index,
        train_size=train_fraction,
        stratify=meta["origin"],
        random_state=seed,
        shuffle=True,  # shuffle before splitting (good practice)
    )
    return list(train_ids), list(test_ids)

# Generate list of sampleID for the training and testing set
train_ids, test_ids = stratified_split(meta, TRAIN_FRACTION, SEED)

# ----------------------------------------------------------------------------
# 3. CHECK THE RESULT
# ----------------------------------------------------------------------------
origin_check = pd.DataFrame({
    "train": meta.loc[train_ids, "origin"].value_counts(),
    "test": meta.loc[test_ids, "origin"].value_counts(),
}).fillna(0).astype(int)                       # origin absent from a set -> 0
print("\nOrigins in train vs test (look for origins with 0 in the test column):")
print(origin_check)

print("\nClasses in training set:")
print(meta.loc[train_ids, "class"].value_counts())
print("\nClasses in test set:")
print(meta.loc[test_ids, "class"].value_counts())

# ----------------------------------------------------------------------------
# 4. EXPORT SPLIT TABLE
# One row per sample, with a column "set" containing "train" or "test".
# ----------------------------------------------------------------------------
split_table = pd.concat([pd.Series("train", index=train_ids),
                         pd.Series("test", index=test_ids)])
split_table.name = "set"
safe_save(split_table, SPLIT_FILE)
print("\nSplitting completed")
print("\nNext, run 02_compare_models.py to evaluate best method to correct for class imbalance")
