cd /home/user/dialect7
declare -A S=([119]=hungary)
while [ ${#S[@]} -gt 0 ]; do
  L=$(curl -s "https://api.github.com/repos/azcm1/cc1212-footage./releases?per_page=20" | python3 -c "
import json,sys
for r in json.load(sys.stdin):
  for a in r['assets']:
    if '20261205' in a['name'] and a['state']=='uploaded': print(a['id'],a['name'][-13:-10])")
  while read id n; do
    [ -z "${S[$n]}" ] && continue
    curl -sL --retry 4 -H "Accept: application/octet-stream" -o hq/clip_$n.mp4 https://api.github.com/repos/azcm1/cc1212-footage./releases/assets/$id
    a=$(ffprobe -v error -show_entries format=duration -of csv=p=0 hq/clip_$n.mp4); b=$(ffprobe -v error -show_entries format=duration -of csv=p=0 raw/clip_$n.mp4)
    if python3 -c "import sys;sys.exit(abs($a-$b)>0.05)"; then mv -f hq/clip_$n.mp4 raw/clip_$n.mp4; python3 -I cut7.py ${S[$n]} >/dev/null && python3 -I gen7.py ${S[$n]} >/dev/null && echo "READY ${S[$n]}"; unset S[$n]; else echo "MISMATCH $n $a $b"; fi
  done <<< "$L"
  [ ${#S[@]} -gt 0 ] && sleep 120
done
echo ALLDONE
