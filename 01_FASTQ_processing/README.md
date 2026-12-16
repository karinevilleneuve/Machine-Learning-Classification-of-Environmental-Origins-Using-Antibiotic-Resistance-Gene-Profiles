# 01 | Preprocessing FASTQ

This directory contains scripts used to preprocess FASTQ sequencing files, 
including read trimming, quality-control summary generation, and read subsampling prior to downstream analysis.

---

## Directory contents

| File | Description |
|:---|:---|
| [`01_run_fastp.sh`](01_run_fastp.sh) | Bash script used to trim all sequencing reads to 100 bp using [fastp](https://github.com/opengene/fastp). |
| [`02_summarise_fastp_output.py`](02_summarise_fastp_output.py) | Python script used to aggregate individual fastp JSON reports into a single CSV file containing read statistics for each sample. |
| [`03_run_seqtk.sh`](03_run_seqtk.sh) | Bash script used to subsample each FASTQ file to 30 million reads and generate FASTA files required by DeepARG. |

---

## Workflow

The scripts in this directory are executed sequentially to prepare sequencing data for downstream analysis:

1. **Read trimming:** `01_run_fastp.sh` trims all reads to 100 bp using fastp.
2. **Quality-control summary:** `02_summarise_fastp_output.py` aggregates the fastp JSON reports into a single CSV file containing the following metrics:
   - Sample ID
   - Reads before trimming
   - Reads after trimming
   - Reads kept (%)
   - Reads lost
3. **Read subsampling and format conversion:** `03_run_seqtk.sh` subsamples each FASTQ file to 30 million reads and generates FASTA files for subsequent DeepARG analysis.


