"""Find the Blender 5.2 tools used by the Python production scripts."""
import os
from pathlib import Path
import shutil


def executable():
    override = os.environ.get('FATHOMS_BLENDER')
    if override:
        return Path(override).expanduser()
    if 'ProgramFiles' in os.environ:
        installed = Path(os.environ['ProgramFiles']) / 'Blender Foundation/Blender 5.2/blender.exe'
        if installed.is_file():
            return installed
    return Path(shutil.which('blender') or 'blender')


BLENDER = executable()
OCIO = Path(os.environ.get('FATHOMS_OCIO', BLENDER.parent / '5.2/datafiles/colormanagement/config.ocio'))
GPU = os.environ.get('FATHOMS_GPU', '').strip().casefold()
