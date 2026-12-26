"""Enlarge every PNG in a folder to WxH:  python upscale.py <folder> 1080x1920"""
import glob
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2

w, h = map(int, sys.argv[2].split("x"))


def one(p):
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if a.shape[1] != w:
        a = cv2.resize(a, (w, h), interpolation=cv2.INTER_LANCZOS4)
        a = cv2.addWeighted(a, 1.25, cv2.GaussianBlur(a, (0, 0), 1.2), -0.25, 0)
        cv2.imwrite(p, a)


with ThreadPoolExecutor(2) as ex:
    list(ex.map(one, sorted(glob.glob(sys.argv[1] + "/*.png"))))
