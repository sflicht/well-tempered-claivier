#!/bin/sh
# From a fresh copy of the extracted project. Overwrites the generated media and index.
set -eu
cd "$(dirname "$0")"/..
bash code/build.sh
if [ "${1:-}" = "--rescore" ]; then
    : "${CLAVIER_REPO:?Set CLAVIER_REPO to an absolute path to the original checkout}"
    python3 code/write_coda.py
    python3 code/make.py ink
    python3 code/make.py air
    python3 code/make.py air 29f
    python3 code/editions.py --xml
else
    python3 code/make.py ink --stored
    python3 code/make.py air --stored
    python3 code/make.py air 29f --stored
    python3 code/editions.py
fi
python3 code/check_midi.py
python3 code/records.py
python3 code/data.py
python3 code/assemble.py
python3 code/audit.py
