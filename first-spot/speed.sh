# speed.sh WxH samples : 4 parts at once, 5 pictures each; prints seconds between pictures
i=0
for seg in march couch where again; do
SEG=$seg TSE_PLUGIN=$PWD/blender_side.py TSE_NATIVE=1 PICK_FRAMES=20,21,22,23 /opt/tse/venv/bin/python ../town-story-engine/bounce/run.py $PWD/story.py --fps 24 --sheet-only --res $1 --samples $2 --quality final --out out/speed_$1_$2/$seg > out/speed_$seg.log 2>&1 &
done; wait
for seg in march couch where again; do ls -rt --full-time out/speed_$1_$2/$seg/frames/*.png 2>/dev/null | awk -v s=$seg '{split($7,a,":"); t=a[1]*3600+a[2]*60+a[3]; if(NR==1)f=t; l=t; n=NR} END{print s,n,(l-f)/(n-1)}' ; done
