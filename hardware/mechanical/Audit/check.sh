set -eu
fc=${FREECAD_ROOT:?Set FREECAD_ROOT to the FreeCAD prefix containing bin/python and lib}
export LD_LIBRARY_PATH=$fc/lib PYTHONPATH=$fc/lib
for name in m3 fit extra clamp;do
 "$fc/bin/python" Audit/$name.py >Audit/$name.txt || exit 1
 echo "$name OK"
done
