#!/usr/bin/env python3
"""Add a manga series to the library, or change one that is already there.

Add a new series:
  python3 -I add_series.py "Title" --hi "Hindi title" --synopsis "Short English synopsis" \
      --genres "Action, Mythology" --cover cover.jpg --featured

Change an existing series (only the options you give are changed):
  python3 -I add_series.py "Title" --slug my-slug --update --synopsis "New synopsis"

The folder name (slug) is made from the English title: "Bharat Rakshak" -> bharat-rakshak.
Pass --slug to choose another one (lowercase letters, digits and dashes only).
Creates series/<slug>/chapters.json and, with --cover, series/<slug>/cover.<ext>,
then adds the series to series.json. Run add_chapter.py to add its chapters.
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
ALLOWED = {'.jpg': '.jpg', '.jpeg': '.jpg', '.png': '.png', '.webp': '.webp'}
STATUSES = ('Ongoing', 'Completed', 'Hiatus')
SLUG_RE = re.compile(r'[a-z0-9]+(-[a-z0-9]+)*')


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


def count_chapters(folder):
    data = load_json(os.path.join(folder, 'chapters.json'), {'chapters': []})
    return len([c for c in data.get('chapters', []) if c.get('pages')])


def main():
    ap = argparse.ArgumentParser(description='Add or change a manga series.')
    ap.add_argument('title', help='English title, e.g. "Bharat Rakshak"')
    ap.add_argument('--hi', dest='title_hi', default=None, help='Hindi title, e.g. "भारत रक्षक"')
    ap.add_argument('--synopsis', default=None, help='short synopsis (English)')
    ap.add_argument('--synopsis-hi', dest='synopsis_hi', default=None, help='optional Hindi synopsis')
    ap.add_argument('--genres', default=None, help='comma separated, e.g. "Action, Mythology"')
    ap.add_argument('--status', choices=STATUSES, default=None,
                    help='Ongoing (default for a new series), Completed or Hiatus')
    ap.add_argument('--cover', help='cover image file: jpg, png or webp')
    ap.add_argument('--slug', help='folder name used in the web address; default is made from the title')
    ap.add_argument('--featured', action='store_true',
                    help='mark this series with a Featured badge on the home page')
    ap.add_argument('--update', action='store_true', help='change a series that already exists')
    ap.add_argument('--date', default=datetime.date.today().isoformat(), help='date added (new series)')
    args = ap.parse_args()

    slug = args.slug or re.sub(r'[^a-z0-9]+', '-', args.title.lower()).strip('-')
    if not SLUG_RE.fullmatch(slug or ''):
        sys.exit('Could not make a folder name from the title. Give one with --slug, '
                 'using lowercase letters, digits and dashes, e.g. --slug my-manga')

    cover_ext = None
    if args.cover:
        cover_ext = ALLOWED.get(os.path.splitext(args.cover)[1].lower())
        if not cover_ext or not os.path.isfile(args.cover):
            sys.exit('The cover must be an existing .jpg, .png or .webp file.')

    index = load_json(INDEX, {'series': []})
    items = index.setdefault('series', [])
    found = [s for s in items if s.get('slug') == slug]
    if found and not args.update:
        sys.exit('A series with folder name "%s" already exists. Add --update to change it.' % slug)
    if args.update and not found:
        sys.exit('No series "%s" yet. Leave out --update to add it.' % slug)

    folder = os.path.join(SERIES_DIR, slug)
    os.makedirs(folder, exist_ok=True)
    if not os.path.exists(os.path.join(folder, 'chapters.json')):
        save_json(os.path.join(folder, 'chapters.json'), {'chapters': []})

    if found:
        entry = found[0]
    else:
        entry = {'slug': slug, 'title': args.title, 'genres': [], 'status': 'Ongoing',
                 'cover': None, 'added': args.date}
        items.append(entry)

    entry['title'] = args.title
    if args.title_hi is not None:
        if args.title_hi:
            entry['title_hi'] = args.title_hi
        else:
            entry.pop('title_hi', None)
    if args.synopsis is not None:
        entry['synopsis'] = args.synopsis
    if args.synopsis_hi is not None:
        if args.synopsis_hi:
            entry['synopsis_hi'] = args.synopsis_hi
        else:
            entry.pop('synopsis_hi', None)
    if args.genres is not None:
        entry['genres'] = [g.strip() for g in args.genres.split(',') if g.strip()]
    if args.status:
        entry['status'] = args.status

    if cover_ext:
        for old in os.listdir(folder):
            if old.startswith('cover.'):
                os.remove(os.path.join(folder, old))
        name = 'cover' + cover_ext
        shutil.copyfile(args.cover, os.path.join(folder, name))
        entry['cover'] = name

    if args.featured:
        for s in items:
            s['featured'] = False
        entry['featured'] = True

    entry['chapters'] = count_chapters(folder)
    save_json(INDEX, index)
    print('Series saved: folder series/%s (%d chapters so far).' % (slug, entry['chapters']))


if __name__ == '__main__':
    main()
