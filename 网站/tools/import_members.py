"""Incrementally import questionnaire exports into tools/roster.py.

Run from anywhere:
    python tools/import_members.py

Every ``*人员信息*.xlsx`` next to the 网站 folder is read, but only rows whose
序号 is newer than the one recorded in ``tools/imported.json`` are imported.
New rows are merged into the existing roster: same group + same name updates
that person, everything else is appended. Photos of imported people are
downloaded into ``assets/spectrum/members/``.
"""
import json
import re
from datetime import datetime
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont, ImageOps
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / '网站'
PHOTO_DIR = SITE / 'assets' / 'spectrum' / 'members'
TOOLS = Path(__file__).resolve().parent
ROSTER_FILE = TOOLS / 'roster.py'
MANIFEST_FILE = TOOLS / 'imported.json'

GROUP_ORDER = ['机械组', '电控组', '硬件组', '算法组', '宣运组']
PREFIX = {'机械组': 'mech', '电控组': 'elec', '硬件组': 'hw', '算法组': 'algo', '宣运组': 'media'}

INITIALS_FILE = TOOLS / 'pinyin_initials.json'
try:
    INITIALS = json.loads(INITIALS_FILE.read_text(encoding='utf-8'))
except (OSError, ValueError):
    INITIALS = {}


# 多音字姓氏：按姓氏读音取首字母，避免默认读音排错（如「曾」读 Zēng 不是 Céng）。
SURNAME_INITIALS = {
    '曾': 'Z', '单': 'S', '解': 'X', '仇': 'Q', '查': 'Z', '乐': 'Y', '区': 'O', '覃': 'Q',
    '种': 'C', '句': 'G', '隗': 'W', '秘': 'B', '繁': 'P', '长': 'C', '折': 'S', '藏': 'Z',
    '乜': 'N', '尉': 'Y', '阿': 'A',
}


def name_key(name):
    """Pinyin initials of every character, e.g. 王梓皓 -> WZH, used for sorting."""
    if not name:
        return ''
    head = SURNAME_INITIALS.get(name[0]) if name[0] in SURNAME_INITIALS else INITIALS.get(name[0])
    if not head:
        head = name[0].upper() if name[0].isascii() and name[0].isalpha() else ''
    tail = ''.join(INITIALS.get(char) or (char.upper() if char.isascii() and char.isalpha() else '') for char in name[1:])
    return head + tail


def read_rows(path, group):
    sheet = load_workbook(path, data_only=True).worksheets[0]
    headers = [str(cell.value or '').strip() for cell in sheet[1]]

    def column(*keys):
        for index, header in enumerate(headers):
            if all(key in header for key in keys):
                return index
        raise KeyError(f'{path.name}: missing column {keys}')

    index = {key: column(*keys) for key, keys in {
        'serial': ('序号',), 'time': ('提交答卷时间',), 'name': ('姓名',), 'major': ('专业',),
        'role': ('职务',), 'bio': ('简介',), 'photo': ('照片',)}.items()}

    rows = []
    for values in sheet.iter_rows(min_row=2, values_only=True):
        def cell(key):
            value = values[index[key]]
            return '' if value is None else str(value).strip()
        name = cell('name')
        if not name:
            continue
        moment = values[index['time']]
        if not isinstance(moment, datetime):
            moment = datetime.strptime(str(moment).strip(), '%Y/%m/%d %H:%M:%S')
        rows.append({'serial': int(values[index['serial']]), 'name': name, 'major': cell('major'),
                     'bio': cell('bio'), 'photo': cell('photo'), 'leader': '组长' in cell('role'),
                     'group': group, 'time': moment, 'source': path.name})
    return rows


def load_manifest():
    if MANIFEST_FILE.exists():
        return json.loads(MANIFEST_FILE.read_text(encoding='utf-8'))
    return {}


def select_new(manifest):
    """Return new rows (deduplicated by group + name) and the new serial marks."""
    latest = {}
    marks = dict(manifest)
    for path in sorted(ROOT.glob('*人员信息*.xlsx')):
        match = re.search(r'_([^_]+组)人员信息', path.name)
        if not match:
            continue
        group = match.group(1)
        for row in read_rows(path, group):
            marks[group] = max(marks.get(group, 0), row['serial'])
            if row['serial'] <= manifest.get(group, 0):
                continue
            key = (group, row['name'])
            if key not in latest or row['time'] > latest[key]['time']:
                latest[key] = row
    return list(latest.values()), marks


