
# Notice

This is an unofficial port of **jDefense** 0.3 Beta to the Data Frog SF3500 (TreeFrogUI). It is not
affiliated with or endorsed by the jDefense authors.

* jDefense is free software under the GNU General Public License, version 2
  (`licenses/COPYING-GPL-2.txt`). Original authors: Aaron Fan (programming) and Kurt Nelson (graphics)
  (`licenses/CREDITS.txt`). Project page: https://sourceforge.net/projects/jdefense/
* The maps `default`, `LargeMap` and `SplitsAndManyEnds`, the skins `space` and `classic` and
  `game.config` are the original's files, unchanged; the rules and every number come from them. The
  user interface is rewritten for the handheld in C with SDL2 (the original is a Java Swing program
  that needs a mouse), and the path graph the enemies walk is a C port of the original's `findPath`.
  This port is therefore under the same licence, GPL-2.0. The complete source, with the scripts that
  build it and the ones that draw the extra maps and skins, is in the submodule
  (https://github.com/Kryptikone316/jdefense-port); the original source is in its `Installer/` folder.
* The eight extra maps and eight extra skins (Medieval, Treefrog, Arcade, Salt & Savanna, Nuts &
  Feathers, Double-Wide, Bedtime, Dust Bunnies) were made for this port and are drawn by scripts in the
  source repository, under the same licence, with one exception: the Treefrog skin's title picture,
  `skins/treefrog/loadScreen.png`, contains the TreeFrogUI logo, so that one picture as a whole is
  CC BY-NC-SA 4.0 and not GPL (`licenses/TreeFrogUI-logo.txt`). The rest of the skin is GPL. Deleting that one
  file removes it. The characters in the skins (including the Arcade skin's robot, rocket, joystick, trophy,
  bugs and glitch sprites) were invented for this port.
* The display and pad glue is derived from TreeFrogUI's pico286 SF3000 patch.
* Text is set in DejaVu Sans and DejaVu Sans Bold (`fonts/`, `licenses/DejaVu-fonts-LICENSE.txt`).
* The box art was supplied by the port author and is used only to identify the game.
* SDL2, SDL2_image and SDL2_ttf are used from the device (zlib licence) and are not bundled.
* This software is provided as-is, without warranty of any kind. Use at your own risk.
