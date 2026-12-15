set -eu
cd "$(dirname "$0")"
export SC=${SC:-solidcraft-cli}
python3 build.py
python3 split.py
python3 assembly.py Mini180_R5_1 Open_R5_1 Service_R5_1
for n in Mini180_R5_1 Service_R5_1 Open_R5_1;do bash check.sh "$n" & done
wait
python3 travel.py > Build/travel.txt
bash render.sh
python3 sections.py
python3 pinview.py
# PS points to PrusaSlicer
python3 slicing.py R5_1
python3 plates.py
python3 validate.py > Build/verification.txt
