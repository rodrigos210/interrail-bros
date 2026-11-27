#!/bin/bash
# Run ON THE MAC from anywhere:  bash handheld/deploy.sh
# Copies the game to the Pi (only changed files), skipping git/art-source files.
set -e
cd "$(dirname "$0")/.."
PI="${PI:-borges@pizero2w-borges.local}"
rsync -av --delete \
  --exclude .git --exclude '__pycache__' --exclude '*.pxo' --exclude '*.zip' \
  --exclude 'files/' --exclude '.DS_Store' \
  ./ "$PI:~/interrail_bros/"
echo
echo "Copied. On the Pi run:"
echo "  cd ~/interrail_bros && sudo python3 main.py hh      (options: python3 main.py help)"
