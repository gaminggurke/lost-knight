# Lost Knight

Ein kleines 3D-Actionspiel (Godot 4.8): Eine Ritterin kämpft in einer Ruinenstadt gegen Wellen von Zombies und Zombie-Engeln.

## Spielen (Linux)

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

## Musik und Töne

Musik: "Tempting Secrets", "Clash Defiant" und "Five Armies" von Kevin MacLeod (incompetech.com),
Lizenz: Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/).

Geräusche: CC0, Details in `Spiel/ton/QUELLEN.txt`.
