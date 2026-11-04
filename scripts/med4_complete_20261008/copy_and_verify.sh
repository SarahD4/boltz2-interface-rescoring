#!/bin/bash
# copy_and_verify.sh  --  ADDED BY US, NOT IN ANY REPO.  Copy the complete MED4_RRS tree from the external (exFAT) drive to local
# disk and verify EVERY file by sha256 (source read twice: once by rsync, once for the checksum). The drive is only read.
set -e
SRC=/media/sarah/Sarah8TB/MED4_YeRI_Boltz_QT_supplement_20260821/structures/MED4_RRS
N=/share/work/sarah/med4_complete_20261008; DST=$N/structures/MED4_RRS
echo "$(date +%T) rsync start"
rsync -a --no-perms --no-owner --no-group --chmod=D2775,F664 "$SRC/" "$DST/"
echo "$(date +%T) rsync done: $(find $DST -type f | wc -l) files, $(du -sb $DST | cut -f1) bytes"
(cd "$SRC" && find . -type f -print0 | sort -z | xargs -0 -P 4 -n 64 sha256sum | sort -k2) > $N/snapshot/sha256_drive.txt
echo "$(date +%T) drive checksums: $(wc -l < $N/snapshot/sha256_drive.txt)"
(cd "$DST" && find . -type f -print0 | sort -z | taskset -c 16-23 xargs -0 -P 8 -n 64 sha256sum | sort -k2) > $N/snapshot/sha256_local.txt
echo "$(date +%T) local checksums: $(wc -l < $N/snapshot/sha256_local.txt)"
if cmp -s $N/snapshot/sha256_drive.txt $N/snapshot/sha256_local.txt; then echo "CHECKSUMS IDENTICAL: $(wc -l < $N/snapshot/sha256_local.txt) files"; else echo "CHECKSUMS DIFFER: $(diff $N/snapshot/sha256_drive.txt $N/snapshot/sha256_local.txt | grep -c '^[<>]') lines"; fi
echo "zero-byte files in the copy: $(find $DST -type f -size 0 | wc -l); dirs: $(find $DST -mindepth 1 -maxdepth 1 -type d | wc -l)"
chmod -R a-w "$DST"; echo "$(date +%T) copy set read-only; COPY_VERIFY_DONE"
