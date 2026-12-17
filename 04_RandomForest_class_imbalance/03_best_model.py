"""
SCRIPT 3: run only the best model
=================================
Run after 02_compare_models.py. Trains the model you choose in BEST_MODEL, then:
  - evaluates it on the test set (and saves the predictions)
  - (optional) saves the SMOTE-balanced training table
  - (optional) runs validation checks: duplicates, leave-one-origin-out, shuffled labels
"""

import pandas as pd
from sklearn.base import clone
from sklearn.metrics import classification_report, f1_score,  ConfusionMatrixDisplay, confusion_matrix
from sklearn.model_selection import StratifiedKFold, permutation_test_score
import matplotlib.pyplot as plt

from model_setup import load_data, load_split, make_models, safe_save, SEED


# ----------------------------------------------------------------------------
# SETTINGS FOR THIS SCRIPT
# ----------------------------------------------------------------------------
# Choose one of:  "SMOTE"
#                 "No SMOTE"
#                 "Class weights"
BEST_MODEL = "SMOTE"

SAVE_BALANCED = False          # True = save the SMOTE-balanced training table
                               # (only works if BEST_MODEL is the SMOTE model)
RUN_VALIDATION_CHECKS = True   # False = skip the (slower) checks at the end


# ----------------------------------------------------------------------------
# 1. LOAD FOLLOWING : DATA, SPLIT SETS AND THE CHOSEN MODEL
# ----------------------------------------------------------------------------
df_all, meta = load_data()
X_train, y_train, X_test, y_test = load_split(df_all, meta)

all_models = make_models()
if BEST_MODEL not in all_models:
    raise ValueError(f"BEST_MODEL must be one of: {list(all_models.keys())}")
model = all_models[BEST_MODEL]                   # pick one pipeline by its name
print(f"\nUsing model: {BEST_MODEL}")


# ----------------------------------------------------------------------------
# 2. TRAIN AND EVALUATE ON THE TEST SET
# ----------------------------------------------------------------------------
model.fit(X_train, y_train)
predictions = model.predict(X_test)

print(f"\nTest macro-F1 = {f1_score(y_test, predictions, average='macro'):.3f}")
print(classification_report(y_test, predictions, zero_division=0))

# Save each test sample with its true and predicted class.
pred_table = pd.DataFrame({"true_class": y_test, "predicted_class": predictions},
                          index=X_test.index)
pred_table["correct"] = pred_table["true_class"] == pred_table["predicted_class"]
safe_save(pred_table, "test_predictions.csv")

# Confusion matrix: rows = true class, columns = predicted class.
print("\nConfusion matrix (rows = true, columns = predicted):")
print(pd.crosstab(pred_table["true_class"], pred_table["predicted_class"]))
# Save confusion matrix
cm = pd.crosstab(pred_table["true_class"], pred_table["predicted_class"])
safe_save(cm,f"confusion_matrix_test_{BEST_MODEL}.csv" )

disp = ConfusionMatrixDisplay.from_predictions(pred_table["true_class"], pred_table["predicted_class"])
disp.plot(cmap="Blues")
#plt.show()

# ----------------------------------------------------------------------------
# 3. (OPTIONAL) : ARGS KEPT AFTER PREVALENCE FILTERING
# ----------------------------------------------------------------------------
# keep_mask = model.named_steps["filter"].keep_    # True/False per ARG from the prevalence filter
# kept_args = X_train.columns[keep_mask]           # names of the ARGs that were kept
# print(f"\nARGs kept after prevalence filter: {len(kept_args)} of {X_train.shape[1]}")

# ----------------------------------------------------------------------------
# 4. OPTIONAL: SAVE THE SMOTE-BALANCED TRAINING DATA
# ----------------------------------------------------------------------------
if SAVE_BALANCED:
    if "smote" not in model.named_steps:
        print("\nSAVE_BALANCED skipped: the chosen model does not use SMOTE.")
    else:
        # Apply filter + log by hand, then let SMOTE create the synthetic samples.
        X_prepared = model.named_steps["log"].transform(
            model.named_steps["filter"].transform(X_train))
        X_bal, y_bal = model.named_steps["smote"].fit_resample(X_prepared, y_train)

        n_real = len(X_train)
        row_names = list(X_train.index) + [f"synthetic_{i}" for i in range(len(X_bal) - n_real)]
        balanced = pd.DataFrame(X_bal, index=row_names, columns=kept_args)
        balanced.insert(0, "class", y_bal.values)
        safe_save(balanced, "train_balanced_smote.csv")
        print("\nBalanced class counts:")
        print(pd.Series(y_bal).value_counts())


# ----------------------------------------------------------------------------
# 5. OPTIONAL: VALIDATION CHECKS
# These test whether the high score is real or an artifact.
# ----------------------------------------------------------------------------
if RUN_VALIDATION_CHECKS:
    print("\n" + "=" * 60)
    print("VALIDATION CHECKS")
    print("=" * 60)

    # Check 1: duplicated samples (should be 0 or close).
    print(f"\nDuplicate ARG profiles: {df_all.duplicated().sum()}")

    # Check 2: leave-one-origin-out. Hold out one whole origin, train on the rest,
    # and see whether the model still gives it the right class.
    # Only possible for classes that contain more than one origin.
    origins_per_class = meta.groupby("class")["origin"].nunique()
    multi_origin_classes = origins_per_class[origins_per_class > 1].index

    print("\nLeave-one-origin-out: fraction of held-out samples correctly classified")
    loo_results = []
    for origin in meta["origin"].unique():
        cls = meta.loc[meta["origin"] == origin, "class"].iloc[0]
        if cls not in multi_origin_classes:
            continue                                     # the only origin of its class: skip
        held_out = meta.index[meta["origin"] == origin]
        rest = meta.index.difference(held_out)
        fresh_model = clone(all_models[BEST_MODEL])      # a fresh, untrained copy
        fresh_model.fit(df_all.loc[rest], meta.loc[rest, "class"])
        pred = fresh_model.predict(df_all.loc[held_out])
        correct = (pred == cls).mean()
        predictions = pd.Series(pred).value_counts().to_dict()
        print(f"{origin:18s} ({cls:10s}) n={len(held_out):3d}  "
              f"correct = {(pred == cls).mean():.2f}")
        print("   predicted as:", pd.Series(pred).value_counts().to_dict())
        loo_results.append({
            "origin": origin,
            "class": cls,
            "n_samples": len(held_out),
            "correct": correct,
            "predicted_as": str(predictions)
    })
safe_save(pd.DataFrame(loo_results).fillna(0),f"leave_one_origin_out{BEST_MODEL}.csv", index=False)