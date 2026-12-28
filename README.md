# blocky-video-maker

Turns a short text script into a finished vertical 3D cartoon with voices, music, sounds and captions.
Twice a week GitHub makes the next unused script by itself and publishes it as a Release. No computer has to be on.
How to check, pause and repair it: [FIX_FROM_SCHOOL.md](FIX_FROM_SCHOOL.md).

## A script

```
# TITLE: The title for the video site
# DESCRIPTION: Two or three sentences. #shorts #story
# TAGS: shorts, story, funny
TITLE: The Title of the Story
MODE: blocky
MUSIC: spooky
CAST:
  Ida: woman, pony ginger hair, red coat, scarf white, pale skin
  Bo: man, short black hair, blue coat, beanie yellow, brown skin
SCENE: snowfield, day
  [Ida at left] [Bo at right]
  Ida (scared, point): Bo, look. My footprints. They're in front of me.
  Bo (laughing): Footprints go behind you, Ida.
  [camera close Bo]
  Narrator: Then something put its foot down.
```

- 125 to 150 spoken words give 45 to 55 seconds. 3 or 4 scenes work best.
- A line is `Name (feeling, movement): words.` The part in brackets can be left out.
- Everybody who is named in a scene stands there from the start, unless they `appear` or `enter`.
- Write sounds as normal words. Write numbers as words.

## Words that work

**Places:** attic, bakery, basement, beach, bedroom, bus, castle, cave, classroom, corridor, diner, elevator, farm, forest, greenhouse, hospital, kitchen, library, livingroom, museum, office, park, pool, rooftop, ship, shop, snowfield, space, stage, station, street, toyshop

**Times:** day, evening, night, spooky night

**People:** kid boy, kid girl, man, woman, old man, old woman, big, tiny toy; also monster, ghost, robot, streetlight. `voice only` is somebody who is heard but never seen.

**Looks:** hair short, side, spiky, curly, bob, long, pony, buns, bun, balding, bald. Skin pale, light, tan, olive, brown skin, dark, deep. Hats cap, beanie, tophat, witch, crown, chef, hood. Also glasses, freckles, beard, mustache, scarf, cape, apron, backpack, badge NAME, and top, coat, jacket, hoodie, suit, dress, pants, shorts with a colour.

**Colours:** red, dark red, blue, light blue, navy, green, dark green, yellow, orange, purple, pink, white, black, grey, brown, teal, gold, silver, blond, ginger, auburn, cream, turquoise

**Feelings:** neutral, happy, excited, sad, crying, angry, scared, shocked, worried, confused, smug, evil, sleepy, disgusted, embarrassed, laughing, calm, suspicious, proud, love, dreamy, guilty, furious, hopeful, bored, panic, mischief, serious, determined, nervous, relieved

**Movements in a spoken line:** wave, point, pointup, shrug, nod, shake, jump, cheer, clap, think, facepalm, crossarms, hips, shock, gasp, scream, laugh, bow, beg, whisper, shh, stop, sigh, lookup, lookdown, lookaround, stomp, crouch, kneel, headscratch, openarms

**Lines in square brackets**

| Line | What it does |
|---|---|
| `[Ida at left]` | where somebody starts: left, right, center, back, front, farleft, farright, door |
| `[Ida walks to door]` `[Ida leaves]` `[Bo enters from door]` `[Bo appears on right smoke]` `[Bo vanishes]` | moving |
| `[Ida holds lantern]` `[Ida puts down]` | things: lantern, flashlight, hammer, shovel, guitar, spoon, flower, map, camera, icecream, magnifier, phone, book, letter, paper, broom, box, gift, key, cup, pizza, balloon, wand, sandwich, umbrella, trophy |
| `[camera close Ida]` | close, extreme, medium, push, low, wide, `two Ida Bo`, zoompunch |
| `[sound knock]` | also bell, boom, clock, creak, boing, pop, door |
| `[music tense]` | also spooky, mystery, funny, happy, warm, sad, action |
| `[light flicker]` `[light red]` `[light shake]` | light and shaking |
| `[pause 0.7]` | seconds of silence |

## Folders

`scripts` the timetable, in the order of the numbers · `extra` scripts for "Make many Shorts" · `tests` test scripts · `studio` reads scripts, records voices, mixes sound, checks the video · `web` draws the pictures · `done.json` what is used

The pictures, stories and characters are original. Parts made by others: [LICENSES.md](LICENSES.md).
