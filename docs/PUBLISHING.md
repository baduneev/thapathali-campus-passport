# Publishing the game

These notes are for maintainers. The game is a folder of static files, so any static web host works. The published copy is on Vercel, and `src/game/vercel.json` sets its headers there. Merging a pull request does not publish anything.

1. Build: `python build.py`.
2. If the build prints "No visibility survey for this model yet", make the lists with the key it shows, then build the game again:

   ```sh
   node tools/survey.js KEY
   python build.py game
   node tools/seen_check.js KEY
   python build.py game
   ```

   The survey takes a few minutes. `seen_check.js` compares random views with a full drawing, and marks squares where the lists missed something. Repeat it with other seeds, such as `node tools/seen_check.js KEY 8`, until it finds nothing new. Then delete the lists of the old model from `assets/visibility` and commit the new ones.
3. Run every check: `npm test`, `npm run test:walk` and `npm run test:game`.
4. Measure the speed on a quiet computer: `node tools/perf.js`. The results go to `build/perf`. Name the computer when you quote a number.
5. Look through `dist/campus-passport`. It must hold nothing but the game.
6. Upload that folder, and only that folder.
7. Check the live copy: `node tests/game.test.js https://YOUR-ADDRESS/`.

Build the published copy on Windows if you want exactly the same letters on the signs. [How it works](ARCHITECTURE.md#visibility-lists) explains why.
