#!/usr/bin/env bash
set -euo pipefail

# ——— Defaults ———
SCHEME="linear"
DATA_FILE="ers/schemes/common/diff_lengths.pickle"
MAX_X=8
MAX_Y=8
SEC_PARAM=16
NUM_QUERIES=1000
ENGINES="emm"

# ——— Usage ———
usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

Options:
  -s SCHEME       Scheme to run. one of: range_brc, quad_brc, linear, qdag_src
                  (default: $SCHEME)
  -d DATA_FILE    Path to .pickle dataset
                  (default: $DATA_FILE)
  -e ENGINES      Engines to benchmark, space or comma separated
                  (default: $ENGINES)
  -x MAX_X        engine MAX_X (default: $MAX_X)
  -y MAX_Y        engine MAX_Y (default: $MAX_Y)
  -k SEC_PARAM    security parameter (default: $SEC_PARAM)
  -n NUM_QUERIES  number of queries (default: $NUM_QUERIES)
  -h              show this help and exit

Example:
  # run linear on two engines with a custom data file
  ./run.sh -s linear -d data/mydata.pickle -e "emm fpemm" -n 500
EOF
  exit 1
}

# ——— Parse flags ———
while getopts "s:d:e:x:y:k:n:h" opt; do
  case "$opt" in
    s) SCHEME="$OPTARG" ;;
    d) DATA_FILE="$OPTARG" ;;
    e) ENGINES="${OPTARG//,/ }" ;;  # replace commas with spaces
    x) MAX_X="$OPTARG" ;;
    y) MAX_Y="$OPTARG" ;;
    k) SEC_PARAM="$OPTARG" ;;
    n) NUM_QUERIES="$OPTARG" ;;
    h) usage ;;
    *) usage ;;
  esac
done

# ——— Validate scheme ———
case "$SCHEME" in
  range_brc|quad_brc|linear|qdag_src) ;;
  *)
    echo "Error: unknown scheme '$SCHEME'" >&2
    usage
    ;;
esac

# ——— Run! ———
echo "▶ scheme        = $SCHEME"
echo "  data_file     = $DATA_FILE"
echo "  max_x,max_y   = $MAX_X, $MAX_Y"
echo "  security_param= $SEC_PARAM"
echo "  num_queries   = $NUM_QUERIES"
echo "  engines       = $ENGINES"
echo

python -m ers.schemes.New_benchmark \
  --data_file         "$DATA_FILE" \
  --max_x             "$MAX_X" \
  --max_y             "$MAX_Y" \
  --security_parameter "$SEC_PARAM" \
  --num_queries       "$NUM_QUERIES" \
  --scheme            "$SCHEME" \
  --engine            $ENGINES
