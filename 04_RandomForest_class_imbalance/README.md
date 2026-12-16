REQUIRE PACKAGES 

     `pip install pandas numpy scikit-learn imbalanced-learn`

REQUIRED FILES 

    (a) ABUNDANCE_FILE: one row per metagenome, one column per ARG subtype,
        first column = sample ID. If the other way round, set TRANSPOSE = True (setting in arg_common.py) 
    (b) METADATA_FILE: first column = sample ID (same IDs as above), plus two columns named "Class" and "Origin", e.g.
            sample_id,Class,Origin
            S001,Domestic,Cattle
            S002,Human,Human
            S003,WWTP,Sewage influent

METHOD FOR SPLITTING INTO TRAINING AND TEST SET 

The dataset is divided into training and held-out test sets using an 70:30 stratified split. 
The stratified split means that the ratio of 70/30 is kept inside EVERY origin. 

SCRIP DETAILS 

**arg_setup.py**

Only script that needs editing (SETTING SECTION): 
  - the SETTINGS (file names, split fraction, filter threshold, ...)

**01_split.py** 

Split dataset into into training and held-out test sets

**02_compare_models.py**

Script to evaluate methods for handling class imbalance :
  - SMOTE (oversampling by creating synthetic samples)
  - No SMOTE (no correction)
  - Class weights using `class_weight="balanced"` within RandomForestClassifier (counts small classes more)

For each method, random forest is used as classifier with 500 trees and each method is evaluated using 5-fold cross-validation.
Results are saved to model_comparison.csv. Use them to choose BEST_MODEL in script 3.

*Tip* If the models are within about one standard deviation of each other, it is recommanded to select the simplest one. 