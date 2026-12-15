"""Run after bind.py, optionally passing the directory of the Hours edition."""
import sys
from day import CODES, WEB, new, data
import verify
import json


def passage(code, bar, part, length, offset=0):
    start=(bar-1)*data('catalogue',code)['meter']
    line=new(code)['voices'][part]
    result=[(q-start,d,p) for q,d,p in line if q>=start][:length]
    assert result[0][0]==offset and len(result)==length
    return result


def recollections():
    verify.recollections()
    song=passage('01p',1,0,8)
    assert song==passage('01f',32,0,8)
    assert [(q,d,p-24) for q,d,p in song]==passage('01p',22,-1,8)
    assert [(q/2,d/2,p-5) for q,d,p in song]==passage('15p',1,0,8)
    minor=passage('08f',1,1,8)
    assert [p-9-(i==1) for i,(_,_,p) in enumerate(song)]==[p for _,_,p in minor]
    assert [(q*2,d*2,p+12) for q,d,p in minor]==passage('08f',34,0,8)
    third=[p for q,d,p in passage('04p',1,0,6,.5)]
    assert third==[p for q,d,p in passage('04f',37,0,6,.5)]
    assert [p+1+(p%12==4) for p in third]==[p for q,d,p in passage('05p',19,0,6)]
    for k,b,v,step,pitch,sign in [
        ('12p',1,-1,3,53,-1),('12f',21,-1,1,53,-1),
        ('16p',1,-1,2,43,-1),('16p',9,1,2,62,1),
        ('16f',37,-1,3,43,-1),('24p',1,-1,3,47,-1)]:
        line=passage(k,b,v,6)
        assert [(q,p) for q,d,p in line]==[(j*step,pitch+j*sign) for j in range(6)],(k,line)
    for m in json.loads((WEB/'music.js').read_text().split('=',1)[1].strip()[:-1]):
        assert 1<=m['listen']<=m['end']/m['meter']


def check(old=None):
    recollections()
    verify.verify_programme(old,CODES,new,'The-Long-Day.pdf',87,143,23034,1864)


if __name__=='__main__':
    check(*sys.argv[1:])
