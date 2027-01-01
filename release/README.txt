CHRONO TRIGGER - ULTIMATE FOR SNES   (test version)
===================================================

Chrono Trigger (USA) on the SNES with the content of the Nintendo DS
version, laid out for one screen and the SNES pad.

AI DISCLOSURE
  What this project adds was written with AI under the maintainer's
  supervision: Codex, from OpenAI, up to v0.36, and Claude, from Anthropic,
  since then.

FILES
  Chrono Trigger - Ultimate.sfc
      the ROM (8 MB, ExHiROM, 128 KB of save memory). Every build has this
      name, so the emulator keeps finding your save: put the new file over
      the old one. The builds are listed at the end.
  Chrono Trigger - Ultimate.msu
  Chrono Trigger - Ultimate-1.pcm ... -10.pcm   (optional)
      the ten films and their sound (MSU-1). Keep them beside the ROM.
      Without them the game goes on where a film would start.
      They are large and handed out apart: ask the maintainer.

WHAT IS IN IT
  * The SNES game's own script and names for everything it had; the DS
    version's text and names for what the DS version added.
  * The Lost Sanctum (600 A.D. and 65,000,000 B.C.), opened by the story.
  * The Dimensional Vortex, open once a game is finished and in a New
    Game +, and Time's Eclipse behind it.
  * The Arena of the Ages, from the End of Time; after a finished game also
    from the file screen (Y).
  * Extras on the file screen (X) after a finished game. As on the DS an
    entry opens when you have met, heard, learned or found it.
  * The 13th ending, and a completion screen that counts finished games.
  * The DS version's staff roll after an ending (START ends it). The original
    game's own credits are there as ever.
  * The ten films. START skips the opening.
  Left out on purpose: the DS version's touch controls and wireless play.

PLAYING
  On Android or the Steam Deck: RetroArch with the core "Snes9x" (the one
  called "Snes9x - Current"; not Snes9x 2002, 2005 or 2010). The
  game was tested with it by script on a PC; nobody has reported yet how it
  runs on a phone or on the Deck.
  Films: put the .msu file and the ten .pcm files into the same folder as
  the ROM and change no name.
  Mesen: the menus, all new rooms, saving, fights and the opening film were
  tried there with older builds and looked the same. The story was played
  there by script on the ROM before build 9, the optional content on build
  10. Build 11 has not been played there.
  Other emulators and MSU-1 cartridges have not been tried: please say
  which one you use.

SOURCE AND CREDITS
  Chrono Trigger belongs to Square Enix. Up to v0.36 made with Codex, from
  OpenAI. What was added since then was built with Claude, from Anthropic,
  under the maintainer's supervision. What this project adds is under the
  PolyForm Noncommercial License 1.0.0; the game, its data and other
  people's work keep their own terms. Uses or learnt from: the disassembly
  by dscotton (CC0), asar, ndspy, MobiclipDecoder, DualRip, the ZX0 scheme
  by Einar Saukas; Snes9x, Mesen and DeSmuME for the tests.

PATCH
  Made for the original "Chrono Trigger (USA)", 4 MB without a header,
  CRC32 2D206BF7. The result has the CRC32 of the newest build below.

AFTER A NEW BUILD
  Load the game's own save (the save point or the map). Do not load a state
  the emulator kept with an older build: the room then runs half with the
  old and half with the new ROM, with wrong sentences or colours.

