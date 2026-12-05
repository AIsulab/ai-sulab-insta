"""Read legacy content without rewriting it; coordinate local AI work atomically."""
import json
import sqlite3
import time
from pathlib import Path
from urllib.parse import urlparse

CHANNELS = ('instagram', 'facebook', 'youtube', 'x', 'threads', 'naver_blog', 'wordpress', 'tiktok')
NEWS_VISUALS = {'intro', 'phone', 'chat', 'tv', 'train', 'gauge'}
GUIDE_VISUALS = {'prompt', 'steps', 'chat', 'window', 'stat'}


def local_file(folder, relative):
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError('asset must be a relative path')
    path = (folder / relative).resolve()
    if not path.is_relative_to(folder.resolve()):
        raise ValueError('asset escapes content folder')
    return path


def inspect_content(folder):
    """Structural checks only. A passing check is never permission to publish."""
    folder = Path(folder)
    errors, warnings = [], []
    result = {'path': folder.as_posix(), 'errors': errors, 'warnings': warnings,
              'publication_records': {}, 'source_verified': False, 'publish_allowed': False}
    try:
        content = json.loads((folder / 'content.json').read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        errors.append(f'content.json unreadable: {type(exc).__name__}')
        return result
    if not isinstance(content, dict):
        errors.append('content must be an object')
        return result
    theme = content.get('theme', 'news')
    result.update(id=content.get('id', folder.name), theme=theme)
    for key in ('id', 'category', 'source', 'caption_ko'):
        if not isinstance(content.get(key), str) or not content[key].strip():
            errors.append(f'{key} must be a nonempty string')
    if content.get('id') != folder.name:
        warnings.append('content id differs from folder name')
    if theme not in ('news', 'guide', 'recorded'):
        errors.append('unsupported theme')
    slides = content.get('slides')
    if not isinstance(slides, list) or not slides:
        errors.append('slides must be a nonempty list')
        slides = []
    result['slide_count'] = len(slides)
    if not 3 <= len(slides) <= 8:
        warnings.append('expected 3–8 slides; editorial review required')
    for index, slide in enumerate(slides, 1):
        prefix = f'slide {index}: '
        if not isinstance(slide, dict):
            errors.append(prefix + 'must be an object')
            continue
        if theme == 'recorded':
            if slide.get('type') != 'video':
                errors.append(prefix + 'recorded theme requires video')
            try:
                if not local_file(folder, slide.get('file')).is_file():
                    errors.append(prefix + 'recorded asset missing')
            except ValueError as exc:
                errors.append(prefix + str(exc))
            continue
        kind = slide.get('type')
        if kind not in ('cover', 'body', 'cta'):
            errors.append(prefix + 'unsupported slide type')
        for key in ('title',) + (('body',) if kind in ('body', 'cta') else ()):
            if not isinstance(slide.get(key), str) or not slide[key].strip():
                errors.append(prefix + f'{key} must be a nonempty string')
        if kind == 'body':
            if not isinstance(slide.get('num'), int):
                errors.append(prefix + 'num must be an integer')
            allowed = GUIDE_VISUALS if theme == 'guide' else NEWS_VISUALS
            if not isinstance(slide.get('visual'), str) or slide['visual'] not in allowed:
                errors.append(prefix + 'unsupported visual')
        if slide.get('image'):
            warnings.append(prefix + 'legacy image path needs portability/privacy review')
    if theme != 'recorded' and slides and all(isinstance(s, dict) for s in slides):
        if slides[0].get('type') != 'cover' or slides[-1].get('type') != 'cta':
            errors.append('expected cover first and cta last')
    caption = folder / 'caption.txt'
    if not caption.is_file():
        warnings.append('caption.txt missing; build required')
    elif len(caption.read_text(encoding='utf-8').rstrip()) > 2200:
        errors.append('caption exceeds Instagram 2200 characters')
    warnings.append('official sources, facts, design and rights need human review')
    published = folder / 'published.json'
    if published.exists():
        try:
            records = json.loads(published.read_text(encoding='utf-8'))
            if not isinstance(records, dict):
                raise ValueError('records must be an object')
            for key, value in records.items():
                if key in CHANNELS or key == 'reel':
                    url = urlparse(value) if isinstance(value, str) else None
                    result['publication_records'][key] = {
                        'status': 'recorded_unverified' if url and url.scheme == 'https' and url.netloc else 'unknown',
                        'url': value if url and url.scheme == 'https' and url.netloc else None,
                    }
        except (OSError, ValueError):
            errors.append('published.json invalid')
    return result


def inventory(root):
    root = Path(root)
    reports = [inspect_content(path.parent) for group in ('posts', 'drafts')
               for path in sorted((root / group).glob('*/content.json'))]
    return {'mode': 'offline', 'publish_allowed': False,
            'channels': {channel: 'not_verified' for channel in CHANNELS},
            'contents': reports, 'error_count': sum(len(r['errors']) for r in reports)}


class WorkRegistry:
    """Single-machine leases. All collaborators must use the SAME database.

    SQLite transactions make multi-resource claims all-or-nothing. Expired leases
    can be reclaimed; owners must renew before expiry. This is advisory, not a
    distributed Git lock, and cannot stop editors that bypass this interface.
    """
    def __init__(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=10, isolation_level=None)
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS leases (
                resource TEXT PRIMARY KEY, task TEXT NOT NULL, owner TEXT NOT NULL,
                branch TEXT NOT NULL, expires REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY, at REAL NOT NULL, action TEXT NOT NULL,
                task TEXT NOT NULL, owner TEXT NOT NULL, resources TEXT NOT NULL);
        ''')

    def close(self):
        self.db.close()

    def claim(self, task, owner, branch, resources, ttl=1800, now=None):
        if not all(isinstance(v, str) and v.strip() for v in (task, owner, branch)):
            raise ValueError('task, owner and branch are required')
        if branch in ('main', 'master'):
            raise ValueError('development branch required')
        if not resources or not all(isinstance(v, str) and v.strip() for v in resources):
            raise ValueError('resources are required')
        if not isinstance(ttl, int) or not 1 <= ttl <= 86400:
            raise ValueError('ttl must be 1–86400 seconds')
        now = time.time() if now is None else now
        resources = sorted(set(resources))
        self.db.execute('BEGIN IMMEDIATE')
        try:
            for resource in resources:
                row = self.db.execute('SELECT task, owner, branch, expires FROM leases WHERE resource=?', (resource,)).fetchone()
                if row and row[3] > now and row[:3] != (task, owner, branch):
                    raise ValueError(f'resource busy: {resource}')
                self.db.execute('INSERT OR REPLACE INTO leases VALUES (?,?,?,?,?)',
                                (resource, task, owner, branch, now + ttl))
            self.db.execute('INSERT INTO events(at,action,task,owner,resources) VALUES (?,?,?,?,?)',
                            (now, 'claim', task, owner, json.dumps(resources)))
            self.db.execute('COMMIT')
        except Exception:
            self.db.execute('ROLLBACK')
            raise

    def release(self, task, owner, branch):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            resources = [r[0] for r in self.db.execute(
                'SELECT resource FROM leases WHERE task=? AND owner=? AND branch=?', (task, owner, branch))]
            self.db.execute('DELETE FROM leases WHERE task=? AND owner=? AND branch=?', (task, owner, branch))
            self.db.execute('INSERT INTO events(at,action,task,owner,resources) VALUES (?,?,?,?,?)',
                            (time.time(), 'release', task, owner, json.dumps(resources)))
            self.db.execute('COMMIT')
            return len(resources)
        except Exception:
            self.db.execute('ROLLBACK')
            raise

    def list(self, now=None):
        now = time.time() if now is None else now
        return [dict(resource=r[0], task=r[1], owner=r[2], branch=r[3], expires=r[4], active=r[4] > now)
                for r in self.db.execute('SELECT * FROM leases ORDER BY resource')]
