#!/bin/bash

##################################################### 𐦍
# Set input and output directories
INPUT_DIR=~/shared/FASTQ
OUTPUT_DIR=~/shared/FASTQ_trimmed
mkdir $OUTPUT_DIR
##################################################### 𐦍

# Loop through all single-end files

for FASTQ in "$INPUT_DIR"/*.fastq.gz; do
    SAMPLE=$(basename "$FASTQ" .fastq.gz)
    ~/shared/fastp \
        -i $FASTQ \
        -o $OUTPUT_DIR/${SAMPLE}_trimmed.fastq.gz \
        --max_len1 100 \
        --thread 4 \
        --html $OUTPUT_DIR/${SAMPLE}_report.html \
        --json $OUTPUT_DIR/${SAMPLE}_report.json
done