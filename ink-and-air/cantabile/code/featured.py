from pathlib import Path
import sys,json
import stay,eight
def write(dest):
    folder=dest/'performances'
    folder.mkdir(parents=True,exist_ok=True)
    scores={}
    for code,module in [('stay',stay),('eight',eight)]:
        s=scores[code]=module.score()
        perf=module.perform(s)
        (folder/(code+'.json')).write_text(json.dumps(perf,separators=(',',':'),ensure_ascii=False))
        print(code,round(perf['seconds'],2),len(perf['notes']),[(round(perf['clock'][int(2*q)],1),t) for q,t in perf['cues']])
    return scores
if __name__=='__main__':write(Path(sys.argv[1]))
