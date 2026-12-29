# Nightclub

Everything to furnish and light a nightclub in Minecraft 1.20.1 (Forge). It needs no other mod.

![The facade](docs/facade.png)

*Pictures are renders made outside the game: the light in game is flatter. The buildings in them are not part of the mod.*

## What is in it

- **Bar**: counters with straight, corner and end pieces, lit back bar shelves, cabinets, stools, half-moon pendants, a BAR sign.
- **Lounge**: banquettes with inner and outer corners, low tables with or without a lamp, standing tables, small lamps.
- **Entrance**: queue posts and belts, control frame, search table, cloakroom rails, code lockers.
- **DJ booth and dance floor**: booth front and table, pit barriers with a gate, sub bay grilles, gentle ramps, brass floor lines, floors nothing spawns on.
- **Facade**: brass arches from 6 to 9 blocks, moon phases, display cases, the great brass ring and the PÉRIGÉE sign.
- **Loudspeaker rig**: corner gantry with its hangers, monitor stand, corner shelf and sub niche.
- **Work light**: ceiling strips and the switch that turns them on, for cleaning and closing time.
- Washrooms, first aid, wall labels, acoustic panels, brushed brass blocks and slabs.

![The bar](docs/bar.png)

![The lounge](docs/lounge.png)

Counters, banquettes and barriers join their neighbours by themselves. Large objects go down, and come back, in one go. Every block is a plain
block without a block entity, so a full club does not weigh on the server.

Most pieces have no crafting recipe: take them from the creative tab.

## Install

Put the jar from the [releases](https://github.com/naileclevrai/concertstage-nightclub/releases) in `mods/`, on the server and on every client.
Do not remove it from a world that uses it: its blocks would disappear.

## Build

Java 17. `./gradlew build` makes the jar in `build/libs`, `./gradlew runGameTestServer` runs the tests.
Models, textures, texts and lists are written by `tools/genere.py`; `tools/LISEZMOI.md` explains it (in French).

## Licence

MIT, see [LICENSE](LICENSE).
