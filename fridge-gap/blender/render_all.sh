#!/bin/bash
# renders every clip, two at a time; finished frames are kept, so it can be started again
S=/tmp/claude-0/s/203222320649/scratchpad; export DAM_ASSETS=$S/fk PYTHONWARNINGS=ignore; O=$S/film; mkdir -p $O; cd /home/user/my-first-project/fridge-gap/blender
for k in 0_push 4_blast 3_ice 5_story 0_push@b 3_ice@b 10_bill 2_cutaway 10_freezer 12_leak 9_spark 4_blast@b 5_story@b 8_hand 15_window 3_ice@c 2_inside 4_compressor 7_meter 8_gap; do
 n=$(python3 -c "from timeline import DUR; print(round(DUR['$k']*24)+8)"); echo "$k $n"; done | xargs -P 2 -L1 sh -c "$S/ven/bin/python -u scene.py \$0 $O/\$0 --w 576 --spp 4 --frames 0:\$1 > $O/\$0.log 2>&1; echo \$0 finished"
