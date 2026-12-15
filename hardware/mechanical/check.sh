set -e
n="$1"
"$SC" run Build/check.json --in CAD/$n.sc --results --json-out Build/$n.check.json --quiet
python3 report.py Build/$n.check.json
