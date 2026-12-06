import json, popup
mk = json.load(open('/home/claude/tts/case2_voix.wav.json')); O = .4
S = lambda i: mk[i][1] + O; E = lambda i: mk[i][2] + O
sc = dict(popup.CASE2)
tx = dict(sc["texts"]); tx["hook"] = ("On t'a menti\nsur le Père Noël…", popup.lora(88, False, 700), (255, 244, 236)); sc["texts"] = tx
sc["case_y"] = 180; sc["hook_y"] = 360
sc["t"] = dict(open=2.6, y1931=E(1) - 1.0, flip=S(3) - .2, a=S(3) + 2.0, b=S(3) + 3.4, sub=S(4) + 1.6)
sc["story"] = [(3.1, E(0) + .2, "ce n'est pas Coca-Cola qui l'a inventé !", 620), (S(1), E(1) + .2, mk[1][0]), (S(2), E(2) + .2, mk[2][0]),
               (S(3), E(3) + .2, mk[3][0], 640), (S(4), E(4) + .3, mk[4][0], 640)]
sc["story_y"] = 600; sc["y1931_y"] = 900
sc["dur"] = E(4) + 1.6
popup.make_voiced(sc, '/home/claude/tts/case2_voix.wav', O, 'case2_voix')
print(sc["t"], sc["dur"])
