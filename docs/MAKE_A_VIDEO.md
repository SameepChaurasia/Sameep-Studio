# Make a video

1. **Channel.** Run `studio list`. No fitting channel: `studio new-channel "Name"`, then set theme, currency, voice and end card in `channel.json` as the user likes.
2. **Script first.** Read `docs/GOOD_VIDEOS.md`. Research the facts and note the sources. Write the lines, read them for the ear, and name the one idea to remember. Speaking takes about 2.4 words per second: 40 seconds are about 95 words. For anything longer than two minutes, or when the user wants to decide, show the script and wait for a yes.
3. **Folder.** `studio new <channel> "Title"`, with `--long` for widescreen.
4. **Pictures.** For each line choose the scene that shows what the line says (`GALLERY.md`). Not the same kind twice in a row, and an opener that the last videos of the channel did not use (`finished.csv`). Own photos and clips go into `media/`.
5. **Sheet.** Fill `scenes.json` as described in `docs/SCENE_SHEET.md`. Replace the times of the example by `@words`. Fill `main_picture` and `facts`.
6. **Check.** `studio check <video>`. Look at `renders/match_sheet.jpg` yourself: does every picture show what is said under it? Fix all points; do not use `--anyway` for a point that is a real fault.
7. **Make.** `studio make <video>` (`--fast` for a preview). It makes the voice, checks again, renders and mixes. Interrupted? Run it again, finished pieces are kept.
8. **Look.** Open `renders/final_sheet.jpg`. Then tell the user where the file is, how long it is, and what you are not sure about (facts, licences, a scene that is a compromise).

Publishing texts and thumbnails, if the user wants them: `studio publish-kit` and `studio thumbnail` print their format when started without a file.
