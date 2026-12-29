# xzycd

[The profile](https://github.com/xzycd) opens [the interactive scene](https://xzycd.github.io/xzycd/). GitHub owns the filename above the README.

## Switch themes

[Oni](https://xzycd.github.io/xzycd/#oni) is the default. Keep A’s original 736 px JPEG intact. The three `art/oni-*.jpg` files are lossless cuts of it, one for each desktop slice, because GitHub’s image proxy sends SVG uncompressed. [oni.py](oni.py) builds it in 4.2 seconds, holds for five, then scatters it completely in a 12-second loop. Match the local mockup `../oni-concept.png` with a small terminal handle, red mask and flowering branch. GitHub needs three horizontal slices for separate links. The desktop preview uses one scene with link overlays. Tap to replay. Keep the two links lowercase and bare. Show the rolling annual contribution count under the handle. The bio lives on GitHub. Keep the clock and chart off Oni. GitHub blocks force pushes and deletion on main and backup/iris. Keep normal pushes available to the theme workflow.

[Moth](https://xzycd.github.io/xzycd/#moth) is a death's-head moth drawn from the year itself. Each wing patch is one day, with weekdays running between the veins. The older half fills the hindwings and the recent half runs out to the wingtips. Four tones show the count, and orange marks 15 or more. Keep empty days dark but visible so the shape holds in a quiet year. The source is [moth.py](moth.py).

[Runner](https://xzycd.github.io/xzycd/#runner) runs along a breakwater inspired by Klaipėda. Keep the sea dark, with cold moonlight and a hot orange scarf. [Sakura](https://xzycd.github.io/xzycd/#sakura) has a sleeping tabby and rose petals. Tap the cat to interact. The links under the projects change the preview for that visitor.

To switch the public profile, open [Change profile theme](https://github.com/xzycd/xzycd/actions/workflows/theme.yml), choose **Run workflow** on `main`, pick `oni`, `moth`, `runner` or `sakura` and run it. The choice persists in the README links. Only collaborators with write access can publish a change.

Keep both cat scenes on pure black. The handle drops in by rows, like the code portrait at 1 to 5 seconds in the local reference `../references/ScreenRecording_12-18-2026 04-55-38_1.mov`. The original comp is `../cat-concept.png`. Keep each project to one line of copy and make the entire row a link.

## Rendering

[desk.py](desk.py) renders both sizes of Sakura from [art/desk.webp](art/desk.webp) and Runner from [runner.py](runner.py) and [runner.css](runner.css). The count and project rows come from the renderer. [motion.css](motion.css) controls the animation. [index.html](index.html) handles taps and previews.

```sh
curl -fsSL https://github.com/users/xzycd/contributions -o calendar.html
python3 desk.py calendar.html
python3 -m http.server --directory public 8000
```

GitHub Actions asks for the public calendar at minutes 17 and 47 each hour and on pushes to main. GitHub drops most of those runs. In December 2026 it ran 3 to 6 times a day with gaps up to 11 hours, so run Terminal cat by hand when the count has to be current. All four themes use the public annual total. On the cat themes each bar represents one of the last 28 days, newest on the right. A failed check leaves the previous deployment in place. GitHub may delay runs or cache images. If scheduling stops after 60 days of inactivity, re-enable Terminal cat under Actions and run it manually.

Check both layouts at 340 and 825 px, including reduced motion. Test the links, both cats and the moth. Night Bloom is preserved at [8cda354](https://github.com/xzycd/xzycd/tree/8cda354). The [eye](https://github.com/xzycd/xzycd/tree/backup/iris) stays a backup.
