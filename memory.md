# xzycd

[The profile](https://github.com/xzycd) opens [the interactive scene](https://xzycd.github.io/xzycd/). GitHub owns the filename above the README.

## Switch themes

[Oni](https://xzycd.github.io/xzycd/#oni) is what the page shows when the address names no theme. Keep A’s original 736 px JPEG intact. The three `art/oni-*.jpg` files are lossless cuts of it, one for each desktop slice, because GitHub’s image proxy sends SVG uncompressed. [oni.py](oni.py) burns it into view in about three seconds, holds it for five, then burns it away in a 12-second loop. The fire runs from char to deep red, accent red and cream, with no orange. The handle is heavy blackletter, the yearly count is cut out of a red seal, and a flowering branch from [branch.py](branch.py) carries one large blossom for each project. GitHub needs three horizontal slices for separate links. The desktop preview uses one scene with link overlays. Tap to replay and stamp the seal. Keep the two links lowercase and bare. The bio lives on GitHub. Keep the clock and chart off Oni. GitHub blocks force pushes and deletion on main. A second rule keeps every `backup/` tag from being moved or deleted. Keep normal pushes available to the theme workflow.

[Moth](https://xzycd.github.io/xzycd/#moth) is a death's-head moth drawn from the year itself. Each wing patch is one day, with weekdays running between the veins. The older half fills the hindwings and the recent half runs out to the wingtips. Four tones show the count, and orange marks 15 or more. Keep empty days dark but visible so the shape holds in a quiet year. The forewings and hindwings hinge separately and the antennae move on their own. One dark line sweeps each wing instead of a loop per week, which cut idle browser work by two thirds. On the page, point at a patch or use the arrow keys to read that day, and click to keep it with a link to that day on GitHub. The build writes the patches to `moth/days.json`. Draw anything extra beside the `<use>` copies, never inside `<defs>`, or every wing animation restarts. The source is [moth.py](moth.py).

[Skeleton](https://xzycd.github.io/xzycd/#skeleton) is a key cut from the last year, held in a skull's teeth. Each notch is one week, or two on phones, and its height is that week's count. The pins follow the key's real outline as it slides in, and every split meets the shear line only once it is home. The entry plays once, because a hundred resting animations cost four times what Moth does. The skull was generated in Dreamina as a lit relief and a depth map, [art/skull.webp](art/skull.webp) and [art/skull-depth.webp](art/skull-depth.webp). [art/engrave.py](art/engrave.py) rules lines across it that bend with the depth and swell with the light, and needs Pillow and NumPy. The lock carries the current year in Lithuania, and fireworks go off through January only. The source is [skeleton.py](skeleton.py). Blue is its only accent.

[Source](https://xzycd.github.io/xzycd/#source) is A's GitHub profile picture typed in code, in the photo's own film tones. A asked for a calm, designer look: no green, no lettering made of code, nothing decorative on the figure. The picture is an editor page: readable lines of code around the figure, which turn into fine rows across it. A cursor writes it line by line, letter by letter at first, and then everything stops. A wants that to read as code being written and the letters to stay sharp, so do not shrink the readable lines or lower the WebP quality to save bytes. [art/portrait.py](art/portrait.py) needs Pillow and NumPy. It lights rows of this repo's Python with [art/self.webp](art/self.webp), a cutout of the picture, and bakes the page into `art/source-*.webp`. The readable lines are its own `light` function, and source.py times the cursor from the same text, so bake again after editing that function. Keep face, body and clothes as in the photo; only light and tone may change. The strands in the darkest hair are drawn in, because the photo has none. When the profile picture changes, cut out the new one and run the script. The source is [source.py](source.py).

[Spiral](https://xzycd.github.io/xzycd/#spiral) is the same picture engraved as a single line that winds out from the face and swells with the light, after Claude Mellan's engraving of 1649. [art/spiral-cut.py](art/spiral-cut.py) winds the line and [spiral.py](spiral.py) draws it. Its lettering comes from `engrave` in pen.py, which Source shares. Gold is its only accent.

iPhone Safari redraws a whole SVG on every frame of any animation, even a blinking cursor. The first Source had 140 animated rows of live text under a mask and froze the profile for six seconds. So keep text, masks, clips, filters and blend modes out of anything that moves, move a few black covers over a baked picture instead, and let every animation end. Chromium hides this cost, so measure in Safari on a simulator. Skeleton still keeps Safari busy at rest (about 720 ms of work a second on 1 January 2027), and Oni, Moth and Sakura have not been measured there.

[Sakura](https://xzycd.github.io/xzycd/#sakura) is the painted tabby on its computer, with a joined-up handle and petals that settle on the letters. [sakura.py](sakura.py) moves the ear, tail, eyelids and screen as separate pieces of [art/sakura.webp](art/sakura.webp). After a change to `art/desk.webp`, run `python3 art/cut.py` with Pillow installed and paste the table it prints into `sakura.py`. Tap the cat to make it purr.

Source is live. Leave it unless A asks to switch. The switcher also offers an opt-in seasonal profile. Each build uses Oni in January–March and October–December, Sakura in April–June and Source in July–September. It only changes the seasonal URLs.

[Studio](https://xzycd.github.io/xzycd/studio.html) edits previews locally, exports animated SVG or still PNG, and replays daily contribution counts. Each build fetches every year since 2021 from GitHub, and the rolling year wins where they overlap. Studio settings never update the README.

Run `node tests/art.cjs /path/to/chromium` after rendering and `node tests/studio.cjs /path/to/chromium http://127.0.0.1:8000/` while serving the output. Both need playwright-core for tests only.

The links under the projects change the preview for that visitor.

To switch the public profile, open [the switcher](https://xzycd.github.io/xzycd/switch.html), tap a theme and submit the issue GitHub opens. The workflow acts only on issues opened by xzycd, then closes them. Without the page, open [Change profile theme](https://github.com/xzycd/xzycd/actions/workflows/theme.yml), choose **Run workflow** on `main`, pick a theme and run it. The choice persists in the README links. Only collaborators with write access can run it by hand. [theme.py](theme.py) adds a version to each image address, taken from the art and the top-level Python files, because phones keep an image as long as its address stays the same. After changing any art, run `python3 theme.py` with the live theme once the new art has deployed, and push the README.

Keep every scene on pure black. Keep each project to one line of copy and make the entire row a link. `../cat-concept.png` and `../oni-concept.png` are the comps the first versions followed, and the recording at `../references/ScreenRecording_12-18-2026 04-55-38_1.mov` inspired their entrance. The current art has moved on from all three.

## Rendering

[desk.py](desk.py) reads the calendar and writes both sizes of all six themes. Each theme has its own file with a `render` function. The names and headline lettering come from [pen.py](pen.py), which draws one set of skeletons with a broad nib, so a new voice is a new `Nib` and never a font file. Source alone also sets small text in the reader's own monospaced font, and its picture is baked in Menlo. [index.html](index.html) handles taps and previews.

```sh
curl -fsSL https://github.com/users/xzycd/contributions -o calendar.html
for y in $(seq 2021 $(date +%Y)); do curl -fsSL "https://github.com/users/xzycd/contributions?from=$y-01-01&to=$y-12-31" -o year-$y.html; done
python3 desk.py calendar.html year-*.html
python3 -m http.server --directory public 8000
```

GitHub Actions asks for the public calendar at minutes 17 and 47 each hour and on pushes to main. GitHub drops most of those runs. In December 2026 it ran 3 to 6 times a day with gaps up to 11 hours, so run Terminal cat by hand when the count has to be current. All six themes use the public annual total. A failed check leaves the previous deployment in place. GitHub may delay runs or cache images. If scheduling stops after 60 days of inactivity, re-enable Terminal cat under Actions and run it manually.

Check both layouts at 340 and 825 px, including reduced motion. Test the links and a tap on each theme. Night Bloom is preserved at [8cda354](https://github.com/xzycd/xzycd/tree/8cda354). The [eye](https://github.com/xzycd/xzycd/tree/backup/iris) stays a backup, as a tag, and `backup/2027-01-01` holds the first code portrait with its links to real lines.
