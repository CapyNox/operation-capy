![Operation: Capy](media/cover.jpg)

# Operation: Capy

A first-person shooter in **Unreal Engine 5.8** where nine capybara soldiers, six of them with a special ability, fight over floating islands and a frozen front line. Nobody dies here: defeated capybaras retreat.

**Status:** playable, in active development. This repository is a showcase. The full project (about 9 GB of Unreal assets) is not public.

**Watch:** [Trailer](https://youtube.com/shorts/iV1IjarBUNI) · [Fruit grenades](https://youtube.com/shorts/1t4g_1LvE4Q) · [1 capybara vs 10 enemies](https://youtube.com/shorts/_HMwuOQQJic) (videos are in Uzbek and use Blender-rendered scenes; everything under "In-game" below is captured in Unreal)

## In-game

| Jump pad to the flag island | Coconut grenade |
|---|---|
| ![Jump pad](media/jump_pad.gif) | ![Grenade](media/grenade_throw.gif) |

| | |
|---|---|
| ![Flag zone](media/islands_flag_zone.jpg) | ![Winter trench](media/winter_trench.jpg) |
| ![HUD and web gloves](media/hud_web_gloves.jpg) | ![Medic device](media/medic_device.jpg) |
| ![Weapon inspect](media/weapon_inspect.jpg) | ![Blizzard](media/weather_blizzard.jpg) |

The HUD shown is Uzbek; the game also runs in English and Russian.

## What is in the game

| System | Details |
|---|---|
| **Modes** | Elimination (12 enemies, up to 6 at once) and flag control: hold the zone to 100%, then carry the flag home while enemies try to do the same |
| **Characters** | 9 soldiers with their own health and weapon limits, six with an ability: camouflage, shield, web glove, reviving teammates |
| **Weapons** | 13 guns including a corner-shot pistol, dual SMGs, a melee bat, and three fruit grenades (blast, gas, flash) |
| **Damage** | Per-bone hit zones: head and neck x2.5, body x1, legs x0.5 |
| **Movement** | Sprint with fatigue, crouch, slide, ledge climb; speed depends on the weapon in hand |
| **Weather** | Snow, blizzard, fog, rain and thunderstorm, changing during a round and stopping under roofs |
| **Interface** | Main menu, soldier and weapon selection, 4 graphics presets, 3 languages |

## Problems solved

- **Loading time.** Map changes took over 30 s because soldiers and guns were unloaded and re-read every time. A GameInstance now keeps the shared classes loaded: 36 s to 3.2 s on the winter map, 34 s to 1.1 s on the islands.
- **Menu start.** The menu referenced every soldier and gun. Replacing hard references with background loading cut the first start from 45-80 s to about 15 s.
- **Frame rate with many enemies.** Update-rate-optimised animation and skipping bone updates for off-screen enemies raised a 6-enemy fight from 25-64 FPS to 79-88 FPS (Low preset, 1600x900, approximate).
- **Weather without particle systems.** All snow and rain is one 12,000-triangle mesh moved in the vertex shader, see [`shaders/precipitation.hlsl`](shaders/precipitation.hlsl).

## In this repository

| Path | What it is |
|---|---|
| [`shaders/`](shaders) | HLSL from the weather materials: precipitation and storm clouds |
| [`tools/import_weapons.py`](tools/import_weapons.py) | Unreal Editor script that imports weapons, builds materials, sets up Nanite and LODs, and checks animation lengths |
| [`data/`](data) | Balance tables: weapons, soldiers, weather |

## How it is made

Solo project with an **AI-assisted workflow**. I own the game idea, design, rules, art direction, play-testing and every accept-or-reject decision. Much of the code, editor scripting and Blender modelling was produced with Claude Code under my direction.

- Unreal Engine 5.8: Blueprints, UMG, materials, Nanite, Lumen, Python editor scripting
- Blender: characters, weapons, maps, rigs and animations
- Started from Epic's First Person / Shooter template

## Rights

Copyright © 2026 CapyNox. All rights reserved. The files are here for viewing and evaluation. Unreal Engine and its template content belong to Epic Games.
