import json, popup
from PIL import ImageFont
mk = json.load(open('/home/claude/tts/case2_voix.wav.json')); O = .4
S = lambda i: mk[i][1] + O; E = lambda i: mk[i][2] + O
sc = dict(popup.CASE2)
tx = dict(sc["texts"]); tx["hook"] = ("On t'a menti\nsur le Père Noël…", popup.lora(88, False, 700), (255, 244, 236)); sc["texts"] = tx
sc["case_y"] = 180; sc["hook_y"] = 360
sc["t"] = dict(open=3.0, y1931=E(2) - 1.0, flip=S(4) - .2, a=S(4) + 2.0, b=S(4) + 3.4, sub=S(5) + 1.6)
sc["story"] = [(3.5, E(1), "ce n'est pas Coca-Cola qui l'a inventé !", 620), (S(2), E(2) + .2, mk[2][0]), (S(3), E(3) + .2, mk[3][0]),
               (S(4), E(4) + .2, mk[4][0], 640), (S(5), E(5) + .3, mk[5][0], 640)]
sc["story_y"] = 600; sc["y1931_y"] = 900
sc["dur"] = E(5) + 1.6
popup.make_voiced(sc, '/home/claude/tts/case2_voix.wav', O, 'case2_voix')
print(sc["t"], sc["dur"])
