# theme-accent-adapt

A script that modifies KDE Plasma's Breeze color scheme (taken from Plasma 6.7.5) and GitHub syntax highlighting theme (taken from KWrite 26.08.1) to use different accent colors while maintaining reasonable perceptual lightness and foreground-background contrast.

Mainly there because the Plasma's built-in custom accent color feature does not please me a lot:

- Available colors are quite limited.
- Some accent colors appear too bright or too dark and cannot maintain reasonable contrast with the foreground text of the selected items or the normal unselected background color.
- Some colors just does not make the Dolphin icon appealing, also due to being too bright or too dark.
- Light and dark themes are forced to use the same and equally bright accent colors. In general, it is hard to find a color that does not appear too dark for light themes and meanwhile not too bright for dark themes.
- It's very fond of using black text on selected items when under light theme. I always want the selected foreground color to be white (or almost white) to ensure a "clean" feel.

👉 [Files and visualization of adapted color schemes](./output/)

![Color themes screenshot](./screenshots/colors.png)
![Syntax highlighting themes](./screenshots/highlighting.png)

## What the adaptation does

For KDE Plasma color scheme:

- Creates derived versions of the Plasma's Breeze color schemes that use other accent colors rather than the default light blue.
- Keeps the hue and saturation of the new accent color, while fixing its lightness, so the color will never appear too bright or too dark.
- Also recolors "active" text foreground colors according to the new accent color.
- Stays loyal to the color formulation of the Breeze theme.
- Hue-rotates the "link", "visited", "negative", "neutral", and "positive" functional colors together to ensure they are distinguishable.
- Ensures that the foreground color of selected items are always white (or for functional colors, brighter than the background).
- Ensures that foreground colors have good contrast with the normal-state background colors.
- Also recolors all the subtly blue-tinted grayish colors according to the new accent color, so the UI will have consistent tints derived from the chosen accent color and not leftovers of the blueish default theme.

For syntax highlighting themes (Also Breeze):

- Everything is hue-rotated together with theme accent to make VerbatimString match with current accent color.
- Modifies background and selection background color to match the corresponding KDE Plasma color scheme exactly.
  (This is what makes KWrite and Kate automatically select the adapted highlighting theme based on the color scheme)
- Modifies code folding color to match color scheme's alternate selection background color (a dimmer version of the selection background color).
- Ensures that selected text color has reasonable contrast against selection background.

## To run it by yourself

Setup:
```
$ python -m venv .venv
$ source .venv/bin/activate
$ pip install -r requirements.txt
```

To customize the accent colors to use, edit the `main` function in `main.py`.

Clear artifacts and re-generate:
```
$ rm output/*.colors output/*.png
$ python main.py
```

Collect the outputs in `output/`. See installation instructions in [output/README.md](./output/README.md).
