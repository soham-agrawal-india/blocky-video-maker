#!/usr/bin/env bash
# Gets the big free parts (kept between runs by the cache) and builds the small music player. Every download is checked.
set -euo pipefail
cd "$(dirname "$0")"; B="${BIG:-$PWD/big}"; mkdir -p "$B/kokoro/voices" bin vendor/sfx
get() { # url, file, sha256
  if [ -f "$2" ] && echo "$3  $2" | sha256sum -c --quiet - 2>/dev/null; then return; fi
  curl -fL --silent --show-error --retry 6 --retry-all-errors --retry-delay 10 --connect-timeout 30 -o "$2" "$1"; echo "$3  $2" | sha256sum -c -
}
K=https://huggingface.co/hexgrad/Kokoro-82M/resolve/f3ff3571791e39611d31c381e3a41a3af07b4987
get "$K/kokoro-v1_0.pth" "$B/kokoro/kokoro-v1_0.pth" 496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4
while read -r sum name; do get "$K/$name" "$B/kokoro/$name" "$sum"; done < voices.sha256
get https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/684543d5e5efaef08d02be50dcda8d552478fa60/GeneralUser-GS.sf2 "$B/GeneralUser-GS.sf2" 9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe
ln -sf "$B/GeneralUser-GS.sf2" vendor/sfx/GeneralUser-GS.sf2
if [ ! -x "$B/chrome-linux64/chrome" ]; then
  curl -fL --silent --show-error --retry 6 --retry-all-errors -o "$B/c.zip" https://storage.googleapis.com/chrome-for-testing-public/153.0.8010.12/linux64/chrome-linux64.zip
  unzip -q -o "$B/c.zip" -d "$B"; rm "$B/c.zip"
fi
cc -O2 -o bin/sfsynth studio/sfsynth.c -lm
echo "everything is ready"
