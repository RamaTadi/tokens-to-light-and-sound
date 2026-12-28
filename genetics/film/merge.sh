#!/bin/bash
# Join the finished episodes into one film, with a title card and a chapter marker before each one.
# Usage, in this folder with ./rend compiled: bash merge.sh <folder with episode-01.mp4 ...> <output folder>
# Writes film.mp4 (1080p, compressed a little more than the episodes: at CRF=26 and 96k sound the eight episodes are 509 MB, just under the project folder's
# limit: 509 MB was accepted, 525 MB refused) and film-720p.mp4 (smaller). The parts are joined as they are before that encode, so the cards need the same encoder
# settings as the episodes; check that with the extradata hash if those settings change. Takes about 45 minutes on 4 cores.
set -e
IN=$(realpath "$1"); OUT=$(realpath "$2"); FF="ffmpeg -v error -y"
[ -f seg_card8_00.mp4 ] || python episode.py render 0 1
python -c "import episode;print('\n'.join(episode.TITLES))" > titles.txt
ms(){ ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" | awk '{printf "%d",$1*1000+.5}'; }
hdr(){ ffprobe -v error -select_streams v -show_entries stream=extradata_hash -show_data_hash md5 -of csv=p=0 "$1"; }
: > list.txt; printf ';FFMETADATA1\n' > marks.txt; T=0; N=1
while read -r TITLE; do
  CARD=card$N.mp4; EP=$IN/episode-0$N.mp4
  $FF -i seg_card${N}_00.mp4 -f lavfi -i anullsrc=r=48000:cl=mono -c:v copy -video_track_timescale 15360 -c:a aac -b:a 160k -shortest $CARD < /dev/null
  [ "$(hdr $CARD)" = "$(hdr "$EP")" ] || { echo "episode $N was encoded with other settings"; exit 1; }
  printf "file '%s'\nfile '%s'\n" "$PWD/$CARD" "$EP" >> list.txt
  END=$((T+$(ms $CARD)+$(ms "$EP")))
  printf '[CHAPTER]\nTIMEBASE=1/1000\nSTART=%s\nEND=%s\ntitle=%s. %s\n' $T $END $N "$TITLE" >> marks.txt; T=$END; N=$((N+1))
done < titles.txt
$FF -f concat -safe 0 -i list.txt -i marks.txt -filter_complex "[0:v]split[a][b];[b]scale=-2:720:flags=lanczos[c]" \
  -map "[a]" -map 0:a -map_metadata 1 -map_chapters 1 -c:v libx264 -preset medium -crf "${CRF:-26}" -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "$OUT/film.mp4" \
  -map "[c]" -map 0:a -map_metadata 1 -map_chapters 1 -c:v libx264 -preset medium -crf 24 -pix_fmt yuv420p -c:a aac -b:a 80k -movflags +faststart "$OUT/film-720p.mp4" < /dev/null
