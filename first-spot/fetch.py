"""Pull the finished recordings (and their word times) listed in the session log into raw/."""
import json, glob, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
P="/root/.claude/projects/-home-user-1301Map/2ce942ab-2647-5382-8da7-8709bcac8da5"
NAMES=dict(Tzii094uweadRj2dnwoW="m1",**{"8oYD2CjP7lGloZbGksdD":"m2","0Pqr08M2Z83rg94sTd57":"m3"},zFCOquo5SLS31REE2noz="m4",Jz2J4mN8qIF2o1aCOszS="m5a",OBh5v6NHSvVlCgs8hEkl="m5b",rkSCeE9KRiBQ28GdqM9q="m6a",EcJVcNKPKZ5PyYJ6fCQs="m6b",R1OCAC3f9MxCN8RNdEq8="m7a",RnKDt2CLcHgrcwtqtc9g="m7b",jnsSJvwO74eFLXzx8S1Y="r_a",CVeQi8ntl27zbdqohDYh="r_b",HI5RmxiXgKkl4M307YTl="t_a",**{"40yrjOH3gx9AikbuBLQp":"t_b","2mQmjObEXLKT8XoQ7yud":"c_a","4elWg8GwXR0C5BbowFJY":"s_b","6VA03yBdqokxeLZ2tzwt":"music_fun","9tQfUzj9hUnX5NClq7JZ":"boing_b","3ugt8T6acgtNp9P22Yi0":"pop_b"},GmACFz2RB5G8oB24t7Fp="c_b",aHja991YU1E8t2teentL="s_a",u70R9qqlaU8NdC5vgfft="music_warm",eJk06PE5PJYUUuDCP0g7="boing_a",f3mhkl1vRxItSTUwvB7J="bark_a",zVWpZcqL4hjdSJCe76yd="bark_b",grpNr92bk3kUQCMIbVyW="whistle",oefkrjeMTbEs4TaZLzkK="brush",mx1szlOFk6Sy4R0GPkTV="pop_a",NecPqSeAgo1nDuEBMgI2="h_a",natz8TaFi4p1VgYMUdsP="h_b",ymlT0ndlfaljtR964lpe="h_c")
got={}
def eat(t):
    try: d=json.loads(t)
    except Exception: return
    if isinstance(d,dict):
        for m in d.get("media",[]):
            if m["generation_id"] in NAMES: got[NAMES[m["generation_id"]]]=m
for l in open(P+".jsonl"):
    if '"media' not in l and '\\"media' not in l: continue
    try: c=json.loads(l)["message"]["content"]
    except Exception: continue
    for b in c if isinstance(c,list) else []:
        if b.get("type")=="tool_result":
            x=b.get("content")
            for y in ([{"text":x}] if isinstance(x,str) else x or []): eat(y.get("text",""))
for f in glob.glob(P+"/tool-results/*.txt"): eat(open(f).read())
def dl(k): subprocess.run(["curl","-sSf","-o",f"raw/{k}.mp3",got[k]["master_url"]],check=True)
with ThreadPoolExecutor(8) as e: list(e.map(dl,got))
W={k:[(w["text"],w["start"],w["end"]) for w in m["words"]] for k,m in got.items() if m.get("words")}
json.dump(W,open("raw/words.json","w"))
print("missing",set(NAMES.values())-set(got))
for k in ("r_a","r_b","t_a","t_b","c_a","c_b","s_a","s_b"): print(k,got[k]["duration_secs"]," ".join(f"{a}@{s}-{e}" for a,s,e in W.get(k,[])))
