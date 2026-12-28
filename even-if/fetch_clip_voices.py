"""Pull the two trial voices of the animation test into raw/ from the session log."""
import glob, os, re, subprocess
P = "/root/.claude/projects/-home-user-1301Map/2ce942ab-2647-5382-8da7-8709bcac8da5"
T = "".join(open(f, errors="ignore").read() for f in [P + ".jsonl"] + glob.glob(P + "/tool-results/*.txt"))
for n, g in (("t_shadrach", "B1tsnicMRq3EF9l0ybrX"), ("t_abednego", "1M4Mix19ql3bVSTSz5Cx")):
    u = re.findall(r'https://elevenlabsusercontent[^"\\ ]*%s/content\.mp3\?Expires[^"\\ ]*' % g, T)[0]
    subprocess.run(["curl", "-sSf", "-o", "raw/%s.mp3" % n, u.replace("\\u0026", "&")], check=True)
