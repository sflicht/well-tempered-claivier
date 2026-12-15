"""Pack an offline studio copy after code/rebuild.sh."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
from collections import Counter
import hashlib
root=Path(__file__).resolve().parent.parent
def files():
    for f in ['index.html','checksums.txt','README.md','BUILD.md']:
        yield root/f
    for directory,extensions in [
        ('ink air garden',{'.mid','.musicxml','.mp3','.json'}),
        ('code',{'.cpp','.h','.md','.py','.sh','.cjs'}),
        ('stage',{'.html','.css','.js','.json'}),
        ('tests',{'.js','.py','.md'}),
        ('type',{'.txt','.woff'})]:
        for d in directory.split():
            for f in sorted((root/d).rglob('*')):
                if f.is_file() and f.suffix in extensions and f.name!='piano.js':
                    yield f
if __name__=='__main__':
    destination=root/'Ink-and-Air-Studio.zip'
    for line in (root/'checksums.txt').read_text().splitlines():
        sha,path=line.split('  ')
        assert hashlib.sha256((root/path).read_bytes()).hexdigest()==sha,path
    with ZipFile(destination,'w') as archive:
        for f in files():
            archive.write(f,'Ink-and-Air/'+f.relative_to(root).as_posix(),
                          ZIP_STORED if f.suffix=='.mp3' else ZIP_DEFLATED)
    with ZipFile(destination) as archive:
        counts=Counter(Path(k).suffix for k in archive.namelist())
        assert counts['.mp3']==66 and counts['.mid']==counts['.musicxml']==114
        assert archive.testzip() is None
        print(destination,destination.stat().st_size,'bytes',dict(counts))
