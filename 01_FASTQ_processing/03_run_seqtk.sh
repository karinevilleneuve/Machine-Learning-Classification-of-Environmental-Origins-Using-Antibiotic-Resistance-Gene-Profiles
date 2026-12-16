#!/bin/bash
#SBATCH --job-name=subsample
#SBATCH --time=12:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G

##################################################### 𐦍
set -euo pipefail    # stop on errors, unset variables, and failures inside pipes
INPUT_DIR=~/scratch/FASTQ_trimmed
OUTPUT_DIR=~/scratch/FASTQ_subsampled
OUTPUT_DIF_FASTA=~/scratch/FASTA
TARGET_DEPTH=30000000
##################################################### 𐦍

mkdir -p "$OUTPUT_DIR"
mkdir -p "$OUTPUT_DIF_FASTA"
module load seqtk

for FASTQ in "$INPUT_DIR"/*_trimmed.fastq.gz; do
    SAMPLE=$(basename "$FASTQ" _trimmed.fastq.gz)
    OUT="$OUTPUT_DIR/${SAMPLE}_subsample.fastq.gz"

    # Skip samples that are already done
    if [[ -s "$OUT" ]]; then
        echo "$SAMPLE: already done, skipping"
        continue
    fi

    N_READS=$(( $(zcat "$FASTQ" | wc -l) / 4 ))

    if (( N_READS <= TARGET_DEPTH )); then
        cp "$FASTQ" "$OUT"
        continue
    fi

    seqtk sample -s12 "$FASTQ" "$TARGET_DEPTH" \
	| tee >(pigz > "$OUT") \ 
	| seqtk seq -a - > "$OUTPUT_DIF_FASTA/${SAMPLE}.fasta"

done