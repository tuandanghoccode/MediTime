set -e
for n in 'Mini180_R5_1 0.70 455 42 Front' 'Mini180_R5_1 2.67 455 46 Rear' 'Service_R5_1 0.88 520 12 Service' 'Open_R5_1 -0.65 485 20 Open'; do
 set -- $n
 "$SC" snapshot CAD/$1.sc --no-grid --no-axes --width 980 --height 1100 --camera "{\"target\":[90,$4,120],\"yaw\":$2,\"pitch\":0.32,\"distance\":$3,\"fov\":0.8}" --out "$5.png" &
done
wait
