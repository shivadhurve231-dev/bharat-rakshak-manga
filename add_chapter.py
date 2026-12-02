#!/usr/bin/env python3
"""Add or replace one chapter of a series in the library.

Usage:
  python3 -I add_chapter.py SERIES NUMBER "TITLE" page1.jpg page2.jpg ...
  python3 -I add_chapter.py SERIES NUMBER "TITLE" --dir /path/to/folder_with_pages

SERIES is the series folder name from series.json, e.g. bharat-rakshak.
Add the series first with add_series.py if it is not there yet.

Pages keep the order of their file names (natural sort: 2.jpg comes before 10.jpg).
Each page is copied to series/SERIES/chNN/001.jpg, 002.jpg, ... and the chapter is written
to series/SERIES/chapters.json. The chapter count in series.json is updated too.
Running it again for the same NUMBER replaces that chapter.
Allowed page types: jpg, jpeg, png, webp, gif.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, 'series.json')
SERIES_DIR = os.path.join(HERE, 'series')
ALLOWED = {'.jpg': '.jpg', '.jpeg': '.jpg', '.png': '.png', '.webp': '.webp', '.gif': '.gif'}


def natural_key(name):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r'(\d+)', name)]


def load_json(path, default):
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    return default


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description='Add or replace one chapter of a series.')
    ap.add_argument('series', help='series folder name, e.g. bharat-rakshak')
    ap.add_argument('number', type=int, help='chapter number, e.g. 1')
    ap.add_argument('title', help='chapter title, e.g. "Aarambh"')
    ap.add_argument('files', nargs='*', help='page image files in reading order (or use --dir)')
    ap.add_argument('--dir', help='folder with the page images')
    ap.add_argument('--date', default=datetime.date.today().isoformat(),
                    help='date shown on the chapter list')
    args = ap.parse_args()

    index = load_json(INDEX, {'series': []})
    entry = next((s for s in index.get('series', []) if s.get('slug') == args.series), None)
    if entry is None:
        sys.exit('No series "%s" in series.json. Add it first with add_series.py.' % args.series)

    sources = list(args.files)
    if args.dir:
        sources += [os.path.join(args.dir, n) for n in os.listdir(args.dir)]
    sources = [s for s in sources if os.path.splitext(s)[1].lower() in ALLOWED and os.path.isfile(s)]
    sources.sort(key=lambda s: natural_key(os.path.basename(s)))
    if not sources:
        sys.exit('No page images found. Use .jpg, .png, .webp or .gif files.')

    folder = os.path.join(SERIES_DIR, args.series)
    chapter_name = 'ch%02d' % args.number
    chapter_dir = os.path.join(folder, chapter_name)
    if os.path.isdir(chapter_dir):
        shutil.rmtree(chapter_dir)
    os.makedirs(chapter_dir)

    pages = []
    for i, src in enumerate(sources, start=1):
        ext = ALLOWED[os.path.splitext(src)[1].lower()]
        name = '%03d%s' % (i, ext)
        shutil.copyfile(src, os.path.join(chapter_dir, name))
        pages.append('%s/%s' % (chapter_name, name))

    manifest_path = os.path.join(folder, 'chapters.json')
    manifest = load_json(manifest_path, {'chapters': []})
    chapters = [c for c in manifest.get('chapters', []) if c.get('number') != args.number]
    chapters.append({'number': args.number, 'title': args.title, 'date': args.date, 'pages': pages})
    chapters.sort(key=lambda c: c['number'])
    manifest['chapters'] = chapters
    save_json(manifest_path, manifest)

    entry['chapters'] = len([c for c in chapters if c.get('pages')])
    save_json(INDEX, index)
    print('Chapter %d added to series "%s": %d pages. series.json updated.'
          % (args.number, args.series, len(pages)))


if __name__ == '__main__':
    main()
