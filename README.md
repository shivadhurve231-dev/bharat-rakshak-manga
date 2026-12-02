# Bharat Rakshak manga site

A small static site (GitHub Pages). No server, no database.

- `index.html`: title and chapter list. Shows "Chapter 1 jald aa raha hai" until a chapter has pages.
- `chapter.html?ch=1`: vertical reader with previous and next chapter.
- `preview/`: owner helper. Pick images on your phone and see them as a chapter. Nothing is uploaded or saved.
- `chapters.json`: the manifest the site reads.
- `images/`: page images, one folder per chapter (`ch01/001.jpg`, ...).
- `add_chapter.py`: adds or replaces a chapter.

## Add a chapter

```
python3 -I add_chapter.py 1 "Aarambh" page1.jpg page2.jpg page3.jpg
```

Or give a folder: `python3 -I add_chapter.py 1 "Aarambh" --dir ./ch1-pages`.
Then commit and push the repo (or ask the assistant to publish it).
