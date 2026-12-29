# Contributing

Thank you for helping. You can improve this project without writing code, because knowing the campus is just as useful.

By taking part, you agree to the [code of conduct](CODE_OF_CONDUCT.md).

## Ways to help

- **Correct the campus.** Tell us what is wrong, missing or in the wrong place. Use the "Campus correction" [issue form](https://github.com/baduneev/thapathali-campus-passport/issues/new/choose).
- **Report a bug.** Use the "Bug report" form.
- **Test a device.** Firefox, Safari, phones and laptops with 8 GB of memory have not been tested enough.
- **Change the code, the model or the documentation.** Read on.

For anything larger than a small fix, open an issue first, so nobody does the same work twice.

## Privacy rules

This model shows a real place where people study and work. These rules apply to issues, pull requests and commits.

1. **No recordings and no private photos.** Don't attach or commit photos or video that show people, number plates, notices with names, or restrooms.
2. **Describe instead.** "The bench is left of the door, not right" is enough. A sketch or a marked screenshot of the game is even better.
3. **Reference photos stay on your computer.** Put them in `references/`, which Git ignores.
4. **Don't model people, number plates, security equipment or building interiors.**
5. **Use only material you may share.** Don't copy textures, models or map images from other sites.

`python tools/check_files.py` stops the most common mistakes, but it can't see what a picture shows. Please look yourself.

## Set up

Fork the repository on GitHub, then:

```sh
git clone https://github.com/YOUR-NAME/thapathali-campus-passport.git
cd thapathali-campus-passport
git remote add upstream https://github.com/baduneev/thapathali-campus-passport.git
python -m pip install -r requirements.txt
python build.py
node tools/serve.js
```

The [README](README.md#build-it-yourself) lists the versions you need.

## Make a change

1. Start from the latest version: `git switch main`, then `git pull upstream main`.
2. Make a branch named after the change: `git switch -c fix/library-bench`.
3. Change the code. These guides help:
   - [How it works](docs/ARCHITECTURE.md)
   - [Changing the model](docs/MODELLING.md)
4. Build again. After a change in `src/campus`, run `python build.py`. After a change in `src/game`, `python build.py game` is enough.
5. Look at the result in the browser, from a distance and up close.
6. Run the checks below.
7. Commit, push to your fork and open a pull request against `main`. Fill in the template and add before and after screenshots of the game if the picture changed.

Keep one change per pull request. A short commit message that starts with a verb works well, such as "Move the bench beside the Library door".

## Checks

| Command | What it checks | Needs |
|---|---|---|
| `npm test` | Private files, then walking: walls, steps, doors and every route | A finished build |
| `npm run test:walk` | The offline walk in a real browser | Chrome or Edge |
| `npm run test:game` | The whole game in a real browser | Chrome or Edge, and a graphics chip |

Set `CHROME` to the browser's path if it isn't found. The browser checks open several windows in the background, so close heavy programs first. GitHub runs the build and `npm test` on each pull request. Please run the browser checks yourself, because GitHub's computers have no graphics chip.

## Rules for the model

- **Openings are entrances only.** No one walks through a building.
- **Say what is a guess.** If you did not see something, call it an estimate in the comment or the pull request.
- **Keep it light.** The game should run on a laptop with 8 GB of memory and built-in graphics. Mention it if a change adds many triangles.
- **Match the style around you.** The project uses plain Python and JavaScript. Ask before adding a dependency.

## Review

The maintainer reviews every pull request, and may ask for a change or for a reason behind a detail. This is a student project run in spare time, so an answer can take a while. Contributions are published under the [MIT licence](LICENSE).
