"""
=============================================================
Main steps :

1. Randomly select individual samples from different source categories
2. Generate noisy abundance profile for each selected sample using multiplicative log-normal
3. Randomly generate mixing proportions using a Dirichlet distribution
4. Generate artificial samples by combining the noisy source profiles
   according to the predefined mixing proportions

=============================================================
"""
import time
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------
# SETTINGS
# ----------------------------------------------------------------------------

ABUNDANCE_FILE = "arg_abundance.csv"
METADATA_FILE = "metadata.csv"
TRANSPOSE = False

"""
Options for NOISE (sigma
0.05 = low noise
0.30 = strong noise
"""
NOISE = 0.20

SEED = 12
N_GROUPS = 20           # number of source sets (one sample per class in each groups)
N_MIXES_PER_GROUP = 5   # number of different mixing proportions per source set
# Total synthetic sinks = N_GROUPS * N_MIXES_PER_GROUP
rng = np.random.default_rng(SEED)

# ----------------------------------------------------------------------------
# FUNCTION TO SAVE FILES SAFELY
# ----------------------------------------------------------------------------
"""Save a CSV, using a timestamp if the file is locked."""
def safe_save(table, filename, index=True):
    try:
        table.to_csv(filename, index=index)
        print(f"Saved {filename}")

    except PermissionError:
        new_name = filename.replace(".csv", f"_{int(time.time())}.csv")
        table.to_csv(new_name, index=index)
        print(f"{filename} is locked. Saved as {new_name} instead.")

# ----------------------------------------------------------------------------
# FUNCTION FOR LOADING DATA
# ----------------------------------------------------------------------------
"""
Loads data and also sanity check that samples match 
between metadata and abundance matrix
"""
def load_data():

    df_all = pd.read_csv(ABUNDANCE_FILE, index_col=0)
    meta = pd.read_csv(METADATA_FILE, index_col=0)

    if TRANSPOSE:
        df_all = df_all.T

    df_all.index = df_all.index.astype(str).str.strip()
    meta.index = meta.index.astype(str).str.strip()
    meta.columns = meta.columns.str.strip().str.lower()

    common_ids = df_all.index.intersection(meta.index)

    print(f"Samples in abundance table: {len(df_all)}")
    print(f"Samples in metadata:        {len(meta)}")
    print(f"Samples in both (used):     {len(common_ids)}")

    if len(common_ids) == 0:
        raise ValueError("No sample IDs match between the two files.")

    return df_all.loc[common_ids], meta.loc[common_ids]

# ----------------------------------------------------------------------------
# FUNCTION TO GENERATE NOISE AND NORMALIZE
# ----------------------------------------------------------------------------
def generate_noisy_profile(profile, sigma=NOISE):
    noise = rng.normal(
        loc=0,
        scale=sigma,
        size=profile.shape )
    return profile * np.exp(noise)
"""
Normalises rescales each row (sample profile) so that it sums to 1.
This is required because if mixing the values directly, 
a source with a high total ARG load dominates the sink even at a small weight.
"""
def normalize_rows(table):
    return table.div(table.sum(axis=1), axis=0)

# ----------------------------------------------------------------------------
# 1. RANDOM SELECTION AND NOISE
# ----------------------------------------------------------------------------

df_all, meta = load_data()

N_SOURCES = meta["class"].nunique()
CLASSES = sorted(meta["class"].dropna().unique())

results = []

for i in range(N_SYNTH_SAMPLES):

    # 1. Randomly select one sample per class
    selected = (
        meta.groupby("class")
        .sample(n=1, replace=True, random_state=SEED + i)
        .reindex(columns=meta.columns)    )

    # Ensure source order is consistent
    selected = selected.sort_values("class")

    # 2. Extract corresponding abundance profiles
    profiles = df_all.loc[selected.index].copy()

    # 3. Generate noisy abundance profiles
    noisy_profiles = generate_noisy_profile(profiles)

    # 4. Normalize each noisy profile to sum to 1, so that every source has
    #    the same "size" and mixing proportions are the true contributions
    noisy_profiles = normalize_rows(noisy_profiles)

    # Add metadata columns together
    metadata_columns = pd.DataFrame(
        {
            "iteration": i,
            "class": selected["class"].values,
            "origin": selected["origin"].values
        }, index=noisy_profiles.index    )

    noisy_profiles = pd.concat(
        [noisy_profiles, metadata_columns],
        axis=1 )

    results.append(noisy_profiles)

df_noisy = pd.concat(results)


# ----------------------------------------------------------------------------
# 2. GENERATE MIXING PROPORTIONS
# ----------------------------------------------------------------------------

N_TOTAL_SINKS = N_GROUPS * N_MIXES_PER_GROUP

# One different Dirichlet draw for every sink
mixing_proportions = rng.dirichlet(
    alpha=np.ones(N_SOURCES),
    size=N_TOTAL_SINKS)

sink_ids = [f"sink_{g}_{m}"
    for g in range(N_GROUPS)
    for m in range(N_MIXES_PER_GROUP)]

mixing_df = pd.DataFrame(
    mixing_proportions,
    columns=CLASSES,
    index=sink_ids)

# Which source set (group) each sink was built from
mixing_df.insert(0, "group", np.repeat(np.arange(N_GROUPS), N_MIXES_PER_GROUP))
mixing_df.index.name = "sink_id"
# ----------------------------------------------------------------------------
# 3. GENERATE SYNTHETIC SINK SAMPLES
# ----------------------------------------------------------------------------

sink_samples = []

for g in range(N_GROUPS):

    # Using noisy source profiles of this group
    sources = df_noisy[df_noisy["iteration"] == g]

    # Ensure profiles follow the same class order as mixing proportions
    sources = sources.set_index("class").loc[CLASSES]

    # Extract ARG abundance matrix
    abundance = sources.drop(
        columns=["iteration", "origin"]
    )

    # Mix the same source set with several different proportions
    for m in range(N_MIXES_PER_GROUP):

        sink_id = f"sink_{g}_{m}"
        proportions = mixing_df.loc[sink_id, CLASSES].values.astype(float)

        # Generate synthetic sink (relative abundances, sums to 1)
        sink = (abundance.T @ proportions).to_frame().T
        sink.index = [sink_id]
        sink_samples.append(sink)

df_sinks = pd.concat(sink_samples)

# ----------------------------------------------------------------------------
# 4. SAVE RESULTS
# ----------------------------------------------------------------------------

safe_save(df_noisy, "noisy_source_profiles.csv")
safe_save(mixing_df, "true_mixing_proportions.csv")
safe_save(df_sinks, "synthetic_sinks.csv")

print("For FEAST hold out the samples used by this script.")