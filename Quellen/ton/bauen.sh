#!/bin/bash
# Baut alle Toene neu: roh -> an -> mischen.py -> wav -> Spiel/ton/*.ogg
cd /var/home/cornichon/Downloads/minigame/Quellen/ton; mkdir -p an wav /var/home/cornichon/Downloads/minigame/Spiel/ton; rm -f an/* wav/*
for f in roh/*; do case $f in *musik*) continue;; esac; b=$(basename "$f"); ffmpeg -nostdin -v error -y -i "$f" -ac 1 -ar 44100 -f f32le "an/${b%.*}.f32"; done
flatpak run --filesystem=/var/home/cornichon/Downloads/minigame org.blender.Blender -b --python /var/home/cornichon/Downloads/minigame/Quellen/ton/mischen.py 2>&1 | grep -E 'TON|Error|File "/var|line'
for f in wav/*.wav; do ffmpeg -nostdin -v error -y -i $f -c:a libvorbis -q:a 5 /var/home/cornichon/Downloads/minigame/Spiel/ton/$(basename $f .wav).ogg; done
for m in Tempting_Secrets:musik_menue Clash_Defiant:musik_kampf1 Five_Armies:musik_kampf2; do [ -f /var/home/cornichon/Downloads/minigame/Spiel/ton/${m#*:}.ogg ] || ffmpeg -nostdin -v error -y -i roh/musik_${m%:*}.mp3 -af loudnorm=I=-17:TP=-2:LRA=9 -ar 44100 -c:a libvorbis -q:a 4 /var/home/cornichon/Downloads/minigame/Spiel/ton/${m#*:}.ogg; done
rm -rf an; du -sh /var/home/cornichon/Downloads/minigame/Spiel/ton
