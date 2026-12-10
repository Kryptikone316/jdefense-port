JDEFENSE  -  for the Datafrog SF3500
====================================

A tower defense game: stop the enemies reaching your castle. Each one that gets through costs a
citizen. Kills pay money; spend it on towers and on upgrades (speed, range, power, five levels
each). Selling returns half. The game is endless. This is jDefense 0.3 Beta by Aaron Fan and Kurt
Nelson (GPL v2), a Java game rebuilt as a native program for the SF3500. The rules, numbers, maps
and artwork are the original's; the enemy routes are a port of the original's own path code.

CONTROLS
--------
  D-pad        move the cursor (hold to run)
  A            build the chosen tower on open ground; on a tower, open its upgrade panel
  L1 / R1      choose tower type 1-4
  L2 / R2      jump to the previous / next tower
  SELECT       (tap) jump between portals and castles
  X            send the next wave now
  Y            game speed x1 / x2 / x3
  START        pause menu (resume, send wave, speed, how to play, main menu, quit)
  SELECT + START   leave jDefense from anywhere, back to the front-end

In a tower's panel: Up/Down choose Speed, Range, Power or Sell, A buys (Sell asks twice), B goes back.
A ring shows the range; a dashed ring shows the planned tower's range, or the next range level.

TITLE SCREEN
------------
  Start Game   play the chosen map with the chosen skin
  Category     Original, Small and Fast, Mid-size, Grand, Novelty (Left/Right)
  Map          the maps in that category (Left/Right); a thumbnail shows the layout
  Skin         Space, Classic, Arcade, Bedtime, Double-Wide, Dust Bunnies, Medieval, Nuts & Feathers,
               Salt & Savanna, Treefrog
  High scores  the best wave per map, grouped by category; X resets a map, Y resets all (press twice)
  How to play, Quit

Your choices and best waves are kept in native-options.cfg in the port folder. Balance numbers are the
original's, in game.config. Put your own .map files in maps/ (they appear under "Custom") and your own
skin folders in skins/.

Eleven maps: the three originals plus Sprint, Gauntlet (brutal), Serpentine, Crossroads, ForkLake,
Labyrinth, GrandCentral and Ribbit (the road traces a frog).
