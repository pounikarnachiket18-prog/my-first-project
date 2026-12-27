# render.sh offset step shots...   resumable: finished frames are skipped
cd "$(dirname "$0")";declare -A N=([1]=150 [2]=105 [3]=120 [4]=90 [5]=135 [6]=105 [7]=90 [8]=150 [9]=90 [10]=105 [11]=120 [12]=135 [13]=165 [14]=230)
o=$1;st=$2;shift 2;for s in "$@";do echo "== shot $s $(date +%T)";bash run.sh s$s F/s$s $o ${N[$s]} $st 50 6 | grep -v FRAME;done
