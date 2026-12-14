# PotG garden animal house

Two concept designs for a garden animal house. Concept only, not for construction.

**[Open the builder pack (PDF, 6 A3 sheets)](PotG-builder-pack.pdf)**

The PDF may download on a phone. Every plan and picture is also shown below.

## Option 1 · C03 Tegu and iguana (10500 × 7500 clear)

Meerkats, lobby with the Tegu and iguana rooms, then the skunk room with its run beside it. The meerkat run is the only L shape. Each reptile has one solid door and one acrylic viewing panel. No glass.

![Option 1 floor plan](PotG-C03.png)

[Plan as SVG](PotG-C03.svg)

| From the lawn | Inside the lobby |
| --- | --- |
| ![C03 from the lawn](renders/PotG-C03/01-lawn.jpg) | ![C03 lobby](renders/PotG-C03/02-lobby.jpg) |
| **Reptile rooms** | **Roof off** |
| ![C03 reptile rooms](renders/PotG-C03/03-reptile-rooms.jpg) | ![C03 roof off](renders/PotG-C03/04-roof-off.jpg) |

## Option 2 · C01 Iguana only (9000 × 7500 clear)

The same layout without the Tegu: meerkats, lobby with the iguana room behind it, then the skunk room with its run beside it.

![Option 2 floor plan](PotG-C01.png)

[Plan as SVG](PotG-C01.svg)

| From the lawn | Inside the lobby |
| --- | --- |
| ![C01 from the lawn](renders/PotG-C01/01-lawn.jpg) | ![C01 lobby](renders/PotG-C01/02-lobby.jpg) |
| **Iguana room** | **Roof off** |
| ![C01 iguana room](renders/PotG-C01/03-ronnie.jpg) | ![C01 roof off](renders/PotG-C01/04-roof-off.jpg) |

## Meerkat run door · Both options

D5 is a solid wooden door with integral lockable hatch, shown here from the run.

![D5 with a low hatch in the timber leaf](renders/meerkat-door-hatch.jpg)

## Regenerate

The C03 render also writes the shared door close-up. Use `--only=05` to render just that view.

```sh
python3 c02.py
/tmp/potg3d/bin/python c02.py render c03
/tmp/potg3d/bin/python c02.py render c01
python3 pack.py
```
