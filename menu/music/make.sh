#!/bin/zsh
# originals/*.mp3 (as Suno gave them) -> menu/music/*.mp3 for the page: all equally loud, 128 kbit, silence at the start cut, without the account name in the file. Run it again after adding a song: zsh menu/music/make.sh
cd ${0:A:h}
for f in originals/*.mp3; do
  [[ ${f:t} -nt $f ]] && continue
  ffmpeg -v error -y -i $f -map 0:a -map_metadata -1 -af 'silenceremove=start_periods=1:start_threshold=-50dB,loudnorm=I=-18:TP=-2:LRA=11' -ar 44100 -b:a 128k -metadata title="${f:t:r}" -metadata comment='made with Suno' ${f:t} &
done; wait
