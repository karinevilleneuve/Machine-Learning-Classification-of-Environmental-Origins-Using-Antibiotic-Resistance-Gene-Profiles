"""
=============================================================
Holds everything the three scripts have in common, so you only edit it once:
  - the SETTINGS (file names, split fraction, filter threshold, ...)
  - a function that loads your data
  - the custom pipeline steps (prevalence filter, log transform)
  - the three models that get compared
"""

import time                              # to build a unique file name if a file is locked

import numpy as np                       # maths on grids of numbers
import pandas as pd                      # data frames (tables)

from sklearn.base import BaseEstimator, TransformerMixin   # templates for custom pipeline steps
from sklearn.ensemble import RandomForestClassifier
from imblearn.pipeline import Pipeline   # chains steps; understands SMOTE
from imblearn.over_sampling import SMOTE


# ----------------------------------------------------------------------------
# SETTINGS
# ----------------------------------------------------------------------------
ABUNDANCE_FILE = "arg_abundance.csv"     # DeepARG 16S-normalized table
METADATA_FILE = "metadata.csv"           # Metadata (needs columns "class" and "origin")
SPLIT_FILE = "train_test_split.csv"      # Output of script 1, input of for scripts 2 and 3
TRANSPOSE = False                        # True if ARGs are rows and samples are columns

TRAIN_FRACTION = 0.70                    # 70% training, 30% test
SPLIT_METHOD = "stratified"              # "stratified" keeps 70/30 inside EVERY origin
#MIN_PREVALENCE = 0.10                   # Uncomment this only if user wants to keep ARGs found in >= 10% of training samples
SMOTE_NEIGHBORS = 5                      # SMOTE's k; must be smaller than smallest class
SEED = 12                                # makes random steps repeatable

# ----------------------------------------------------------------------------
# ----------------------------------------------------------------------------
# SAVING FILES SAFELY
# ----------------------------------------------------------------------------
def safe_save(table, filename, index=True):
    """Save a table to CSV. If the file is locked (e.g. open in Excel),
    save under a new name with a timestamp instead of crashing."""
    try:
        table.to_csv(filename, index=index)
        print(f"Saved {filename}")
    except PermissionError:
        new_name = filename.replace(".csv", f"_{int(time.time())}.csv")
        table.to_csv(new_name, index=index)
        print(f"{filename} is locked (open in Excel?). Saved as {new_name} instead.")


# ----------------------------------------------------------------------------
# LOADING THE DATA
# ----------------------------------------------------------------------------
def load_data():
    """Read the abundance table and the metadata, and keep only samples in both."""
    df_all = pd.read_csv(ABUNDANCE_FILE, index_col=0)   # first column = row names
    meta = pd.read_csv(METADATA_FILE, index_col=0)

    if TRANSPOSE:
        df_all = df_all.T                                # swap rows and columns

    # Tidy up: IDs as text without stray spaces; column names lowercase
    # (so "Origin" and "origin" both work).
    df_all.index = df_all.index.astype(str).str.strip()
    meta.index = meta.index.astype(str).str.strip()
    meta.columns = meta.columns.str.strip().str.lower()

    common_ids = df_all.index.intersection(meta.index)  # IDs present in both tables
    print(f"Samples in abundance table: {len(df_all)}")
    print(f"Samples in metadata:        {len(meta)}")
    print(f"Samples in both (used):     {len(common_ids)}")
    if len(common_ids) == 0:
        raise ValueError("No sample IDs match between the two files. "
                         "Check TRANSPOSE and the ID columns.")

    return df_all.loc[common_ids], meta.loc[common_ids]


def load_split(df_all, meta):
    """Read the split saved by script 1 and return the train and test tables."""
    split = pd.read_csv(SPLIT_FILE, index_col=0)
    split.index = split.index.astype(str).str.strip()

    train_ids = list(split.index[split["set"] == "train"])
    test_ids = list(split.index[split["set"] == "test"])

    X_train, y_train = df_all.loc[train_ids], meta.loc[train_ids, "class"]
    X_test, y_test = df_all.loc[test_ids], meta.loc[test_ids, "class"]
    print(f"Training samples: {len(train_ids)} | Test samples: {len(test_ids)}")
    return X_train, y_train, X_test, y_test


# ----------------------------------------------------------------------------
# CUSTOM PIPELINE STEPS
# Each step has .fit() (learn from TRAINING data) and .transform() (apply it).
# ----------------------------------------------------------------------------
class PrevalenceFilter(BaseEstimator, TransformerMixin):
    """Drop ARGs that are detected in too few training samples."""

    def __init__(self, min_prev=0.10):
        self.min_prev = min_prev

    def fit(self, X, y=None):
        X = np.asarray(X)
        detected = (X > 0).mean(axis=0)        # fraction of samples where each ARG is > 0
        self.keep_ = detected >= self.min_prev # True/False for each ARG
        return self

    def transform(self, X):
        return np.asarray(X)[:, self.keep_]    # keep only the True columns


class Log10Transform(BaseEstimator, TransformerMixin):
    """log10(x + pseudocount)
        pseudocount = 1/10 of the smallest non-zero training value."""

    def fit(self, X, y=None):
        X = np.asarray(X, dtype=float)
        self.pseudocount_ = X[X > 0].min() / 10
        return self

    def transform(self, X):
        return np.log10(np.asarray(X, dtype=float) + self.pseudocount_)


# ----------------------------------------------------------------------------
# THE THREE METHODS
# ----------------------------------------------------------------------------
def make_forest(**kwargs):
    """A random forest with 500 trees. Extra settings are passed straight through."""
    return RandomForestClassifier(n_estimators=500, random_state=SEED, n_jobs=-1, **kwargs)


def make_models():
    """Return a dictionary: model name -> pipeline (fresh and untrained each call)."""
    return {
        "SMOTE": Pipeline([
#            ("filter", PrevalenceFilter(min_prev=MIN_PREVALENCE)),
            ("log", Log10Transform()),
            ("smote", SMOTE(k_neighbors=SMOTE_NEIGHBORS, random_state=SEED)),
            ("clf", make_forest()),
        ]),
        "No SMOTE": Pipeline([
#            ("filter", PrevalenceFilter(min_prev=MIN_PREVALENCE)),
            ("log", Log10Transform()),
            ("clf", make_forest()),
        ]),
        "Class weights": Pipeline([
#            ("filter", PrevalenceFilter(min_prev=MIN_PREVALENCE)),
            ("log", Log10Transform()),
            ("clf", make_forest(class_weight="balanced")),
        ]),
    }
