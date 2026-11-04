#!/bin/bash
# run_stage2_ipsae.sh  --  ADDED BY US, NOT IN ANY REPO.  Full ipsae.py run (18,730 samples, cores 16-23, 1 thread per process),
# then re-checksum the export files and compare with the pre-run snapshot.
set -e
N=/share/work/sarah/yeri_5sample_interface_20261006; cd $N
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
date +"%F %T start"
taskset -c 16-23 /share/work/sarah/envs/qt_env/bin/python scripts/run_ipsae_yeri.py \
  --pairs /share/work/sarah/yeri_pdockq_20260930/phase2/all_pairs_3746.csv --out ipsae/ipsae_per_sample.csv --workers 8
date +"%F %T ipsae done"
scripts/checksum_export.sh after
cmp snapshot/sha256_before.txt snapshot/sha256_after.txt && echo "sha256 before == after: identical (18,730 files)"
cmp snapshot/stat_before.txt snapshot/stat_after.txt && echo "size+mtime before == after: identical"
echo STAGE2_IPSAE_DONE
