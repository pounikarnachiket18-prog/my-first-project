#!/usr/bin/env bash
# Final 1080x1920 stills. Run from blender/. Skips any still that already exists, so it can be re-run after a restart.
# Group A (no people / people from far or behind) first; group B (people close-up) after the hair/dhoti/hand fixes.
cd "$(dirname "$0")/../blender" || exit 1
OUT=../renders/stills/final; mkdir -p "$OUT" ../renders/logs
W=1080; H=1920; N=${SAMPLES:-48}
r() {  # r <name> <env...> -- <script> <args before out> ; output path and size are appended
  local name=$1; shift; local envs=(); while [ "$1" != "--" ]; do envs+=("$1"); shift; done; shift
  local script=$1; shift
  [ -s "$OUT/$name.png" ] && return
  echo "$(date +%T) START $name" >> ../renders/logs/stills.log
  env "${envs[@]}" timeout 7200 python3 "shots/$script" -- "$@" "$OUT/$name.png" $W $H ${S:-$N} >> "../renders/logs/still_$name.log" 2>&1
  echo "$(date +%T) DONE $name $([ -s "$OUT/$name.png" ] && echo ok || echo FAIL)" >> ../renders/logs/stills.log
}
GROUP=${1:-A}
if [ "$GROUP" = A ]; then
  S=32 r 1.2 -- shot_landscape.py 1.2
  r 1.4 -- shot_house.py 1.4
  r 2.1 -- shot_station.py 2.1
  r 2.2 -- shot_cabin.py 2.2
  r 2.3_red ASPECT=red -- shot_station.py 2.3
  r 2.3_green ASPECT=green -- shot_station.py 2.3
  r 2.5 -- shot_station.py 2.5
  r 3.3 -- shot_cabin.py 3.3
  r 3.4 -- shot_inserts.py 3.4
  r 3.5a -- shot_station.py 3.5
  S=32 r 3.5b -- shot_landscape.py 3.5b
  r 4.3 -- shot_inserts.py 4.3
  r 4.4 -- shot_house.py 4.4
  r 5.2 -- shot_station.py 5.2
  r 5.3 -- shot_cab.py 5.3
  r 5.5 -- shot_flashback.py 5.5
  r 5.6 -- shot_cab.py 5.6
  S=32 r 9.7 -- shot_landscape.py 9.7
  # clock: dial plate + each hand at 12 o'clock on transparent film, rotated in the edit (1.1, 2.4, 4.1, 9.1)
  [ -s "$OUT/clock_dial.png" ] || r clock_full -- shot_station.py 1.1
  for L in dial hour minute second; do
    [ -s "$OUT/clock_$L.png" ] && continue
    echo "$(date +%T) START clock_$L" >> ../renders/logs/stills.log
    timeout 7200 python3 shots/shot_station.py -- 1.1 "$OUT/clock_$L.png" $W $H $N $L >> ../renders/logs/still_clock_$L.log 2>&1
    echo "$(date +%T) DONE clock_$L" >> ../renders/logs/stills.log
  done
  [ -s "$OUT/5.1.png" ] || { timeout 7200 python3 shots/shot_shrine.py -- "$OUT/5.1.png" $W $H $N >> ../renders/logs/still_5.1.log 2>&1; echo "$(date +%T) DONE 5.1" >> ../renders/logs/stills.log; }
  [ -s "$OUT/9.2.png" ] || { timeout 7200 python3 shots/lookdev_s9_2.py -- "$OUT/9.2.png" $W $H $N >> ../renders/logs/still_9.2.log 2>&1; echo "$(date +%T) DONE 9.2" >> ../renders/logs/stills.log; }
else
  r 1.6 -- shot_people_house.py 1.6
  r 1.7 -- shot_people_house.py 1.7
  r 2.6 -- shot_station.py 2.6
  r 3.1 -- shot_station.py 3.1
  r 3.2 -- shot_cabin.py 3.2
  r 4.2 -- shot_people_track.py 4.2
  r 4.6 -- shot_people_house.py 4.6
  r 4.7 -- shot_people_house.py 4.7
  r 5.4 -- shot_cab.py 5.4
  r 6.1 -- shot_cab_konkan.py 6.1
  r 6.2 -- shot_cab.py 6.2
  r 6.3 -- shot_people_house.py 6.3
  r 6.4 -- shot_room.py 6.4
  for s in 6.5 7.1 7.2 7.3 8.1 8.2 8.3 8.4 8.5 8.6 8.7 9.3 9.4; do r $s -- shot_courtyard.py $s; done
  r 9.5 -- shot_cab_konkan.py 9.5
fi
echo "$(date +%T) GROUP $GROUP FINISHED" >> ../renders/logs/stills.log
