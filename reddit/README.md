# Doodle Magic Show (Tadoo Drawing) for Reddit

**Doodle Magic Show** turns a Reddit post into a small drawing app. You draw anything with a finger or mouse, and the drawing turns into a cute character. You color it in with crayons and patterns, and the character then stars in a 20-second animated show about everyday safety: crossing the road, washing hands, brushing teeth, staying safe with strangers, staying safe online, resting your eyes, body safety and water safety. Every show has subtitles, music and spoken narration (where the device has a voice for the language), and the app works in eight languages: English, Traditional Chinese, Japanese, Korean, Vietnamese, Indonesian, Thai and Spanish.

**Status: private test build.** This version is for testing in a small test community. It has not been submitted for Reddit app review and is not listed in the App Directory. Reddit requires redditors to be 13 or older and does not allow apps aimed at younger children, so the audience for a public version still has to be decided before it is published.

**What it does with data:** nothing leaves the device. Drawings, names and settings stay in the browser of the person using the app. The app's server only creates posts. It stores no user data and makes no requests to other websites. There is no AI in the Reddit version: the drawing is matched to a character by the app's own shape matcher.

## How to use it

1. Open a Doodle Magic Show post and tap **Start drawing**. The app opens full screen.
2. **Draw** on the paper. **Demo** draws an example; **Play my drawing** skips the transformation and lets your own drawing star in the show.
3. Tap **Magic!** The drawing becomes one of 35 characters. Change the name with the dice button, or pick another character with **Change**.
4. **Color** each part with the crayons, the brush, the eraser or a pattern.
5. Tap **Done! Watch the show**. Pick another topic under the show, or go back to coloring.
6. The **globe** button changes the language. The **gear** button opens Settings: eye-friendly colors (warmer at night), a 30-10 break reminder, narration, music and auto-play.

Settings are kept in the browser. They reset when a new version of the app is installed, because Reddit gives each version a new web address.

## For moderators: add the app and create a post

- Installing the app in a community creates one Doodle Magic Show post automatically.
- To add another post, open the community menu and choose **[Tadoo] New drawing post** (moderators only).
- There is nothing to configure.

## For the developer: build, test and upload

Requires Node.js 24 or newer. Run these in this `reddit/` folder.

```bash
npm install          # Devvit CLI, esbuild and the bundled fonts
npm run login        # sign in to Devvit with your Reddit account (opens a browser)
npm run upload       # build and upload a private version; Reddit creates a private test community for you
npm run playtest     # optional: install on the test community and update it as you save changes
```

- `npm run build` (or `node scripts/build.mjs`) builds `dist/` on its own. `upload` and `playtest` run it for you.
- The app itself is the project's `../index.html`. The build copies it to `dist/client/game.html`, marks it as running on Reddit (which turns AI off), replaces the Google Fonts links with the bundled font files, and moves its script into `game.js`, because pages on Reddit may not load anything from other websites.
- `npm run upload` keeps the app private and visible only to you. Do not run `devvit publish` until the audience question above is settled and the app meets the [Devvit Rules](https://developers.reddit.com/docs/devvit_rules).
- If Reddit says the name `tadoo-drawing` is taken, change `name` in `devvit.json` (3 to 20 lowercase letters, numbers or hyphens).
- To check the build locally without Reddit, run `python tests/reddit.py` from the project root. It serves `dist/client` under a strict security policy and plays through the app.

## Fetch domains

None. The app makes no requests to other websites (`permissions.http.enable` is `false` in `devvit.json`).

## Credits and licence

- App code and original artwork: Apache License 2.0 (see `../LICENSE`).
- Characters: [Kenney](https://kenney.nl) "Animal Pack Redux" and "Toon Characters 1", CC0 1.0.
- Fonts bundled from Fontsource: Huninn, Nunito, Jua and Mali (SIL Open Font License 1.1) and Kosugi Maru (Apache License 2.0). Their licence files are copied next to the fonts in `dist/client/fonts/`.
