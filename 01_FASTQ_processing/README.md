# Content of this directory

[01_run_fastp.sh](https://github.com/karinevilleneuve/Machine-Learning-Classification-of-Environmental-Origins-Using-Antibiotic-Resistance-Gene-Profiles/blob/main/01\_FASTQ\_processing/01\_run\_fastp.sh)**

Script used to trim all reads to 100 base pairs using [fastp](https://github.com/opengene/fastp)


[02_summarise_fastp_output.py](https://github.com/karinevilleneuve/Machine-Learning-Classification-of-Environmental-Origins-Using-Antibiotic-Resistance-Gene-Profiles/blob/main/01_FASTQ_processing/02_summarise_fastp_output.py)

Python script used to summarise each json file produced by fastp into a single comma-seperated-value file (csv) containning the following header :

* Sample ID
* Reads before trimming
* Reads after trimming
* Reads kept (%)
* Reads lost

[03_run_seqtk.sh](https://github.com/karinevilleneuve/Machine-Learning-Classification-of-Environmental-Origins-Using-Antibiotic-Resistance-Gene-Profiles/blob/main/01_FASTQ_processing/03_run_seqtk.sh)

Script used to subsample every FASTQ to 30 million reads and generate FASTA file required by DeepARG

