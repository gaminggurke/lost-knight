#!/bin/bash
# Erzeugt Normal- und Rauheitskarten aus den Farbtexturen der Karte (ImageMagick)
cd /var/home/cornichon/Downloads/minigame/Spiel/modelle
mach() { # quelle name groesse staerke
  magick "$1" -resize $3x$3 -colorspace gray -blur 0x1.0 \
    \( -clone 0 -define convolve:scale=-$4 -define convolve:bias=50% -morphology Correlate '3x1:-1,0,1' \) \
    \( -clone 0 -define convolve:scale=$4 -define convolve:bias=50% -morphology Correlate '1x3:-1,0,1' \) \
    \( -clone 0 -fill white -colorize 100 \) -delete 0 -set colorspace sRGB -combine -strip PNG24:karte_N_$2.png
  magick "$1" -resize $3x$3 -colorspace gray -auto-level -negate +level 35%,95% -strip PNG8:karte_R_$2.png
}
mach karte_T_Concrete_FlooTiles_Cracked_02_BC.png boden 2048 5
mach karte_T_Concrete_Planks_Worn00_BC.png wand 2048 4
mach karte_T_ConcreteDirty_00_BC.png dreck 512 5
ls -la karte_N_* karte_R_*
