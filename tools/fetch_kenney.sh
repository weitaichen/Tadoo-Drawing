#!/usr/bin/env bash
# Download Kenney's CC0 vector files used to build the characters.
# Official source: https://kenney.nl/assets/animal-pack-redux and https://kenney.nl/assets/toon-characters-1
# These URLs point at a public GitHub mirror of the same packs.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p src
B=https://raw.githubusercontent.com/ETdoFresh/kenney.nl/master
curl -fsSL -o src/round.svg "$B/kenney_animalpackredux/Vector/round.svg"
for c in "Female adventurer:femaleAdventurer" "Male adventurer:maleAdventurer" "Female person:femalePerson" "Male person:malePerson" "Robot:robot"; do
  dir="${c%%:*}"; name="${c##*:}"
  curl -fsSL -o "src/character_${name}.svg" "$B/kenney_tooncharacters1/${dir// /%20}/Vector/character_${name}.svg"
done
ls -l src
