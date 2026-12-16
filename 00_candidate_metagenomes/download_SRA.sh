#!/usr/bin/env bash

##################################################### 𐦍
set -euo pipefail
THREADS=8
##################################################### 𐦍

# 1. Download (--max-size raised because the default 20G silently skips big runs)
prefetch --option-file SRA_to_download_NCBI.txt --max-size 200G

# 2. Extract, drop R2, compress, one accession at a time
while read -r acc; do
    [[ -z "$acc" ]] && continue      
    compgen -G "${acc}*.fastq.gz" >/dev/null && { echo "$acc already done, skipping"; continue; }
    fasterq-dump "$acc" --threads "$THREADS"
    rm -f "${acc}_2.fastq"
    pigz -p "$THREADS" "${acc}"*.fastq
    rm -rf "$acc"
done < SRA_to_download_NCBI.txt