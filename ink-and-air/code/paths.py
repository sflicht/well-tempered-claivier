"""Render one path or all eight. A single album gain preserves the contrasts."""
from pathlib import Path
import json,math,os,sys,subprocess as sp,numpy as np
R=Path(__file__).resolve().parent.parent
def render(bits):
 folder=R/'garden';a=json.loads((folder/(bits+'.json')).read_text())
 score=' '.join(map(str,[a['seconds'],*a['room']]))+'\n'+'\n'.join(' '.join(map(str,e[:10]))for e in a['notes'])+'\n'
 y=np.frombuffer(sp.check_output([R/'code/engine'],input=score.encode()),'<f4').copy()
 y*=2.82
 print(bits,np.sqrt(np.mean(y*y)),np.abs(y).max(),flush=True)
 ix=abs(y)>.69;y[ix]=np.sign(y[ix])*(.69+.21*np.tanh((abs(y[ix])-.69)/.21))
 sp.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','224k','-metadata','album=Ink & Air • The Forking Garden','-metadata','artist=The Well-Tempered clAIvier','-metadata','title='+a['title'],'-metadata','track='+str(1+int(bits,2)),str(folder/(bits+'.mp3'))],input=y.tobytes(),check=True)
if __name__=='__main__':
 for bits in sys.argv[1:] or [f'{i:03b}' for i in range(8)]:render(bits)