def load_existing():
    if not ROSTER_FILE.exists():
        return []
    import importlib
    import sys
    sys.path.insert(0, str(TOOLS))
    roster = importlib.import_module('roster')
    importlib.reload(roster)
    return [tuple(record) for record in roster.ROSTER]


def placeholder(name):
    image = Image.new('RGB', (480, 640))
    draw = ImageDraw.Draw(image)
    for y in range(640):
        shade = 18 + int(y / 640 * 34)
        draw.line([(0, y), (480, y)], fill=(shade, shade - 4, shade + 14))
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 180)
        char = name[0] if name else '?'
        box = draw.textbbox((0, 0), char, font=font)
        draw.text(((480 - box[2] + box[0]) / 2, (640 - box[3] + box[1]) / 2 - 30), char, font=font, fill=(246, 242, 233))
    except OSError:
        pass
    return image


def fetch_photo(url, name):
    if url:
        for _ in range(3):
            try:
                request = Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urlopen(request, timeout=30) as response:
                    return Image.open(BytesIO(response.read())).convert('RGB')
            except Exception:
                continue
    return placeholder(name)


def save_photos(record):
    image = ImageOps.fit(fetch_photo(record['photo'], record['name']), (480, 640), centering=(0.5, 0.35))
    image.save(PHOTO_DIR / f'{record["id"]}.webp', 'WEBP', quality=82, method=6)
    thumb = ImageOps.fit(image, (240, 320), centering=(0.5, 0.4))
    thumb.save(PHOTO_DIR / f'{record["id"]}-thumb.webp', 'WEBP', quality=80, method=6)


def assign_ids(entries):
    used = {entry[0] for entry in entries if entry[0]}
    numbers = [int(entry[0][1:]) for entry in entries if entry[0] and re.fullmatch(r'm\d+', entry[0])]
    counter = max(numbers, default=0)
    for position, entry in enumerate(entries):
        if entry[0]:
            continue
        if entry[6]:
            base = f'{PREFIX[entry[5]]}-lead'
            candidate, suffix = base, 1
            while candidate in used:
                suffix += 1
                candidate = f'{base}-{suffix}'
        else:
            counter += 1
            candidate = f'm{counter:02d}'
            while candidate in used:
                counter += 1
                candidate = f'm{counter:02d}'
        used.add(candidate)
        entries[position] = (candidate,) + entry[1:]
    return entries


def main():
    manifest = load_manifest()
    new_rows, marks = select_new(manifest)
    entries = load_existing()

    index = {(entry[5], entry[1]): position for position, entry in enumerate(entries)}
    for row in new_rows:
        role = f'{row["group"]}组长' if row['leader'] else '队员'
        major = row['major'] or '专业待补充'
        bio = row['bio'] or '暂无简介。'
        key = (row['group'], row['name'])
        if key in index:
            position = index[key]
            entries[position] = (entries[position][0], row['name'], role, major, bio, row['group'], row['leader'])
        else:
            entries.append((None, row['name'], role, major, bio, row['group'], row['leader']))

    entries = assign_ids(entries)

    ordered = []
    for group in GROUP_ORDER:
        members = [entry for entry in entries if entry[5] == group]
        members.sort(key=lambda entry: (0 if entry[6] else 1, name_key(entry[1])))
        ordered.extend(members)

    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    id_of = {(entry[5], entry[1]): entry[0] for entry in ordered}
    for row in new_rows:
        record = dict(row, id=id_of[(row['group'], row['name'])])
        save_photos(record)

    lines = ['"""成员名单：由 tools/import_members.py 从问卷导出生成，请勿手改。"""', '', 'ROSTER = (']
    for entry in ordered:
        fields = list(entry[:6])
        lines.append('    (' + ', '.join(repr(field) for field in fields) + f', {entry[6]}),')
    lines.append(')')
    ROSTER_FILE.write_text('\n'.join(lines) + '\n', encoding='utf-8')

    MANIFEST_FILE.write_text(json.dumps(dict(sorted(marks.items())), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    print(f'new submissions: {len(new_rows)}')
    for row in new_rows:
        print(f'  {row["group"]} #{row["serial"]} {row["name"]}')
    print(f'total members: {len(ordered)}')
    print('imported serials:', json.dumps(dict(sorted(marks.items())), ensure_ascii=False))


if __name__ == '__main__':
    main()
