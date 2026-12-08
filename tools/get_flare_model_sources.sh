#!/bin/sh
# FLARE source models used in this experimental derivative. CC BY-SA 3.0.
set -eu
cd "$(dirname "$0")/.."
ref=c641d2ac2801617f6be3e327454de39250d489b9
mkdir -p .cache/flare-models
for name in mace male_head1 plate_boots plate_cuirass plate_gauntlets plate_greaves; do
  gh api -H 'Accept: application/vnd.github.raw' "repos/flareteam/flare-game/contents/art_src/characters/hero/$name.blend?ref=$ref" > ".cache/flare-models/$name.blend"
done
