# Web fork controls

This fork changes DDA's default keys so every screen follows the same rules.

## House rules (every screen)

| Key | Does |
|---|---|
| Arrows | move the cursor in menus and lists |
| Enter | select / confirm |
| Space | confirm in single-choice menus; tick items in multi-select lists |
| Esc | back / cancel (nothing else closes a screen) |
| Tab / Shift+Tab | next / previous tab or column |
| / | search |
| Backspace | clear the search |
| ? | list every key on the current screen |

## In the world

| Key | Does |
|---|---|
| W A S D | move |
| Q E Z C | move diagonally |
| Space | interact: examine, talk, vehicle menu, pick up |
| u | use item |
| h | wield (hold) |
| k | smash (kick) |
| l | drop |
| j | close door |
| x | look around |
| Enter | action menu: every action, by category |
| Esc | main menu |
| i | inventory |
| g | pick up |
| r / R | reload / read |
| f / t | fire / throw |
| E | eat or drink |
| W / T | wear / take off |
| b | craft |
| H | construction (hammer) |
| n | sleep (nap) |
| . / , | wait one turn / wait longer |
| y | movement mode: walk, run, crouch, prone |
| P | character sheet |
| L | message log |
| m | world map |
| < / > | stairs up / down |
| = / - | zoom in / out |
| Tab | attack nearest enemy |
| 1 / 2 / 3 | aim levels while aiming |

Rarely used actions (body status, mutations, factions, diary, spells...) are in the
Enter action menu.

## World map (m)

| Key | Does |
|---|---|
| W A S D, Q E Z C | pan |
| = / - | zoom |
| r | weather overlay |
| t | center on travel target |
| W / g | choose / go to travel destination |
| / | search |

## Character creation

| Key | Does |
|---|---|
| Tab / Shift+Tab | next / previous step (Tab on the last step finishes) |
| g / o | gender / outfit |
| r | randomize this step |
| n | random name |
| R | reroll the character |
| A | reroll everything, scenario included |
| t | save as template |
| c / l | city / starting location |
| d / D | game start date / cataclysm date |
| u | undo date changes |
| s | sort |

## Maintaining this

The scripts in `tools/web_fork/` rewrite `data/raw/keybindings.json` and are safe to rerun:

- `house_rules.py`: the global rules above
- `chargen.py`: character creation
- `main_game.py`: in-world layout
- `screens.py`: per-screen fixes (world map, construction)
- `apply_all.sh`: rebuilds the whole file from upstream 0.I plus all of the above
- `audit.py <repo>`: checks all screens for key conflicts, extra close keys, symbol-only keys and vi-key navigation
