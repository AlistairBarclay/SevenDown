# Seven Down puzzles

The daily puzzle files for the Seven Down crossword app.

- `puzzles/` holds one file per day, named `YYYY-MM-DD.json` (for example `2027-01-15.json`).
- Each time something changes here, GitHub checks every puzzle and publishes them to
  `https://alistairbarclay.github.io/sevendown/puzzles/`, which is where the app looks.
- If a file has a mistake, nothing is published and the last good copy stays live.
  The Actions tab shows a red cross and says which file and what's wrong.

## Add a puzzle

1. In the grid maker, set the day, then Save. You get a file like `2027-01-15.json`.
2. Here on GitHub, open the `puzzles` folder, then Add file > Upload files.
3. Drag the file in and press Commit changes.
4. In a minute or two the Actions tab shows a green tick. The puzzle is live.

To fix a puzzle, upload a corrected file with the same name, or open it here and use the pencil.

The date in the file name is the one that counts. If the `id` inside says another day,
the published copy is corrected to match the name.

## Move a puzzle to another day

Open the file, press the pencil, change the name (for example to `2027-01-20.json`) and commit.

## Good to know

- The app shows the file for the phone's own date, so a new puzzle appears at local midnight.
- With no file for a day, players get one of the grids built into the app.
- The repository is public, so anyone who goes looking can read future puzzles.
- `index.json` on the site lists every published puzzle, ready for an archive later.
- Extra fields in a puzzle file (an `author`, say) are ignored by today's app, so they're safe to add.
