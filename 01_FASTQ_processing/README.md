# Content of this directory 

**01_run_fastp.sh**

Script use to trim all reads to 100 base pairs using fastp 

**02_summarse_fastp_output.py**

Python script used to summarise into a single csv the details from each fastp output (Sample, Reads before trimming, Reads after trimming, Reads kept (%), Reads lost)

**03_run_seqtk.sh**

Script used to subsample every FASTQ and generate FASTA file 