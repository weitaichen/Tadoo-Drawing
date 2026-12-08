# Tadoo Drawing · Doodle Magic Show

<p align="center">
  <img src="media/demo.gif" width="640" alt="A doodle of a bunny turns into a cute character, gets coloured in, then stars in a 20-second traffic-safety show">
</p>

A web app for young children. A child draws anything, the drawing turns into a cute character, the child colours it in, and the character then stars in a 20-second animated safety lesson. The whole app is one HTML file that runs in the browser.

![The four steps: draw, transform, colour, watch](media/flow.png)

## Features

- **Draw freely.** Nine pen colours, a paint bucket for the child's own drawing, undo and a demo. The drawing can be saved as a PNG.
- **Magic transform.** The doodle is matched to one of 35 characters by a built-in shape matcher (inside Claude it can also ask Claude to look at the drawing). The child can also skip the transform and let their own drawing act in the show.
- **Colour in.** Crayons, patterns (rainbow, dots, stripes, sparkles), a brush and an eraser. The light-and-shade of the original artwork is kept under the child's colour. The coloured character can be saved as a PNG.
- **20-second shows.** Eight topics: traffic, hand-washing, teeth, strangers, internet, eyes (3010), body safety and water safety. Each has narration, subtitles and generated music, and can be downloaded as a video.
- **Names that fit the drawing.** Round doodles get soft names (Mochi, Bolita), spiky ones get crisp names (Sparky, Estrellita), and the colours the child used become names too (Berry Bunny). A dice button suggests another; a name the child types is never overwritten.
- **Eight languages.** English, Traditional Chinese, Japanese, Korean, Vietnamese, Indonesian, Thai and Spanish, for the interface, subtitles and narration.
- **Easy on the eyes.** Dark text on warm light paper, low-saturation colours, no flashing and no high-contrast stripes, a warmer evening mode, and a 30-10 break reminder.

## Run it

Open `index.html` in a recent browser, or serve the folder:

```bash
python3 -m http.server 8000
# then open http://localhost:8000
```

There is no build step and nothing to install. Fonts load from Google Fonts when online.

The app starts in English. If the browser is set to Japanese, Korean, Vietnamese, Indonesian, Thai or Spanish, it starts in that language instead. Children can switch languages at any time from the globe menu or in Settings, and the app remembers the choice.

When the page runs as a Claude artifact, three extras switch on: Claude can read the drawing, narration can use Claude's voice, and downloads save directly. Anywhere else the app uses its own shape matcher and the device's text-to-speech, and saving opens a preview you can long-press or right-click to keep.

## Media

**35 characters**, all free to use (see Credits):

![All 35 characters in their original colours](media/characters.png)

**Eight safety topics:**

![One scene from each of the eight topics](media/scenes.png)

**Eight languages**, same scene:

![The hand-washing scene in eight languages](media/languages.png)

**On a phone** and in the **evening warm mode**:

<p>
  <img src="media/phone.png" width="560" alt="Drawing, colouring and the show on a phone">
  <img src="media/night-mode.png" width="400" alt="The colouring page in the warmer evening mode">
</p>

A sample show exported by the app: [`media/sample-show.mp4`](media/sample-show.mp4) (20 seconds; music and subtitles are included, narration is not recorded).
`media/social-preview.png` is sized for GitHub's social preview (Settings → General → Social preview).

## Project layout

| Path | What it is |
|---|---|
| `index.html` | The whole app: HTML, CSS and JavaScript, with the character data and translations embedded |
| `media/` | Screenshots, GIF, sample video and social preview |
| `tools/` | Scripts that turn Kenney's vector art into character data, and the media generator |
| `tests/` | Playwright checks for the main flows |

## How the characters are made

The characters come from Kenney's CC0 vector packs. A Python pipeline splits the animal sheet into 30 heads and reads the 5 people from their idle pose. It then groups shapes of the same colour family into regions a child can fill, and records each shape's shade so the child's colour keeps the original light-and-shade. Eyes, pupils and small details stay as they are. Animal bodies are the app's own simple shapes.

```bash
bash tools/fetch_kenney.sh      # download the source SVGs into tools/src/
python3 tools/build.py          # writes tools/out/kch.json
python3 tools/embed_kch.py      # puts it into index.html
```

Rebuilding from the original files gives exactly the data that ships in `index.html`.

## Tests and media

```bash
pip install playwright pillow
playwright install chromium
python3 tests/smoke.py          # loads the app, checks for errors, renders the character gallery
python3 tests/flow.py desk      # draw → transform → colour → show (also: phone)
python3 tests/features.py       # free drawing, paint bucket, downloads, languages, eye care, break reminder
python3 tests/names.py          # name ideas for round, spiky and coloured drawings
python3 tests/rank.py           # shape matcher on sample doodles
python3 tests/recording.py      # records a full show and checks the download button
python3 tools/make_media.py     # regenerates everything in media/ (needs ffmpeg)
```

