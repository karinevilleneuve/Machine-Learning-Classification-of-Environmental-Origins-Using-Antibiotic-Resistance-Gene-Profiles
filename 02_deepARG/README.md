# 02 | DeepARG

This directory contains scripts and files used for the detection and quantification of antibiotic resistance genes (ARGs) using [DeepARG v2.0.0](https://github.com/gaarangoa/deeparg).

---

## Analysis overview

DeepARG was run using the **short-read pipeline** to identify ARGs from metagenomic sequencing data. Gene counts were normalized against 16S rRNA gene abundance using the `--normalize-16s` flag.

---

## Downstream analysis

The **subtype ARG abundance matrix** (files ending in `.subtype`) was used for all subsequent downstream analyses.

