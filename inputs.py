"""Install the production inputs from a local release ZIP, or check the installed files.
No connection or additional Python packages are needed.
"""
from pathlib import Path, PurePosixPath
import argparse
from hashlib import sha256
import json, os
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, BadZipFile

ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'inputs.json').read_text(encoding='utf-8'))

def digest(stream, write=None):
    h=sha256()
    while part:=stream.read(1<<20):
        h.update(part)
        if write is not None:
            write(part)
    return h.hexdigest()

def matches(file,entry):
    if not file.is_file() or file.stat().st_size!=entry[0]:
        return False
    with file.open('rb') as stream:
        return digest(stream)==entry[1]

def path_of(root,relative):
    key=PurePosixPath(relative)
    if key.is_absolute() or '..' in key.parts or ':' in relative or chr(92) in relative:
        raise ValueError('Invalid path '+relative)
    result=root.joinpath(*key.parts)
    if not result.resolve().is_relative_to(root) or result.resolve()!=result:
        raise ValueError('Target is outside the production folder or contains a link')
    return result

def install(archive, root=ROOT):
    entries=manifest['files']
    paths={f:path_of(root,f) for f in entries}
    missing=[]
    changed=[]
    for f,p in paths.items():
        if not p.exists():
            missing.append(f)
        elif not matches(p,entries[f]):
            changed.append(f)
    if changed:
        raise ValueError('Existing files differ. Preserve your changes and use a fresh folder.\n'+'\n'.join(changed))
    if archive is None:
        if missing:
            raise ValueError(f'{len(missing)} inputs missing. Run python inputs.py Inertia-Inputs.zip')
    else:
        if not matches(archive,[manifest['bytes'],manifest['sha256']]):
            raise ValueError('This file does not match the release. Use the complete Inertia-Inputs.zip from the same version.')
        with ZipFile(archive) as z:
            if sorted(z.namelist())!=sorted(entries):
                raise ValueError('Unexpected input inventory')
            for f in missing:
                target=paths[f]
                if z.getinfo(f).file_size!=entries[f][0]:
                    raise ValueError('Unexpected size for '+f)
                target.parent.mkdir(parents=True,exist_ok=True)
                with NamedTemporaryFile(dir=target.parent,delete=False) as tmp:
                    scratch=Path(tmp.name)
                try:
                    with scratch.open('wb') as out,z.open(f) as stream:
                        checksum=digest(stream,out.write)
                    if checksum!=entries[f][1]:
                        raise ValueError('Checksum failed for '+f)
                    if target.exists():
                        raise ValueError('A file appeared during the install. Stopped at '+f)
                    os.replace(scratch,target)
                finally:
                    scratch.unlink(missing_ok=True)
    print(f'{len(entries)} inputs checked, {len(missing)} added. Ready for the production build.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path,nargs='?',help='Local Inertia-Inputs.zip from the release. Omit to verify a previous installation.')
    a=p.parse_args()
    try:
        install(a.archive)
    except (ValueError,OSError,BadZipFile) as e:
        p.exit(1,str(e)+'\n')
