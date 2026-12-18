# 05 | Artificial datasets

Python script used to generate artificial (synthetic) datasets for evaluating 
source-tracking performance with FEAST. Each synthetic sink is built from known 
source samples mixed at known proportions, so FEAST's estimates can be compared to the ground truth.

## Inputs 

| File | Description |
|:---|:---|
| `arg_abundance.csv` | ARG abundance matrix. Rows are samples and columns are ARGs (set `TRANSPOSE = True` if your file is the other way round). The first column holds the sample IDs. |
| `metadata.csv` | Sample metadata, indexed by the same sample IDs. Must contain a `class` column (source category) and an `origin` column. |


## Methodology

1. **Select sources.** For each of the `N_GROUPS` groups, one sample is randomly 
selected from each source category (`class`), giving one set of sources per group.
 
2. **Add noise.** A noisy profile is generated for each selected sample by multiplying 
every abundance value by `exp(N(0, σ²))` (multiplicative log-normal noise, with `σ = NOISE`). 
Zeros stay zero, so noise does not create new ARGs.
 
3. **Normalize.** Each noisy profile is rescaled to sum to 1. All sources then have 
the same "size", so a mixing proportion of 0.1 means the source contributes 10% of the 
sink's ARG composition, which is the quantity FEAST estimates.
 
4. **Draw mixing proportions.** For every sink, proportions are drawn from a Dirichlet distribution 
(`alpha = 1` for each source, i.e. uniform over all possible mixtures). 
Each group is mixed `N_MIXES_PER_GROUP` times with different proportions, so the 
total number of sinks is `N_GROUPS × N_MIXES_PER_GROUP`.
 
5. **Build sinks.** Each sink is the weighted sum of its group's noisy, normalized 
source profiles, using the sink's mixing proportions.

## Outputs
 
| File | Description |
|:---|:---|
| `noisy_source_profiles.csv` | Noisy, normalized (sum to 1) source profiles. One row per selected source sample. The row index is the original sample ID, `iteration` is the group number, and `class` and `origin` are copied from the metadata. |
| `true_mixing_proportions.csv` | Ground truth: the mixing proportion of each source class in each sink (`sink_id` as index). The `group` column gives the source set the sink was built from. Drop it before comparing with FEAST's estimates. |
| `synthetic_sinks.csv` | Integer count matrix of the synthetic sinks, to be used as **sinks** in FEAST. Sinks are named `sink_{group}_{mix}`, for example `sink_3_0` to `sink_3_4` are the five mixes of group 3. |
 
## Notes for running FEAST
 
1. **Hold out the samples used by this script.** The original samples selected as sources are listed in the index of `noisy_source_profiles.csv`. Remove these IDs from the source pool you give FEAST. Otherwise FEAST sees the exact samples used to build the sinks, which makes the task easier than a real one and gives optimistic results.
2. **Run FEAST once per group.** The 5 sinks of a group share the same sources, so use the `iteration` column to match each group's sinks to its sources.
3. **Counts only.** `synthetic_sinks.csv` is already converted to integer counts. The original abundance data, if normalized (for example by 16S rRNA), is not a count table and should not be given to FEAST as is.
4. **Interpreting the truth table.** The proportions in `true_mixing_proportions.csv` are proportions of ARG composition, not of cells. They can be compared directly with FEAST's estimates.
