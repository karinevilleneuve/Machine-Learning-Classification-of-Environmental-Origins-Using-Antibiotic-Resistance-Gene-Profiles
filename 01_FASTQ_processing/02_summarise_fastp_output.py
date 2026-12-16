import json
import glob
import os
import pandas as pd

# ----------------------------------------------------------------------------
# 1. LOAD DATA 𐦍
# ----------------------------------------------------------------------------

folder = '~/shared/FASTQ_trimmed'
json_files = sorted(glob.glob(os.path.join(folder, '*_report.json')))

# ----------------------------------------------------------------------------
# 2. PARSE JSON
# ----------------------------------------------------------------------------

rows = []

for json_file in json_files:
    with open(json_file) as f:
        data = json.load(f)

    sample = os.path.basename(json_file).replace('_report.json', '')
    reads_before = data['summary']['before_filtering']['total_reads']
    reads_after = data['summary']['after_filtering']['total_reads']

    rows.append({
        'Sample': sample,
        'Reads before trimming': reads_before,
        'Reads after trimming': reads_after,
    })

df = pd.DataFrame(rows).sort_values(by='Sample')

df['reads_kept_%'] = (df['Reads after trimming'] / df['Reads before trimming'] * 100).round(2)
df['reads_lost'] = df['Reads before trimming'] - df['Reads after trimming']

# ----------------------------------------------------------------------------
# 3. SUMMARY TABLE
# ----------------------------------------------------------------------------

df.to_csv('~/shared/fastp_json_summary.csv', index=False)
print(f"Processed {len(df)} samples")