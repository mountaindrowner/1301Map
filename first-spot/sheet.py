"""Pictures from the full drawing, spread over every shot: python sheet.py part,part [per shot]  -> out/looks/final_<first part>.jpg"""
import os, sys
HERE = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, HERE)
import cv2, numpy as np, story
T, per = [], int(sys.argv[2]) if len(sys.argv) > 2 else 4
names = sys.argv[1].split(",")
for nm in names:
    s = story.build(story.NAMES.index(nm)); n = int(round(s.duration * 24)); ts = [t for t, _ in s.cuts] + [s.duration]
    for a, b in zip(ts, ts[1:]):
        for k in range(per):
            f = max(1, min(n, int(round((a + (b - a) * (k + .5) / per) * 24)) + 1))
            im = cv2.imread(HERE + "/out/final/%s/frames/%04d.png" % (nm, f))
            im = np.zeros((720, 1280, 3), np.uint8) if im is None else im
            im = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(im, "%s %d" % (nm, f), (4, 14), 1, 1, (0, 255, 255), 1); T.append(im)
while len(T) % 4: T.append(T[0] * 0)
cv2.imwrite(HERE + "/out/looks/final_%s.jpg" % names[0], np.vstack([np.hstack(T[k:k + 4]) for k in range(0, len(T), 4)]))
