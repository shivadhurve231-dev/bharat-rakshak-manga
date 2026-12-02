# Manga Library site

A small static site (GitHub Pages). No server, no database. All text on the site is English.
Hindi appears only where it belongs: a series' own Hindi title and synopsis.

## Pages

- `index.html`: the home page (the library). It is the root address of the site. Top menu on every page: site name (goes home), Home, All Manga, Genres, Latest. The home page has:
  - Latest Updates: up to 6 series, newest chapter first, each line opens that chapter.
  - Genres: chips that filter All Manga and Coming Soon. Latest Updates always shows everything.
  - All Manga: a grid of every series that has readable chapters (cover, title, genres, chapter count, Read).
  - Coming Soon: series with no chapters yet (shown as Coming soon). This section hides when there are none.
  All of it is built from `series.json` and the chapter lists. Nothing is typed into the page.
- `series.html?s=SLUG`: one series: breadcrumb (Home > All Manga > series), cover, synopsis, status, chapter list, Start reading and All Manga buttons.
- `chapter.html?s=SLUG&ch=NUMBER`: vertical reader. Breadcrumb at the top, "Back to series" and "All Manga" links at the top and at the end, and a fixed bar at the bottom with Prev, Back to series and Next. Without a valid series in the address it shows a "Pick a series from All Manga" note instead of guessing a series.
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
- `--featured` adds a Featured badge to this series' card on the home page.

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
