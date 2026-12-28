# ojowy.com


- `docs/`: the finished website. To preview it, open `docs/index.html`.
- `content/`: the text and images. **Edit here.**
- `design/`: colours, layout and icons.
- `build.py`: turns `content` + `design` into `docs`.

Don't edit `docs` by hand: it is rewritten on every build.

## Making a change

1. Edit or add files in `content`.
2. Run `python build.py` (needs Python 3, nothing else).
3. Open `docs/index.html` and check the result.

### Add an object to Curios or Crafts
Create a folder such as `content/07-curios/00-blue-teapot/`. The number sets the order: lowest comes first.
Put in it:
- `01.jpg`, `02.jpg`...: the photos (the originals are 860 x 550)
- `00-video.mp4`: a video, if there is one. It shows in file name order with the photos
- `thumb.jpg`: a square thumbnail (optional; the first photo is used if there isn't one)
- `info.txt`: the caption. Lines starting with `# ` are titles:

      # 茶壶
      陶土·上海·2026

      # Teapot
      Clay·Shanghai·2026

### Add a project
Same idea, e.g. `content/01-branding/07-new-client/`, with `01.jpg`, `02.jpg`... and an `info.txt` whose first line is `# Project name`.
The folder name without its number becomes the page address: `/branding/new-client/`.
To put a line of text under an image, add a text file with the same name (`01.txt` for `01.jpg`).

### Add a photo
Put it in `content/06-weltanschauung/`, about 1000 pixels wide. File names set the order.
For faster loading, put a smaller copy with the same name in the `thumbs` folder.
Animated GIFs and MP4 videos work too. A video must have a still picture with the same name in `thumbs` (`21-waves.jpg` for `21-waves.mp4`).

### Text on the About page, email and footer
`content/about.txt` and `content/settings.txt`.
