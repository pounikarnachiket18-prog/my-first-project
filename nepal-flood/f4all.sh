# f4all.sh "SHOT SHOT" outsuffix : two workers per shot (even/odd frames); frames on disk are kept
for x in $1;do n=$(echo "1:128 2:120 3:110 4:135 5:180 6:96 8:125 9:104 10:112 11:135 12:165 13:78"|tr ' ' '\n'|grep "^$x:"|cut -d: -f2);bash f4.sh $x 0 $n 2 42 9 k$x & bash f4.sh $x 1 $n 2 42 9 k$x & wait;echo "DONE $x";done
