# Manga Library site

A small static site (GitHub Pages). No server, no database. All text on the site is English.
Hindi appears only where it belongs: a series' own Hindi title and synopsis.

## Pages

- `index.html`: the library. Featured series at the top, then a grid of all series (cover, title, genres, chapter count, Read or Coming soon).
- `series.html?s=SLUG`: one series: cover, synopsis, status, chapter list.
- `chapter.html?s=SLUG&ch=NUMBER`: vertical reader with previous, series and next buttons.
- `preview/`: owner helper. Pick pages on your phone and see them as a chapter. Nothing is uploaded or saved.

## Files

- `series.json`: the list of series (title, Hindi title, synopsis, genres, status, cover, chapter count). The library reads this.
- `series/SLUG/chapters.json`: the chapter list of one series.
- `series/SLUG/cover.jpg` (optional): the cover. Without it, a placeholder panel with the title is shown.
- `series/SLUG/chNN/001.jpg, 002.jpg, ...`: the page images of chapter NN.
- `add_series.py`: adds a series, or changes one with `--update`.
- `add_chapter.py`: adds or replaces a chapter of a series.
- `site.js`, `styles.css`: shared code and look.

## Add a series

Run these from the `site` folder. Give the English title first. `--hi` is the Hindi title (optional).

```
python3 -I add_series.py "Bharat Rakshak" --hi "भारत रक्षक" --synopsis "Short English synopsis." --genres "Action, Mythology" --featured
python3 -I add_series.py "My New Manga" --hi "हिंदी नाम" --synopsis "Short English synopsis." --genres "Action, Romance" --cover cover.jpg
```

- The folder name (slug) comes from the English title: "My New Manga" becomes `my-new-manga`. Use `--slug my-manga` to pick another one.
- `--synopsis-hi "..."` adds a Hindi synopsis (optional).
- `--status Ongoing` (default), `Completed` or `Hiatus`.
- `--featured` shows this series in the big panel on the home page.

To change a series later, give the slug and only the options to change:

```
python3 -I add_series.py "My New Manga" --slug my-new-manga --update --synopsis "New synopsis."
```

## Add a chapter

Give the series slug, the chapter number and the title, then the page images in reading order:

```
python3 -I add_chapter.py bharat-rakshak 1 "Aarambh" page1.jpg page2.jpg page3.jpg
```

Or give a folder with the pages: `python3 -I add_chapter.py my-new-manga 1 "Title" --dir ./ch1-pages`.
Running it again for the same number replaces that chapter.

## Publish

From the repo folder (`bharat-rakshak-manga`), run:

```
python3 -I publish.py
```

It uploads everything under `site/` to GitHub Pages and waits until the live pages return 200.
Live address: https://shivadhurve231-dev.github.io/bharat-rakshak-manga/
