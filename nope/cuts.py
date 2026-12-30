"""Run once inside Blender: writes the list of shots and the pictures each one owns -> out/cuts.json"""
import sys, json; sys.path.insert(0, "/home/user/1301Map/nope")
import scene8, play, os
sys.modules["scene8"]; t = play.table(); os.makedirs("/home/user/1301Map/nope/out", exist_ok=True); json.dump([[n, a, b] for n, a, b, _ in t], open("/home/user/1301Map/nope/out/cuts.json", "w"))
print("CUTS", len(t), "pictures", play.NF, "short:", [(n, round((b - a) / 24, 2)) for n, a, b, _ in t if b - a < 12], "long:", [(n, round((b - a) / 24, 1)) for n, a, b, _ in t if b - a > 72])
