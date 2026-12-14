from pathlib import Path
import subprocess
def clean():
    base=Path('worktrees/empty').resolve()
    base.mkdir(exist_ok=True,parents=True)
    return dict(PATH='/opt/homebrew/bin:/usr/bin:/bin',LC_ALL='C',TMPDIR=str(base)+'/',HOME=str(base),
                SDKROOT=subprocess.check_output(['xcrun','--show-sdk-path'],text=True).strip())
