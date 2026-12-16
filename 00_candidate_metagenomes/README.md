
# 00 | Candidate Metagenomes

This directory contains scripts and files used to identify, retrieve, and prepare additional candidate 
metagenomes for expanding the existing dataset.

---

## Directory contents

| File | Description |
|:---|:---|
| [`SRA_metadata.txt`](SRA_metadata.txt) | Metadata and relevant information for each additional candidate metagenome. |
| [`SRA_to_download_NCBI.txt`](SRA_to_download_NCBI.txt) | List of NCBI Sequence Read Archive (SRA) accession numbers selected for download. |
| [`download_SRA.sh`](download_SRA.sh) | Bash script used to download FASTQ files, remove reverse reads (R2), and compress the remaining files using gzip. |

---
