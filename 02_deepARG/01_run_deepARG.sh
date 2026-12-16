#!/bin/bash

#####################################################
# Before running this script generate text file with
# list of samples to pass to deepARG using : 
# ls ~/scratch/FASTA/*.fasta > samples_FASTA.txt
# If resubmitting after failure filter the list using : 
# for f in ~/scratch/FASTA/*.fasta; do s=$(basename "$f" .fasta) ls ~/scratch/deeparg/${s}.* >/dev/null 2>&1 || echo "$f"; done > samples_FASTA.txt
######################################################

#SBATCH --job-name=deeparg
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --output=logs/

##################################################### 𐦍

module load StdEnv/2023 python/3.11 gcc diamond bowtie2 samtools

source ~/projects/def-clazar/vilk/deeparg_env/bin/activate
export HF_HOME=~/projects/def-clazar/vilk/hf_cache
export HF_HUB_OFFLINE=1

INPUT=$(sed -n "${SLURM_ARRAY_TASK_ID}p" samples_FASTA.txt)
SAMPLE=$(basename "$INPUT" .fasta)
OUTDIR=~/scratch/deeparg

mkdir -p "$OUTDIR"

deeparg short_reads_pipeline --input-fasta "$INPUT" --output-file "$OUTDIR/$SAMPLE" --normalize-16s