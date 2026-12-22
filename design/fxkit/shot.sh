#!/bin/bash
# a plugin's FxShot without building JUCE again: shot.sh <slug> -> /tmp/fs/<slug>/FxShot  (needs KLEBSTOFF's build in /tmp/kb)
set -e; s=$1; R=/home/claude/$s; O=/tmp/fs/$s; mkdir -p $O; K=/tmp/kb
cd $K; F=$(ninja -t commands FxShot | grep "FxEditor.cpp.o -c" | head -1 | sed 's/ -o .*//; s/ -MD.*//' | sed "s#/home/claude/klebstoff/#$R/#g; s#-I[^ ]*juce_binarydata_FxData[^ ]*#-I$O/bd#g")
J=$(find $K -name juceaide -type f -perm -u+x | head -1)
if [ ! -f $O/bd/BinaryData.h ] || [ -n "$(find $R/res $R/fonts -newer $O/bd/BinaryData.h)" ]; then
rm -rf $O/bd; mkdir -p $O/bd; L=$(ls $R/fonts/ChakraPetch-*.ttf $R/res/panel.jpg $R/res/tag.png $R/res/big*.png $R/res/small*.png); n=$(echo "$L" | wc -l)
echo "$L" > $O/list; outs=""; for i in $(seq $((n+0))); do outs="$outs $O/bd/BinaryData$i.cpp"; done
$J binarydata BinaryData BinaryData.h $O/bd "$O/list" $outs 2>&1 | head -3
for f in $O/bd/*.cpp; do clang++ -std=c++17 -O0 -c $f -o ${f%.cpp}.o & [ $(jobs -r | wc -l) -ge 2 ] && wait -n; done; wait; fi
c() { $F -I$R/fx -I$R/plugin -o $O/$(basename $1 .cpp).o -c $R/$1; }
c fx/FxProcessor.cpp & c fx/FxEditor.cpp & wait -n; c plugin/Plugin.cpp & wait -n; c plugin/Display.cpp & wait -n; c tools/snapshot.cpp & wait
M=$(find $K/CMakeFiles/FxShot.dir -name "*.o" | grep -v "klebstoff\|/fx/\|/plugin/\|/tools/")
clang++ -o $O/FxShot $O/*.o $O/bd/*.o $M $(cd $K; ninja -t commands FxShot | tail -1 | grep -o ' -l[a-zA-Z0-9]*\| /usr/lib[^ ]*\.so\| -pthread' | sort -u | tr '\n' ' ') -ldl -lrt -lpthread
