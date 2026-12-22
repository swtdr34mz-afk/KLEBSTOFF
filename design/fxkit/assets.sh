for k in 1.12 .54; do python3 scene_assets.py klebstoff 40 100 $k > /tmp/a_$k.txt 2>&1; done
for s in klebstoff schlafwagen hellseher fettnapf tiefgarage; do python3 scene_assets.py $s 40 100 panel > /tmp/a_$s.txt 2>&1; done; touch assets/fertig
