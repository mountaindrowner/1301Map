import sys; sys.path.insert(0, "/home/user/1301Map/nope")
from people import *
a = sys.argv[sys.argv.index("--") + 1:]; print("made", [make(n) for n in a or WHO])
