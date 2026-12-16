"""
SCRIPT 2: build and compare the three methods
============================================
Run after 01_split.py.
Script to evaluate methods for handling class imbalance :
  - SMOTE (oversampling by creating synthetic samples)
  - No SMOTE (no correction)
  - Class weights (counts small classes more)

For each method, random forest is used as classifier with 500 trees.
Each method is evaluated using 5-fold cross-validation.
Results are saved to model_comparison.csv. Use them to choose BEST_MODEL in script 3.
"""

import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import classification_report, f1_score
from sklearn.metrics import classification_report, f1_score

from arg_setup import load_data, load_split, make_models, safe_save, SEED


# ----------------------------------------------------------------------------
# 1. LOAD DATA AND THE SAVED SPLIT
# ----------------------------------------------------------------------------
df_all, meta = load_data()
X_train, y_train, X_test, y_test = load_split(df_all, meta)

models = make_models()                          # dictionary: name -> pipeline

# ----------------------------------------------------------------------------
# 2. CROSS-VALIDATION ON THE TRAINING SET
# Cuts the training data into 5 parts, trains on 4 and tests on 1, five times.
# The test set is NOT touched here. Macro-F1 = average F1 across classes.
# ----------------------------------------------------------------------------
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)


scoring = {"balanced_accuracy": "balanced_accuracy",
    "macro_f1": "f1_macro",
    "mcc": "matthews_corrcoef"}

cv_results = {}                                 # will hold (mean, sd) for each model
print("\n" + "=" * 60)
print("CROSS-VALIDATION (training set only)")
print("=" * 60)
for name, model in models.items():              # loop over the dictionary
    scores = cross_validate(model, X_train, y_train, cv=cv, scoring=scoring, return_train_score=False)
    cv_results[name] = {
        "balanced_accuracy_mean": scores["test_balanced_accuracy"].mean(),
        "balanced_accuracy_std": scores["test_balanced_accuracy"].std(),

        "macro_f1_mean": scores["test_macro_f1"].mean(),
        "macro_f1_std": scores["test_macro_f1"].std(),

        "mcc_mean": scores["test_mcc"].mean(),
        "mcc_std": scores["test_mcc"].std()
    }
#    print(f"{name:32s} mean = {scores.mean():.3f}  (+/- {scores.std():.3f})")

# ----------------------------------------------------------------------------
# 3. TEST SET RESULTS
# Test-set scoring is deliberately skipped here. The model is chosen from the
# cross-validation scores only, so that the test set stays untouched and is
# used once, for the chosen model, in 03_best_model.py.
# ----------------------------------------------------------------------------
# test_results = {}
# print("\n" + "=" * 60)
# print("TEST SET RESULTS")
# print("=" * 60)
# for name, model in models.items():
#     model.fit(X_train, y_train)
#     predictions = model.predict(X_test)
#     test_results[name] = f1_score(y_test, predictions, average="macro")
#     print(f"\n--- {name} ---   macro-F1 = {test_results[name]:.3f}")
#     print(classification_report(y_test, predictions, zero_division=0))

# ----------------------------------------------------------------------------
# 4. SUMMARY TABLE
# ----------------------------------------------------------------------------
summary = pd.DataFrame({
    "model": list(models.keys()),
    "cv_balanced_accuracy_mean": [cv_results[n]["balanced_accuracy_mean"] for n in models ],
    "cv_balanced_accuracy_sd": [cv_results[n]["balanced_accuracy_std"] for n in models ],
    "cv_macro_f1_mean": [cv_results[n]["macro_f1_mean"] for n in models],
    "cv_macro_f1_sd": [cv_results[n]["macro_f1_std"] for n in models],
    "cv_mcc_mean": [cv_results[n]["mcc_mean"] for n in models ],
    "cv_mcc_sd": [cv_results[n]["mcc_std"] for n in models ],
}).round(3)

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print(summary.to_string(index=False))
safe_save(summary, "model_comparison.csv", index=False)

print("Evaluate results in model_comparison.csv then set BEST_MODEL in 03_best_model.py.")