Set `CHROME_PATH` to use an installed Chrome instead of Playwright's Chromium. Screenshots go to `tests/shots/`. `tools/make_media.py` loads the app's fonts from Google Fonts, or from `tools/fonts/` if you put them there for offline, repeatable builds (see the note at the top of the script).

## Design notes

**Colours.** The palette follows research on reading comfort and children's sleep:
- Dark text on a light background reads better than the reverse (Piepenbrock et al., 2013; Buchner et al., 2009).
- Large, strong colour differences and high-contrast stripes are linked to visual discomfort (Penacchio et al., 2021; Juricevic et al., 2010).
- Children's melatonin is suppressed by evening light about twice as much as adults', and bluer light suppresses it more (Higuchi et al., 2014; Lee et al., 2018). This is why the evening mode is warmer and dimmer.
- A Cochrane review found blue-light filtering lenses may not reduce short-term eye strain (Singh et al., 2023), so the app doesn't claim to protect eyes. It reminds children to take breaks and play outside instead (Taiwan Health Promotion Administration's 3010 and 120 advice).

**Names.**
- Toddlers already match round shapes with sounds like "bouba" and spiky shapes with "kiki" (Maurer et al., 2006; Spector & Maurer, 2013), and the effect holds across 25 languages (Ćwiek et al., 2022).
- Doubled syllables and diminutives are what young children learn most easily (Ota & Skarabela, 2016; Ota et al., 2018; Kempe et al., 2007).
- Heavier sounds suit bigger characters (Kawahara et al., 2018).
- Names of famous characters are never suggested.

### References

- Buchner, A., Mayr, S., & Brandt, M. (2009). The advantage of positive text-background polarity is due to high display luminance. *Ergonomics, 52*.
- Ćwiek, A., et al. (2022). The bouba/kiki effect is robust across cultures and writing systems. *Phil. Trans. R. Soc. B, 377*, 20200390. https://doi.org/10.1098/rstb.2020.0390
- Higuchi, S., et al. (2014). Influence of light at night on melatonin suppression in children. *J Clin Endocrinol Metab, 99*(9), 3298–3303. https://doi.org/10.1210/jc.2014-1629
- Juricevic, I., Land, L., Wilkins, A., & Webster, M. A. (2010). Visual discomfort and natural image statistics. *Perception, 39*(7), 884–899.
- Kawahara, S., Noto, A., & Kumagai, G. (2018). Sound symbolic patterns in Pokémon names. *Phonetica, 75*(3), 219–244.
- Kempe, V., Brooks, P. J., Gillis, S., & Samson, G. (2007). Diminutives facilitate word segmentation in natural speech: Cross-linguistic evidence. *Memory & Cognition, 35*(4), 762–773.
- Lee, S.-i., et al. (2018). Melatonin suppression and sleepiness in children exposed to blue-enriched white LED lighting at night. *Physiological Reports, 6*(24), e13942. https://doi.org/10.14814/phy2.13942
- Maurer, D., Pathman, T., & Mondloch, C. J. (2006). The shape of boubas: Sound–shape correspondences in toddlers and adults. *Developmental Science, 9*(3), 316–322.
- Ota, M., & Skarabela, B. (2016). Reduplicated words are easier to learn. *Language Learning and Development*. https://doi.org/10.1080/15475441.2016.1165100
- Ota, M., Davies-Jenkins, N., & Skarabela, B. (2018). Why choo-choo is better than train: The role of register-specific words in early vocabulary growth. *Cognitive Science, 42*(6), 1974–1999.
- Penacchio, O., Haigh, S. M., Ross, X., Ferguson, R., & Wilkins, A. J. (2021). Visual discomfort and variations in chromaticity in art and nature. *Frontiers in Neuroscience, 15*, 711064. https://doi.org/10.3389/fnins.2021.711064
- Piepenbrock, C., Mayr, S., Mund, I., & Buchner, A. (2013). Positive display polarity is advantageous for both younger and older adults. *Ergonomics*. https://doi.org/10.1080/00140139.2013.790485
- Singh, S., et al. (2023). Blue-light filtering spectacle lenses for visual performance, sleep, and macular health in adults. *Cochrane Database of Systematic Reviews*, CD013244.
- Spector, F., & Maurer, D. (2013). Early sound symbolism for vowel sounds. *i-Perception, 4*(4), 239–241.

## Credits and licence

- **App code and original artwork** (animal bodies, scenes, props, music): Apache License 2.0, see [`LICENSE`](LICENSE).
- **Characters:** [Kenney](https://kenney.nl) "Animal Pack Redux" and "Toon Characters 1", released under CC0 1.0. Credit is not required, but thank you, Kenney.
- **Fonts** (loaded from Google Fonts, not included here): Huninn, Nunito, Jua and Mali (SIL Open Font License 1.1); Kosugi Maru (Apache License 2.0).
- **Translations:** the app's text was first written in Traditional Chinese, which is also the key for every string in `index.html`. The other languages, English included, were drafted with AI. Native-speaker review is welcome.
- A child's own drawing belongs to the child who drew it.
