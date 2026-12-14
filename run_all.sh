#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 sim/quorum_sim.py | tee evidence/sim.log
sha256sum report.md README.md sim/quorum_sim.py evidence/sim.log \
  > evidence/SHA256SUMS
cat evidence/SHA256SUMS
sha256sum -c evidence/SHA256SUMS
echo "run_all=PASS"
