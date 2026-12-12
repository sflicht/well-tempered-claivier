"""Assemble one chaptered recording and the individually playable parts."""
from tempfile import TemporaryDirectory
from day import CODES, TITLE, OUT, Path
import album


def main():
    tracks = album.programme(CODES)
    mp3 = 'The-Long-Day.mp3'
    parts = 'The-Long-Day-Parts.zip'
    with TemporaryDirectory(dir=OUT) as work:
        folder = Path(work)
        album.encode(tracks, folder, mp3, TITLE)
        album.bundle(tracks, folder, parts, TITLE, 'The Well-Tempered clAIvier · I–XXIV')
        for name in (mp3, parts):
            out = (folder/name).replace(OUT/name)
            print(f'{out}  {out.stat().st_size:,} bytes')


if __name__ == '__main__':
    main()
