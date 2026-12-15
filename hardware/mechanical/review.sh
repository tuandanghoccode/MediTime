set -e
python3 assembly.py
for n in Mini180_R5_1 Open_R5_1 Service_R5_1;do bash check.sh "$n" & done
wait
bash render.sh &
fc=${FREECAD_ROOT:?Set FREECAD_ROOT to the FreeCAD prefix containing bin/python and lib}
export LD_LIBRARY_PATH=$fc/lib PYTHONPATH=$fc/lib
"$fc/bin/python" Audit/step.py >Audit/body.txt
"$fc/bin/python" stepcheck.py > Build/freecad.txt
wait
