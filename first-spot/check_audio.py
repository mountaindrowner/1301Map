"""Checks the finished track: every word present in every line, voices above everything else, no overlaps."""
import json, re, sys, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
J=json.load(open("audio/timings.json")); SR=48000
def heard(l):
    from pocketsphinx import Decoder, Config
    x,_=sf.read(f"lines/{l['name']}.wav"); r={"giant":.74,"sandwich":.84,"trophy":.9,"milo":1.17}.get(l["who"],1)
    x=np.interp(np.arange(0,len(x)-1,3/r),np.arange(len(x)),x); x=np.pad(x/abs(x).max()*.7,4000); pcm=(x*32767).astype(np.int16).tobytes()   # undo the speed change for the listener
    t=[re.sub(r"[^a-z']","",w.lower()) for w in l["text"].replace("-"," ").split()]; t=[w for w in t if w]
    d=Decoder(Config(loglevel="FATAL")); d.start_utt(); d.process_raw(pcm,full_utt=True); d.end_utt(); h=d.hyp(); h=h.hypstr if h else ""
    hw=h.split(); hit=sum(w in hw for w in t); al=None
    try:
        d.set_align_text(" ".join(t)); d.start_utt(); d.process_raw(pcm,full_utt=True); d.end_utt(); al=len([s for s in d.seg() if s.word[0] not in "<[("]) if d.hyp() else 0
    except Exception as e: al=str(e)[:30]
    return l["n"],hit,len(t),al,h
if __name__=="__main__":
    vo,_=sf.read("audio/vo.wav"); bed,_=sf.read("audio/bed.wav"); fx,_=sf.read("audio/fx.wav"); bed=bed.mean(1)
    lv=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    with ProcessPoolExecutor(4) as e: H={r[0]:r for r in e.map(heard,J["lines"])}
    prev=0
    for l in J["lines"]:
        a,b=int(l["start"]*SR),int(l["end"]*SR); n,hit,tot,al,h=H[l["n"]]
        print(f"{n:<5}{l['who'][:6]:7}{l['start']:6.1f}-{l['end']:<6.1f} gap{l['start']-prev:4.1f} voice{lv(vo[a:b]):6.1f} music{lv(bed[a:b])-lv(vo[a:b]):6.1f} fx{lv(fx[a:b])-lv(vo[a:b]):6.1f} heard {hit}/{tot} lined up {al}/{tot} | {h[:70]}"); prev=l["end"]
