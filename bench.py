import json,hashlib,shutil,subprocess
from pathlib import Path
from datetime import datetime,timezone
def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def dump(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + '\n')


def load(path):
    return json.loads(Path(path).read_text())


def utc():
    return datetime.now(timezone.utc).isoformat()


def command(args, timeout=120, cwd=None, log=None):
    try:
        p = subprocess.run([str(x) for x in args], cwd=cwd, capture_output=True,
                           text=True, errors='replace', timeout=timeout, check=False)
    except subprocess.TimeoutExpired as exc:
        if log:
            Path(log).write_text('TIMEOUT: ' + repr(exc))
        raise RuntimeError(f'Command timeout ({timeout}s): {args[0]}') from exc
    if log:
        Path(log).write_text(p.stdout + '\n--- stderr ---\n' + p.stderr)
    if p.returncode:
        raise RuntimeError(f'{args[0]} failed ({p.returncode}): {p.stderr[-2500:]}')
    return p.stdout, p.stderr


def tool(name):
    found = shutil.which(name)
    if not found:
        raise RuntimeError(f'Missing executable: {name}')
    return str(Path(found).resolve())


