# art/ — assets drawn for the 240x160 canvas (16px tiles)

Put redrawn assets here with the same sub-path they had under `visuals/`
(`ui/lives.png` goes to `art/ui/lives.png`). The game uses these as-is; any asset
missing here is taken from `visuals/` and shrunk x0.4 as a placeholder.

Target sizes:
- tiles: 16x16
- player frames: 16x32, file names idle1, walk1, walk2, jump1, fall1, land1, crouch1 (hitbox is 10x28, feet at the bottom centre)
- revisor: ~16x28, sleep monster: ~16x16
- train: ~48-64 x 32
- backgrounds: 160px tall
- map / title screens: 240x160
- hearts: 8x8
