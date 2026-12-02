#!/usr/bin/env python3
"""Add or replace one chapter of Bharat Rakshak on the site.

Usage (run from anywhere):
  python3 -I add_chapter.py NUMBER "TITLE" page1.jpg page2.jpg ...
  python3 -I add_chapter.py NUMBER "TITLE" --dir /path/to/folder_with_pages

Pages keep the order of the file names (natural sort: 2.jpg comes before 10.jpg).
Each page is copied to images/chNN/001.jpg, 002.jpg, ... and chapters.json is updated.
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
MANIFEST = os.path.join(HERE, 'chapters.json')
IMAGES = os.path.join(HERE, 'images')
ALLOWED = {'.jpg': '.jpg', '.jpeg': '.jpg', '.png': '.png', '.webp': '.webp', '.gif': '.gif'}


def natural_key(name):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r'(\d+)', name)]


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding='utf-8') as f:
            return json.load(f)
    return {'series': {'title': 'Bharat Rakshak', 'title_hi': 'भारत रक्षक'}, 'chapters': []}


def save_manifest(data):
    data['chapters'].sort(key=lambda c: c['number'])
    tmp = MANIFEST + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    os.replace(tmp, MANIFEST)


def main():
    ap = argparse.ArgumentParser(description='Add or replace one chapter.')
    ap.add_argument('number', type=int, help='chapter number, e.g. 1')
    ap.add_argument('title', help='chapter title, e.g. "Aarambh"')
    ap.add_argument('files', nargs='*', help='page image files in reading order (or use --dir)')
    ap.add_argument('--dir', help='folder with the page images')
    ap.add_argument('--date', default=datetime.date.today().isoformat(), help='date shown on the chapter list')
    args = ap.parse_args()

    sources = list(args.files)
    if args.dir:
        sources += [os.path.join(args.dir, n) for n in os.listdir(args.dir)]
    sources = [s for s in sources if os.path.splitext(s)[1].lower() in ALLOWED and os.path.isfile(s)]
    sources.sort(key=lambda s: natural_key(os.path.basename(s)))
    if not sources:
        sys.exit('No page images found. Use .jpg, .png, .webp or .gif files.')

    chapter_dir = os.path.join(IMAGES, 'ch%02d' % args.number)
    if os.path.isdir(chapter_dir):
        shutil.rmtree(chapter_dir)
    os.makedirs(chapter_dir)

    pages = []
    for i, src in enumerate(sources, start=1):
        ext = ALLOWED[os.path.splitext(src)[1].lower()]
        name = '%03d%s' % (i, ext)
        shutil.copyfile(src, os.path.join(chapter_dir, name))
        pages.append('images/%s/%s' % (os.path.basename(chapter_dir), name))

    data = load_manifest()
    data['chapters'] = [c for c in data.get('chapters', []) if c.get('number') != args.number]
    data['chapters'].append({
        'number': args.number,
        'title': args.title,
        'date': args.date,
        'pages': pages,
    })
    save_manifest(data)
    print('Chapter %d "%s": %d pages added. chapters.json updated.' % (args.number, args.title, len(pages)))


if __name__ == '__main__':
    main()
