"""Resolve sibling editions and use their notation, piano and performance utilities."""
import sys,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
BOOK=HERE.parent
AIR=BOOK.parent
REPO=Path(os.environ.get('CLAVIER_REPO') or AIR.parent).resolve()
os.environ.setdefault('CLAVIER_REPO',str(REPO))
sys.path[:0]=list(map(str,[HERE,BOOK/'code',AIR/'code',REPO/'tools']))
