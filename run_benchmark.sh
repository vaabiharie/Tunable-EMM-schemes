#!/usr/bin/env bash
set -euo pipefail

# 1. Make sure we're in the project root
cd "$(dirname "$0")"

# 2. Export PYTHONPATH so that `ers` is on the module path
export PYTHONPATH="$PWD"

# 3. Run the benchmark, pointing at the pickle
python3 -u ers/schemes/RangeBRCTimingBenchmark.py \
    ers/schemes/common/diff_lengths.pickle \
    --max_x 10 \
    --max_y 10 \
    --security_parameter 16 \
    --num_queries 1000