BUILDS (newest first; CRC32 of the ROM)
  11  D0C0E042  2027-01-01  IMPORTANT, equipment: in builds 1 to 10 some heroes did
                            not get their own things back on the Blackbird,
                            where Dalton takes them: Robo lost his helmet and
                            armor, Marle in front her armor, Lucca in front
                            helmet and armor, with Robo in front Frog could
                            get Ayla's. At Cyrus's grave Frog's accessory
                            vanished. Both repaired.
                            A save that has the damage already: give the hero
                            other equipment in the menu, that puts it right.
                            Lost things cannot be brought back; for a rare
                            one go back to an earlier save.
                            The cause is gone, too: the old rooms run the
                            SNES game's own scripts again, not the DS
                            version's, but for four rooms where the DS added
                            people or scenes. Back with them: some colours
                            and sounds, and half of what Atropos's ribbon
                            gives Robo.
                            World maps: the era's name stands where the SNES
                            game has it. Saves go on working.
  10  E7B48203  2027-01-01  IMPORTANT, the item bag: in builds 2 to 9 the scene
                            after the Ocean Palace, when Zeal falls, damaged
                            the bag: many items were lost, wrong ones came.
                            Repaired. Saves from before that scene are fine;
                            lost items cannot be brought back.
                            The script: what the SNES game had is in its own
                            words again, letter by letter, with its names of
                            items, techs, enemies and places. Only what the
                            DS version added has the DS's text and names.
                            New texts fill the window better.
                            World maps: after the main menu had been opened
                            a puff of smoke stood below every name.
                            Music: the DS version's four new songs play with
                            the DS's own instruments now, in its speed, with
                            chords, drums and swelling; before they were far
                            from it and one was nearly silent. The Arena and
                            the Extras have their songs.
                            Arena: the fights have the right sounds (before,
                            other sounds of the game played, and some moves
                            were silent), and the signal at the start.
                            Colours and light of 45 old scenes are the SNES
                            game's own again. Saves go on working.
   9  CF4706A2  2026-12-31  In the ruined dome of 2300 A.D. and on Death Peak
                            the picture ran off over the whole map, you did
                            not see your party any more, and a fight on Death
                            Peak went on out of sight: repaired. In 22 more
                            places the picture stood one or two rows off:
                            repaired too.
                            Extras: "Usable by" on the pages of things named
                            all seven heroes who can use a thing. As in the
                            DS version it names only those who have joined
                            you in the chosen file, so it tells nothing of
                            the story any more. Everything else is as in
                            build 8; saves go on working.
   8  36E4F7FF  2026-12-31  Extras: the large picture of the Dream Devourer
                            was not the DS version's (a red shell with a blue
                            figure); now it shows him as in the fight. 18
                            other large enemies have clearer pictures.
                            Extras: what is still closed is shown as ??? now,
                            as in the DS version; until build 7 it was passed
                            over, and the lists of films and songs told the
                            names of closed ones.
                            Inside, nearly everything lies at another place
                            of the ROM, since it is built from the two games
                            alone now. Saves of older builds go on working.
   7  042D0C4F  2026-12-30  IMPORTANT, wrong in all builds before:
                            - The Black Omen could not be entered; its door
                              led into the Dimensional Vortex. Now it can be
                              played to its end.
                            - Two endings stopped for good at "The End": 1
                              (Beyond Time, with Crono) and 3 (The Dream
                              Project). No film of the wedding, no completion,
                              no Vortex after them. Now a button leads on.
                            - Lucca's mother could not be saved: the machine
                              refused her name.
                            - On the title screen the C jumped for a moment
                              when it appeared.
                            - Opened chests and doors of the new areas showed
                              rubbish or nothing.
                            - The Lost Sanctum ended at the first ladder:
                              ten ways between its rooms could not be taken.
                              Its villagers, the camera of a scene there and
                              the names in nine messages are right now, too.
                            Menus: in the list of techs, stray letters stood at
                            the edge and some names were wrong after
                            scrolling; Robo and Ayla had somebody's weapon
                            written beside their face; long descriptions
                            touched the frame. The menu screens were compared
                            with the original's.
                            New equipment works as in the DS version now:
                            Spellslinger, Venus Bow, Regal Gown, Master's
                            Crown, Valor Crest, Dragon's Tear, Nu Arcana,
                            Elemental Aegis and Aresian Mirror were not
                            exact. A list of quests of our own that SELECT
                            opened in the bag is gone.
                            Six enemies of the original behave as in the DS
                            version, Heckran and Son of the Sun among them.
                            The Extras hold what the DS version's hold: a
                            Treasure Atlas (era, place, rooms with marks and
                            contents), all values of enemies, items and
                            techs, the DS's names. One page, Personal
                            Data, gathers the per cents which the DS
                            version shows above its lists.
                            They open entry by entry, as on the DS.
                            What you meet, hear and find is noted from this
                            build on; things from before count only where the
                            save still shows them (heroes, techs, the bag).
                            The DS version's staff roll runs after an ending.
                            Pictures: 1371 wrong pieces in 24 of the new
                            rooms are right now, so is the small crystal, and
                            a fight in the Vortex shows no black patch any
                            more. Five more rooms of the Vortex had
                            tiles of the wrong set, eight had no foam on their
                            water: every piece of 132 new rooms is now
                            compared with the running DS game, colours
                            too: the new areas have the DS version's own.
                            Ten techs of new enemies have the DS's look.
                            The song in three rooms of the Vortex begins as
                            on the DS, without heartbeats.
   6  33F33E4A  2026-12-28  Wrong pieces of the map appeared in seven rooms (the
                            rock that Frog splits, the kitchen of 600 A.D. and
                            others), and Ozzie's belts stood still. Texts:
                            signs like *sigh* were missing, centred lines stood
                            too far right, 75 windows held only the last words
                            of a sentence. The Epoch's time gauge names the
                            eras as the DS does.
   5  5C0E421F  2026-12-28  IMPORTANT: builds 1 to 4 stopped for good twice early
                            in the game: in the cathedral of 600 A.D. (the
                            organ did not open the hidden door) and in 2300
                            A.D. (the map on the big computer stayed black).
                            Both repaired, and two more map scenes later on
                            that would have done the same. Crono's short name
                            was missing in 76 texts (Ayla's above all). The
                            lines of 545 texts break more smoothly; signs and
                            tombstones are centred.
   4  4943C04B  2026-12-27  The heroes' statues in the Vortex are of stone, and
                            Magus's blow before the last fight has the sweep
                            of his scythe. After an ending: a message about
                            the Ending Log was missing, and the Dreamseeker is
                            named before the question about saving.
   3  020809A9  2026-12-27  IMPORTANT: builds 1 and 2 stopped for good in the
                            prison of the Tyrano Lair; repaired. The statues
                            of the heroes in the Vortex stand as they should.
                            Five texts that were too wide fit their windows.
   2  909E8C9D  2026-12-27  The last fight of the Dimensional Vortex: Schala is
                            there with her own pictures (a blue flower stood in
                            her place), and no "Reptite" in the enemy window.
                            The three Shades move as they should.
   1  DF0A589F  2026-12-27  First test copy: everything listed above. A game played
                            from start to end has not been tried yet; see
                            TESTING for what was checked and what is open.
