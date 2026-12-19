# Terminal cat

[The profile](https://github.com/xzycd) opens [the clock](https://xzycd.github.io/xzycd/). The README shows the time of the last successful render. The clock uses Vilnius local time, including daylight saving. Tap the cat for a heart. GitHub owns the filename above the README.

Keep the ivory tabby and rose petals on pure black. The handle drops in by rows, like the code portrait at 1 to 5 seconds in the local reference `../references/ScreenRecording_12-18-2026 04-55-38_1.mov`. The original comp is `../cat-concept.png`. Keep each project to one line of copy and make the entire row a link.

## Rendering

[desk.py](desk.py) lays out the artwork from [art/desk.webp](art/desk.webp) in two sizes. The time, count and project rows come from the renderer. [motion.css](motion.css) controls the animation. [index.html](index.html) runs the clock and handles taps.

```sh
curl -fsSL https://github.com/users/xzycd/contributions -o calendar.html
python3 desk.py calendar.html
python3 -m http.server --directory public 8000
```

GitHub Actions checks the public calendar at minutes 17 and 47 each hour and on pushes to main. The total matches the profile's past year. Each bar represents one of the last 28 days, newest on the right. A failed check leaves the previous deployment in place. GitHub may delay runs or cache images. If scheduling stops after 60 days of inactivity, re-enable Terminal cat under Actions and run it manually.

Check both layouts at 340 and 825 px, including reduced motion. Test the links, the clock and the cat. Night Bloom is preserved at [8cda354](https://github.com/xzycd/xzycd/tree/8cda354). The [eye](https://github.com/xzycd/xzycd/tree/backup/iris) stays a backup.
