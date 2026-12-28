# Lost Knight

Ein kleines 3D-Actionspiel (Godot 4.8): Eine Ritterin kämpft in einer Ruinenstadt gegen Wellen von Zombies und Zombie-Engeln.

## Spielen

Unter **Releases** gibt es drei Dateien:

- **Windows:** `LostKnight.exe` herunterladen und doppelklicken (Windows warnt evtl. vor unbekannter App: „Weitere Informationen“ → „Trotzdem ausführen“).
- **Android:** `LostKnight.apk` aufs Handy laden und installieren (Installation aus unbekannten Quellen erlauben). Gesteuert wird per Touch: links ziehen zum Laufen, rechts wischen für die Kamera, Knöpfe für Hieb, Sprung, Block, Spezial und Ult.
- **Linux:** siehe unten.

### Linux

Unter **Releases** die Datei `LostKnight.x86_64` herunterladen, dann:

```
chmod +x LostKnight.x86_64
./LostKnight.x86_64
```

Es ist eine einzelne Datei, Godot muss nicht installiert sein. Nötig ist eine Grafikkarte mit Vulkan.
Die Grafikqualität lässt sich im Menü einstellen (Niedrig bis Ultra).

Alternativ den Ordner `Spiel/` in Godot 4.8 öffnen und starten.

## Steuerung

| Taste | Aktion |
|---|---|
| W A S D | Laufen |
| Shift | Schneller |
| Leertaste | Springen, halten zum Fliegen |
| Linksklick | Angreifen, in der Luft: Sturzhieb |
| Rechtsklick halten | Mit dem Schild blocken |
| E | Besondere Attacke |
| Q | Ult, nach 10 besiegten Gegnern bereit |
| Mausrad | Zoom |
| Esc | Pause |
| F11 | Vollbild |

## Ordner

- `Spiel/`: das Godot-Projekt
- `Quellen/`: Bauskripte (Blender/Python) für Modelle, Karte und Töne, Testskripte (`Quellen/bau/t*.gd`)

## Linux-Datei selbst bauen

```
cd Spiel
godot --headless --export-release "Linux" ../Export/LostKnight.x86_64
```

(Godot-4.8-Exportvorlagen müssen installiert sein.)

## Credits

Ritterin: "Angel Paladin - Image to 3D - Snapshapy" von Sara Yilmaz
(https://sketchfab.com/3d-models/angel-paladin-image-to-3d-snapshapy-5ada7beaed554986af97dd1ffdc92694),
Lizenz: Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/).
Verändert: Rig, Animationen, Rüstungsteile und Ult-Körper für das Spiel angepasst.

### Musik und Töne

Musik: "Tempting Secrets", "Clash Defiant" und "Five Armies" von Kevin MacLeod (incompetech.com),
Lizenz: Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/).

Geräusche: CC0, Details in `Spiel/ton/QUELLEN.txt`.
