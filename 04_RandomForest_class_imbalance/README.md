# 04 | ARG Classification

This directory contains scripts for training and evaluating machine-learning models to classify the environmental origins of
metagenomes based on antibiotic resistance gene (ARG) subtype abundance profiles.

---

## Requirements

### Python dependencies

Install the required Python packages using pip:

```bash
pip install pandas numpy scikit-learn imbalanced-learn
```

### Input files

Two input files are required:

| File | Requirements |
|:---|:---|
| **ARG abundance matrix** (`ABUNDANCE_FILE`) | One row per metagenome and one column per ARG subtype. The first column must contain sample IDs. If the matrix is transposed, set `TRANSPOSE = True` in `arg_common.py`. |
| **Metadata file** (`METADATA_FILE`) | First column must contain sample IDs matching those in the abundance matrix. Must include two additional columns named `Class` and `Origin`. |

**Metadata format example:**

```csv
sample_id,Class,Origin
S001,Domestic,Cattle
S002,Human,Human
S003,WWTP,Sewage influent
```

---

## Methodology

### Training and test set split

The dataset is divided into training (70%) and held-out test (30%) sets using a stratified split based on `Origin`.

Stratification ensures that the relative representation of each origin is maintained across the training and test sets, preserving the original class distribution as closely as possible.

### Model evaluation and class imbalance

Three approaches are compared to assess how best to handle class imbalance:

| Method | Description |
|:---|:---|
| **SMOTE** | Oversampling through the generation of synthetic samples for underrepresented classes. |
| **No SMOTE** | No class imbalance correction is applied. |
| **Class weights** | Uses `class_weight="balanced"` in `RandomForestClassifier` to account for differences in class frequencies. |

For each approach, a Random Forest classifier with 500 trees is evaluated using 5-fold cross-validation.

Results are saved to `model_comparison.csv` and used to select the best-performing approach by setting `BEST_MODEL` in the model-training script.

> **Model selection tip:** If the evaluated approaches perform within approximately one standard deviation of each other, consider selecting the simplest approach.

---

## Scripts

| Script | Description |
|:---|:---|
| **`model_setup.py`** | Configuration file. The `SETTINGS` section is the only section that needs to be edited to specify input file names, train/test split fraction, filtering thresholds, and other analysis parameters. |
| **`01_split.py`** | Splits the dataset into stratified training and held-out test sets. |
| **`02_compare_models.py`** | Compares the three approaches for handling class imbalance using Random Forest classifiers and 5-fold cross-validation. Saves performance metrics to `model_comparison.csv`. |
| **`03_best_models.py`** | Runs model selected based on results from `02_compare_models.py` on the held-out test set. 
| **`04_important_features.py`** | Identifies which features are the most important for predicting the class. 
