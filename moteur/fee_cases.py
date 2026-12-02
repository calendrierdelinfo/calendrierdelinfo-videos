"""Illustrations + configs des cases 1, 2, 4 (calendrier de l'Avent des faits magiques)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
from advent import font, PINK, GOLD, CREAM

ROSE = (255, 150, 196, 255); GOLDA = (255, 210, 120, 255); WHITE = (255, 255, 255, 255)


def lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


# ---------------------------------------------------------------- case 1 : lettre au Pere Noel
def envelope(mix, lt):
    s = 640
    im = Image.new("RGBA", (s, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 40, 90, s - 40, 440
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(255, 246, 236, 255), outline=(240, 200, 215, 255), width=5)
    d.polygon([(x0 + 6, y1 - 6), (s / 2, 270), (x1 - 6, y1 - 6)], fill=(250, 232, 222, 255))
    # flap opens with mix
    fy = 270 - 330 * mix
    d.polygon([(x0 + 4, y0 + 4), (s / 2, fy), (x1 - 4, y0 + 4)], fill=(255, 236, 228, 255), outline=(240, 200, 215, 255))
    # heart seal
    hx, hy, r = s / 2, (fy + y0) / 2 + 40 * (1 - mix), 26
    if mix < .6:
        d.ellipse([hx - 2 * r, hy - r, hx, hy + r], fill=(230, 60, 110, 255)); d.ellipse([hx, hy - r, hx + 2 * r, hy + r], fill=(230, 60, 110, 255))
        d.polygon([(hx - 2 * r + 3, hy + 6), (hx + 2 * r - 3, hy + 6), (hx, hy + 2.4 * r)], fill=(230, 60, 110, 255))
    # stamp
    d.rectangle([x1 - 120, y0 + 25, x1 - 30, y0 + 125], fill=(255, 200, 215, 255), outline=(200, 90, 140, 255), width=4)
    f = font(22); d.text((x1 - 113, y0 + 55), "PÔLE", font=f, fill=(170, 40, 100)); d.text((x1 - 110, y0 + 80), "NORD", font=f, fill=(170, 40, 100))
    f = font(30); d.text((x0 + 60, y1 - 120), "Père Noël", font=f, fill=(150, 60, 100))
    d.line([(x0 + 60, y1 - 70), (x0 + 300, y1 - 70)], fill=(220, 180, 200), width=4)
    # letter rising out of envelope when open
    if mix > .3:
        k = (mix - .3) / .7
        ly = y0 + 40 - 160 * k
        d.rounded_rectangle([x0 + 90, ly, x1 - 90, ly + 200], 12, fill=(255, 255, 255, 255), outline=(240, 210, 225, 255), width=3)
        for i in range(4):
            d.line([(x0 + 120, ly + 40 + i * 36), (x1 - 130 - (i % 2) * 60, ly + 40 + i * 36)], fill=(235, 190, 210), width=6)
    return im


def ds_console():
    w, h = 300, 340
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    body = (225, 228, 236, 255); edge = (170, 175, 190, 255)
    d.rounded_rectangle([20, 10, w - 20, 150], 22, fill=body, outline=edge, width=4)
    d.rounded_rectangle([60, 28, w - 60, 132], 8, fill=(40, 60, 120, 255))
    d.rounded_rectangle([70, 36, w - 70, 124], 6, fill=(110, 170, 255, 255))
    d.rectangle([40, 150, w - 40, 165], fill=edge)
    d.rounded_rectangle([20, 165, w - 20, 320], 22, fill=body, outline=edge, width=4)
    d.rounded_rectangle([90, 185, w - 90, 290], 8, fill=(40, 60, 120, 255))
    d.rounded_rectangle([98, 192, w - 98, 283], 6, fill=(150, 200, 255, 255))
    d.rectangle([38, 225, 74, 237], fill=(90, 90, 100, 255)); d.rectangle([50, 213, 62, 249], fill=(90, 90, 100, 255))
    for (x, y) in [(245, 218), (262, 235), (228, 235), (245, 252)]:
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(120, 120, 135, 255))
    return im


def wii_console():
    w, h = 320, 340
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, 120, 320], 18, fill=(250, 250, 252, 255), outline=(190, 195, 205, 255), width=4)
    d.rectangle([70, 70, 90, 210], fill=(215, 220, 230, 255))
    d.ellipse([72, 285, 88, 301], fill=(90, 200, 255, 255))
    d.rounded_rectangle([170, 60, 250, 320], 34, fill=(250, 250, 252, 255), outline=(190, 195, 205, 255), width=4)
    d.ellipse([195, 95, 225, 125], fill=(200, 205, 215, 255))
    d.rectangle([203, 150, 217, 190], fill=(200, 205, 215, 255)); d.rectangle([190, 163, 230, 177], fill=(200, 205, 215, 255))
    for k in range(4):
        d.ellipse([185 + k * 14, 290, 193 + k * 14, 298], fill=(90, 200, 255, 255) if k == 0 else (210, 215, 225, 255))
    return im


# ---------------------------------------------------------------- case 2 : Pere Noel en rouge avant Coca
def santa_frame(mix, lt):
    w, h = 600, 520
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, w - 10, h - 10], 20, fill=(200, 150, 70, 255))
    d.rounded_rectangle([34, 34, w - 34, h - 34], 12, fill=lerp((232, 214, 180), (255, 240, 232), mix) + (255,))
    sep = lambda c: lerp((150, 120, 90), c, mix) + (255,)
    cx, cy = w / 2, 300
    d.polygon([(cx - 150, cy + 190), (cx + 150, cy + 190), (cx + 80, cy - 40), (cx - 80, cy - 40)], fill=sep((215, 30, 45)))
    d.rectangle([cx - 150, cy + 165, cx + 150, cy + 190], fill=sep((255, 255, 255)))
    d.rectangle([cx - 10, cy - 30, cx + 10, cy + 165], fill=sep((255, 255, 255)))
    d.rectangle([cx - 135, cy + 95, cx + 135, cy + 120], fill=sep((40, 25, 20)))
    d.rectangle([cx - 22, cy + 92, cx + 22, cy + 123], fill=sep((240, 190, 60)))
    d.ellipse([cx - 62, cy - 150, cx + 62, cy - 30], fill=sep((255, 215, 190)))
    d.polygon([(cx - 85, cy - 75), (cx + 85, cy - 75), (cx + 55, cy + 40), (cx, cy + 70), (cx - 55, cy + 40)], fill=sep((255, 255, 255)))
    d.ellipse([cx - 30, cy - 112, cx - 16, cy - 98], fill=sep((40, 30, 30))); d.ellipse([cx + 16, cy - 112, cx + 30, cy - 98], fill=sep((40, 30, 30)))
    d.polygon([(cx - 75, cy - 130), (cx + 75, cy - 130), (cx + 120, cy - 215), (cx + 20, cy - 205)], fill=sep((215, 30, 45)))
    d.rectangle([cx - 80, cy - 145, cx + 80, cy - 120], fill=sep((255, 255, 255)))
    d.ellipse([cx + 108, cy - 232, cx + 142, cy - 198], fill=sep((255, 255, 255)))
    f = font(34); txt = "XIXe siècle"; tw = d.textlength(txt, font=f)
    d.rounded_rectangle([(w - tw) / 2 - 16, h - 92, (w + tw) / 2 + 16, h - 44], 10, fill=(120, 80, 40, 230))
    d.text(((w - tw) / 2, h - 88), txt, font=f, fill=(255, 235, 200))
    return im


def moon_gift():
    w, h = 340, 320
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([180, 10, 300, 130], fill=(255, 236, 170, 255)); d.ellipse([150, 0, 260, 110], fill=(0, 0, 0, 0))
    for (x, y) in [(60, 40), (120, 90), (40, 130)]:
        d.polygon([(x, y - 14), (x + 4, y - 4), (x + 14, y), (x + 4, y + 4), (x, y + 14), (x - 4, y + 4), (x - 14, y), (x - 4, y - 4)], fill=(255, 236, 170, 255))
    gift(d, 170, 230, 1.0, (120, 90, 220, 255))
    return im


def sun_gift():
    w, h = 340, 320
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = 250, 70
    for k in range(12):
        a = k / 12 * 6.283
        d.line([(cx + math.cos(a) * 55, cy + math.sin(a) * 55), (cx + math.cos(a) * 80, cy + math.sin(a) * 80)], fill=(255, 190, 60, 255), width=8)
    d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], fill=(255, 205, 80, 255))
    gift(d, 150, 230, 1.0, (240, 80, 120, 255))
    return im


def gift(d, cx, cy, s, col):
    d.rounded_rectangle([cx - 90 * s, cy - 60 * s, cx + 90 * s, cy + 80 * s], 14, fill=col)
    d.rounded_rectangle([cx - 100 * s, cy - 80 * s, cx + 100 * s, cy - 40 * s], 12, fill=lerp(col[:3], (255, 255, 255), .25) + (255,))
    d.rectangle([cx - 14 * s, cy - 80 * s, cx + 14 * s, cy + 80 * s], fill=GOLDA)
    for sx in (-1, 1):
        d.ellipse([cx + sx * 40 * s - 32 * s, cy - 120 * s, cx + sx * 40 * s + 32 * s, cy - 78 * s], fill=GOLDA)


# ---------------------------------------------------------------- case 4 : rennes femelles
def reindeer(d, x, y, s, col, antler_dy=0.0, antler_a=255, female=False):
    c = col + (255,)
    d.ellipse([x - 120 * s, y - 50 * s, x + 110 * s, y + 55 * s], fill=c)
    for lx in (-85, -55, 50, 80):
        d.rounded_rectangle([x + lx * s - 9 * s, y + 30 * s, x + lx * s + 9 * s, y + 140 * s], int(6 * s), fill=c)
    d.polygon([(x + 70 * s, y - 30 * s), (x + 110 * s, y - 30 * s), (x + 150 * s, y - 120 * s), (x + 120 * s, y - 130 * s)], fill=c)
    d.ellipse([x + 110 * s, y - 165 * s, x + 200 * s, y - 115 * s], fill=c)
    d.ellipse([x + 186 * s, y - 150 * s, x + 206 * s, y - 130 * s], fill=(230, 60, 80, 255) if female else c)
    d.ellipse([x + 150 * s, y - 155 * s, x + 162 * s, y - 143 * s], fill=(40, 20, 30, 255))
    if antler_a > 5:
        ac = (255, 225, 170, int(antler_a))
        ay = antler_dy
        for sx in (-1, 1):
            bx, by = x + 140 * s + sx * 8 * s, y - 160 * s + ay
            pts = [(bx, by), (bx - 20 * s + sx * 10 * s, by - 70 * s), (bx - 50 * s + sx * 25 * s, by - 130 * s)]
            d.line(pts, fill=ac, width=int(10 * s), joint="curve")
            for (px, py), L in zip(pts[1:], (40, 32)):
                d.line([(px, py), (px + 30 * s, py - L * s)], fill=ac, width=int(8 * s))
                d.line([(px, py), (px - 35 * s, py - L * .6 * s)], fill=ac, width=int(7 * s))


def reindeer_pair(mix, lt):
    w, h = 700, 520
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # male (left): antlers fall with mix
    reindeer(d, 150, 330, .85, (150, 95, 70), antler_dy=mix * 260, antler_a=255 * (1 - mix ** 2))
    # female (right): keeps antlers, glows
    reindeer(d, 430, 330, .85, (190, 120, 95), female=True)
    f = font(40)
    d.text((95, 450), "Mâle", font=f, fill=(255, 235, 245)); d.text((385, 450), "Femelle", font=f, fill=(255, 220, 120))
    im.alpha_composite(lay)
    return im


def calendar_1():
    w, h = 320, 320
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 40, 280, 300], 24, fill=WHITE, outline=(230, 180, 205, 255), width=5)
    d.rounded_rectangle([40, 40, 280, 110], 24, fill=(230, 60, 100, 255)); d.rectangle([40, 85, 280, 110], fill=(230, 60, 100, 255))
    for x in (100, 220): d.rounded_rectangle([x - 8, 20, x + 8, 60], 6, fill=(180, 180, 190, 255))
    f = font(44); d.text((112, 52), "DÉC.", font=f, fill=(255, 255, 255))
    f = font(150); tw = d.textlength("1", font=f); d.text(((w - tw) / 2, 105), "1", font=f, fill=(200, 40, 90))
    return im


def alarm_clock():
    w, h = 320, 320
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, r = 160, 175, 115
    for sx in (-1, 1): d.ellipse([cx + sx * 80 - 40, 35, cx + sx * 80 + 40, 95], fill=(240, 80, 120, 255))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 80, 120, 255)); d.ellipse([cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18], fill=WHITE)
    d.line([(cx, cy), (cx, cy - 70)], fill=(60, 30, 50, 255), width=10); d.line([(cx, cy), (cx + 52, cy + 8)], fill=(60, 30, 50, 255), width=10)
    for k in range(3):
        d.arc([cx + 120 + k * 18 - 30, 60 - k * 10, cx + 150 + k * 18, 120 - k * 10], 290, 30, fill=(255, 200, 90, 255), width=6)
    f = font(36); d.text((cx - 22, cy + 30), "24", font=f, fill=(200, 40, 90))
    return im


TOP = ("Calendrier de l'Avent\ndes faits magiques", 60, CREAM, PINK)

CASES = {
    1: dict(base=dict(day=1, illus=envelope, glow=(255, 200, 225), open_key="Il", mix_key="répond", q_key="flashback",
                      counter_spec=("million", 1000000, "+ lettres"),
                      question=dict(a="Nintendo DS", b="Wii", a_key="DS", b_key="Wii", art_a=ds_console, art_b=wii_console),
                      texts=dict(top=TOP, hook=("Case n°1", 64, GOLD),
                                 title=("Le Père Noël a un vrai\nbureau de poste... en France", 64, (255, 255, 255), PINK),
                                 lab_a=("Libourne", 56, GOLD), lab_b=("depuis 1962", 56, (255, 200, 225)),
                                 q_top=("Flashback 2012", 92, (255, 255, 255), PINK), q_main=("Tu voulais quoi à Noël ?", 66, GOLD, (255, 150, 90)),
                                 next=("Case n°2 juste après", 50, CREAM, PINK))),
            script="Attends… le Père Noël a un vrai bureau de poste… en France ! Il est à Libourne, en Gironde, et depuis 1962, il répond aux lettres des enfants. Plus d'un million par an ! Petit flashback : à Noël 2012, tu voulais la DS ou la Wii ? Dis-le en commentaire, et abonne-toi pour la case deux !"),
    2: dict(base=dict(day=2, illus=santa_frame, glow=(255, 120, 120), open_key="Il", mix_key="rouge", q_key="toi,",
                      question=dict(a="Le 24\nau soir", b="Le 25\nau matin", a_key="24", b_key="25", art_a=moon_gift, art_b=sun_gift),
                      texts=dict(top=TOP, hook=("Case n°2", 64, GOLD),
                                 title=("Le Père Noël en rouge ?\nPas grâce à Coca-Cola !", 64, (255, 255, 255), PINK),
                                 lab_a=("Bien avant 1931", 52, GOLD), lab_b=("déjà en rouge", 52, (255, 140, 150)),
                                 q_top=("Et toi ?", 100, (255, 255, 255), PINK), q_main=("Tes cadeaux, tu les ouvres...", 64, GOLD, (255, 150, 90)),
                                 next=("Case n°3 juste après", 50, CREAM, PINK))),
            script="Attends… le Père Noël en rouge, ce n'est pas Coca-Cola qui l'a inventé ! Il portait déjà du rouge bien avant leurs pubs de 1931. La marque a juste rendu ce look célèbre partout. Et toi, tu ouvres tes cadeaux le 24 au soir, ou le 25 au matin ? Dis-le en commentaire, et abonne-toi pour la case trois !"),
    4: dict(base=dict(day=4, illus=reindeer_pair, glow=(255, 210, 140), open_key="Les", mix_key="perdent", q_key="toi,",
                      question=dict(a="Dès le\n1er décembre", b="Au dernier\nmoment", a_key="premier", b_key="dernier", art_a=calendar_1, art_b=alarm_clock),
                      texts=dict(top=TOP, hook=("Case n°4", 64, GOLD),
                                 title=("Les rennes du Père Noël\nsont sûrement des filles !", 64, (255, 255, 255), PINK),
                                 lab_a=("perd ses bois", 48, (255, 220, 235)), lab_b=("les garde !", 48, GOLD),
                                 q_top=("Et toi ?", 100, (255, 255, 255), PINK), q_main=("Ton sapin, tu le décores...", 64, GOLD, (255, 150, 90)),
                                 next=("Demain : case n°5", 50, CREAM, PINK))),
            script="Attends… les rennes du Père Noël sont sûrement des filles ! Les mâles perdent leurs bois avant Noël, mais les femelles les gardent tout l'hiver. Girl power ! Et toi, tu décores ton sapin dès le premier décembre, ou au dernier moment ? Dis-le en commentaire, et abonne-toi pour la case cinq !"),
}

if __name__ == "__main__":
    # preview illustrations
    from PIL import Image as I
    sheet = I.new("RGBA", (2400, 1300), (60, 20, 50, 255))
    items = [envelope(0, 0), envelope(1, 0), santa_frame(0, 0), santa_frame(1, 0), reindeer_pair(0, 0), reindeer_pair(1, 0),
             ds_console(), wii_console(), moon_gift(), sun_gift(), calendar_1(), alarm_clock()]
    for i, it in enumerate(items):
        it.thumbnail((380, 380)); sheet.alpha_composite(it, ((i % 6) * 400 + 10, (i // 6) * 640 + 40))
    sheet.save("illus_preview.png")
    for k, c in CASES.items(): print(k, len(c["script"]))
