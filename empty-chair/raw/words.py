# Word times (seconds, before the 1.4x speed-up) exactly as ElevenLabs returned them.
A = """In 0 .163|this .221 .406|town, .476 1.033|there's 1.207 1.463|always 1.509 1.834|one 1.904 2.148|empty 2.206 2.496|chair 2.554 2.844|at 2.891 2.949|the 2.995 3.065|table. 3.111 3.622
The 3.796 3.936|whole 3.994 4.261|town 4.296 4.574|eats 4.644 4.841|together 4.876 5.271|every 5.364 5.631|night, 5.712 6.107|and 6.235 6.409|nobody's 6.49 6.92|allowed 6.954 7.221|to 7.245 7.303|touch 7.361 7.616|that 7.686 7.872|chair. 7.93 8.464
Kevin 9.276 9.59|put 9.636 9.776|his 9.81 9.892|backpack 9.95 10.437|on 10.519 10.612|it 10.658 10.728|once. 10.797 11.355
We 11.796 11.935|never 11.993 12.179|found 12.249 12.492|the 12.527 12.597|backpack. 12.643 13.386
The 13.711 13.827|lunch 13.886 14.118|lady 14.176 14.396|guards 14.478 14.814|it 14.86 14.93|with 14.965 15.104|a 15.151 15.174|ladle. 15.255 15.743
She 16.254 16.405|doesn't 16.463 16.753|miss. 16.799 17.322
I 17.647 17.705|figured 17.833 18.111|it 18.146 18.204|was 18.239 18.343|for 18.39 18.494|somebody 18.541 18.936|important. 18.994 19.632
A 19.876 19.957|king. 20.05 20.573
A 20.723 20.805|celebrity. 20.874 21.606
The 21.989 22.105|guy 22.152 22.326|who 22.36 22.453|invented 22.523 22.883|ranch. 22.964 23.533
Definitely 23.858 24.45|not 24.508 24.682|me. 24.741 25.205
I'm 25.588 25.82|new. 25.913 26.412
I 26.854 26.923|eat 27.039 27.19|on 27.248 27.318|the 27.364 27.434|curb. 27.48 28.189"""
B = """But 0 .186|one .244 .406|night .441 .65|I .708 .731|snuck .824 1.068|over 1.126 1.289|to 1.335 1.382|look, 1.44 1.846
and 2.125 2.276|the 2.322 2.392|chair 2.426 2.67|had 2.728 2.844|a 2.891 2.926|name 2.984 3.228|on 3.274 3.402|it. 3.448 3.75
It 4.191 4.319|was 4.365 4.458|mine. 4.54 5.201
I 5.805 5.851|said, 5.968 6.432
"How 7.245 7.558|long 7.628 7.895|has 7.976 8.127|this 8.185 8.348|been 8.429 8.638|here?" 8.719 9.183
She 9.787 9.927|said, 9.996 10.484"""
C = """So 0 .163|I .244 .267|sat .36 .569|down. .627 1.091
And 1.474 1.637|before 1.683 1.974|I 2.02 2.043|even 2.159 2.368|took 2.403 2.577|a 2.612 2.647|bite, 2.694 3.146|they 3.39 3.553|pulled 3.622 3.889|up 3.936 4.04|another 4.098 4.377|empty 4.435 4.679|chair. 4.737 5.201
Crossroads 5.712 6.351|Youth. 6.397 6.861
There's 7.245 7.512|a 7.546 7.57|place 7.605 7.86|for 7.895 8.011|you. 8.081 8.452"""


def parse(t):
    out = []
    for line in t.split("\n"):
        out.append([(w[0], float(w[1]), float(w[2])) for w in (x.rsplit(" ", 2) for x in line.split("|"))])
    return out


A, B, C = parse(A), parse(B), parse(C)
