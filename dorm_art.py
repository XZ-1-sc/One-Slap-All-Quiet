"""Pixel scenery for the three hiding places in the dormitory."""

import math


def _rect(c, x1, y1, x2, y2, color, tags=()):
    c.create_rectangle(x1, y1, x2, y2, fill=color, outline="", tags=tags)


def _poly(c, points, color, tags=()):
    c.create_polygon(*points, fill=color, outline="", tags=tags)


def _window(c, day):
    # The dawn outside changes through the week.
    skies = [
        ("#416784", "#788fa1", "#b7afb0", "#f0d7a0"),
        ("#4b647e", "#8a8ba6", "#c59d9d", "#f7d29c"),
        ("#456b79", "#72918d", "#afb3a2", "#ead9a4"),
        ("#4b647e", "#9287a1", "#d0a4a1", "#ffe0a5"),
        ("#476681", "#8b93a0", "#d9b69e", "#ffe5a6"),
    ]
    sky, haze, horizon, sun = skies[(day - 1) % len(skies)]
    _rect(c, 373, 157, 600, 274, "#142534")
    _rect(c, 379, 162, 594, 265, sky)
    _rect(c, 379, 193, 594, 228, haze)
    _rect(c, 379, 228, 594, 265, horizon)
    sx = 511 + (day - 1) * 5
    _poly(c, (sx-11, 203, sx-6, 203, sx-6, 198, sx+6, 198, sx+6, 203,
              sx+11, 203, sx+11, 217, sx+6, 217, sx+6, 221, sx-6, 221,
              sx-6, 217, sx-11, 217), sun)
    for x, y, width in [(395, 183, 31), (407, 179, 10), (558, 191, 25),
                        (462, 213, 22), (453, 216, 39)]:
        _rect(c, x, y, x+width, y+3, "#a9b7bb")
    for x, y, width in [(379, 242, 24), (403, 228, 26), (429, 237, 32),
                        (461, 245, 33), (494, 234, 21), (515, 245, 35),
                        (550, 224, 24), (574, 236, 20)]:
        _rect(c, x, y, x+width, 265, "#566a7b")
        for wx in range(x+4, x+width-3, 9):
            _rect(c, wx, y+6, wx+3, y+11, "#a7a49a")
    _rect(c, 482, 162, 489, 266, "#294053")
    _rect(c, 379, 222, 594, 227, "#354b5e")
    _rect(c, 367, 265, 606, 273, "#788f99")
    _rect(c, 370, 273, 603, 277, "#233747")


def _bed(c, awake):
    # A sleeping student under a rumpled, striped duvet on the loft bed.
    dark, frame, edge = "#192c38", "#627f88", "#a0afa8"
    _rect(c, 62, 217, 72, 409, frame)
    _rect(c, 62, 217, 65, 409, edge)
    _rect(c, 305, 215, 315, 409, frame)
    _rect(c, 305, 215, 308, 409, edge)
    _rect(c, 69, 305, 309, 315, dark)
    _rect(c, 67, 282, 310, 302, "#819ca0")
    _rect(c, 67, 282, 310, 287, "#afbbb4")
    _rect(c, 62, 299, 315, 308, frame)
    _rect(c, 62, 299, 315, 302, edge)
    _poly(c, (75,279, 77,268, 85,265, 119,265, 131,271, 136,280),
          "#cad0bd")
    y = 244 if awake else 256
    _rect(c, 95, y+4, 123, y+24, "#d9a88a")
    _rect(c, 90, y, 116, y+8, "#232f3c")
    _rect(c, 88, y+5, 102, y+16, "#232f3c")
    _rect(c, 114, y+11, 120, y+14, "#392e37")
    if awake:
        _rect(c, 114, y+9, 120, y+13, "#f2e1b9")
        _rect(c, 117, y+9, 120, y+13, "#392e37")
        _rect(c, 120, y+18, 124, y+21, "#845f5c")
        _poly(c, (124,271, 124,257, 136,256, 151,266, 158,278), "#56858a")
    else:
        for x, y, s in [(117,243,2), (129,231,3)]:
            _poly(c, (x,y, x+3*s,y, x+3*s,y+s, x+s,y+3*s,
                      x+3*s,y+3*s, x+3*s,y+4*s, x,y+4*s,
                      x,y+3*s, x+2*s,y+s, x,y+s), "#96b8bc")
    _poly(c, (119,274, 130,274, 130,266, 140,266, 140,260, 171,260,
              171,256, 203,256, 203,260, 252,260, 252,265, 276,265,
              276,273, 291,273, 291,298, 127,298, 127,284, 119,284),
          "#48777c")
    for x, top in [(146,262), (185,258), (224,262), (263,267)]:
        _poly(c, (x,top, x+7,top, x+3,278, x+9,298, x+3,298, x-3,278),
              "#76a09b")
    _rect(c, 71, 244, 86, 249, frame)
    _rect(c, 264, 246, 308, 251, frame)
    for x in (266, 293):
        _rect(c, x, 288, x+5, 420, frame)
        _rect(c, x, 288, x+2, 420, edge)
    for y in range(316, 414, 24):
        _rect(c, 270, y, 294, y+4, frame)
    # Slippers left where the student climbed in.
    for x, y in ((77,409), (91,417)):
        _rect(c, x, y, x+21, y+6, "#729395")
        _rect(c, x+2, y-3, x+12, y+2, "#97aca4")


def _desk(c):
    _rect(c, 359, 316, 369, 416, "#6b7678")
    _rect(c, 577, 316, 587, 416, "#6b7678")
    _rect(c, 368, 324, 579, 333, "#48555d")
    _rect(c, 349, 310, 597, 320, "#a2917f")
    _rect(c, 349, 310, 597, 314, "#c1b29a")
    # Adjustable lamp and pool of morning light on the desk.
    _rect(c, 374, 306, 402, 310, "#9da9a0")
    _poly(c, (383,307, 383,290, 395,277, 398,280, 388,293, 388,307), "#869b99")
    _poly(c, (393,276, 402,273, 411,279, 414,285, 395,285), "#9eaf95")
    _rect(c, 395, 284, 414, 287, "#e5c88d")
    # A stack of textbooks and a ring-handled mug.
    for x, y, width, color in ((441,304,50,"#858c89"), (447,298,47,"#7eacaa"),
                                (438,292,47,"#ac8d86")):
        _rect(c, x, y, x+width, y+6, color)
        _rect(c, x+3, y+2, x+width-2, y+4, "#b7b5a7")
    _rect(c, 524, 293, 541, 310, "#9eaba8")
    _rect(c, 541, 296, 547, 305, "#9eaba8")
    _rect(c, 541, 298, 545, 302, "#344b59")
    _rect(c, 526, 293, 539, 296, "#55616a")
    _rect(c, 547, 324, 577, 352, "#797c75")
    _rect(c, 557, 330, 568, 333, "#b2ae99")


def _storage(c):
    # Wall shelf with books and a leafy plant, above the laundry cartons.
    _rect(c, 670, 241, 887, 249, "#a29985")
    for x in (691, 862):
        _poly(c, (x,249, x+13,249, x,263), "#647579")
    x = 685
    for w,h,color in [(12,38,"#819b97"), (10,32,"#a58b7d"), (17,44,"#71899c"),
                      (9,40,"#b7aa92"), (15,30,"#839293")]:
        _rect(c, x, 241-h, x+w, 241, color)
        _rect(c, x+2, 235, x+w-2, 237, "#d0c1a8")
        x += w+3
    _rect(c, 834, 216, 838, 230, "#7b9c87")
    _poly(c, (835,219, 820,210, 816,202, 825,202, 835,210), "#7f9f87")
    _poly(c, (836,214, 837,202, 846,195, 850,196, 847,206), "#91ac91")
    _poly(c, (837,224, 847,213, 857,213, 854,219, 846,224), "#71958a")
    _poly(c, (824,223, 849,223, 846,241, 828,241), "#ad8c78")
    _rect(c, 822, 222, 851, 226, "#c1a087")
    for x, y, w, h in [(800,357,87,55), (809,321,67,35), (676,373,61,40)]:
        _rect(c, x, y, x+w, y+h, "#9c8474")
        _rect(c, x, y, x+w, y+5, "#b39b83")
        _rect(c, x+w-12, y+5, x+w, y+h, "#7f7269")
        _rect(c, x+w//2-5, y, x+w//2+5, y+13, "#d1b593")
        _rect(c, x+8, y+h-14, x+24, y+h-8, "#c7b7a0")


def draw_room(c, day, awake=False):
    """Draw the static dormitory from (32, 146) to (928, 454)."""
    _rect(c, 32, 146, 928, 454, "#223545")
    _rect(c, 36, 150, 924, 373, "#344b59")
    _rect(c, 36, 342, 924, 374, "#304552")
    _rect(c, 36, 372, 924, 379, "#526570")
    _rect(c, 36, 379, 924, 450, "#394e59")
    for y in (390, 414, 442):
        _rect(c, 36, y, 924, y+2, "#304450")
    for x, y1, y2 in [(187,380,390), (551,380,390), (389,392,414),
                        (829,392,414), (123,416,442), (627,416,442)]:
        _rect(c, x, y1, x+2, y2, "#304450")
    for x1, x2 in [(58,322), (347,603), (665,896)]:
        _poly(c, (x1,402, x2,402, x2+5,413, x1+10,413), "#293e49")
    _window(c, day)
    _bed(c, awake)
    _desk(c)
    _storage(c)


def draw_clock(c, x, y, scale=1, tags=()):
    """Draw a 48 × 44 alarm clock centered on (x, y) at scale 1."""
    def box(l, t, r, b, color):
        _rect(c, x+l*scale, y+t*scale, x+r*scale, y+b*scale, color, tags)

    def shape(points, color):
        coords = [(x if i % 2 == 0 else y) + v*scale for i,v in enumerate(points)]
        _poly(c, coords, color, tags)

    ink, brass, shine, face = "#273844", "#eda34e", "#ffcf79", "#ffeac0"
    for left in (-15, 9):
        box(left, 15, left+8, 22, ink)
        box(left+1, 16, left+7, 19, "#7c8987")
    shape((-21,-8,-24,-11,-22,-17,-15,-21,-9,-21,-6,-16), brass)
    shape((21,-8,24,-11,22,-17,15,-21,9,-21,6,-16), brass)
    box(-18,-20,-12,-17,shine)
    box(10,-20,16,-17,shine)
    box(-3,-18,3,-13,shine)
    shape((-12,-14, 12,-14, 19,-7, 19,9, 12,17, -12,17, -19,10,
           -19,-7), ink)
    shape((-11,-13, 11,-13, 17,-7, 17,8, 11,14, -11,14, -17,8,
           -17,-7), brass)
    shape((-8,-10, 8,-10, 13,-5, 13,6, 8,11, -8,11, -13,6,
           -13,-5), face)
    for l,t,r,b in [(-1,-9,1,-6),(9,0,12,2),(-1,8,1,10),(-12,0,-9,2)]:
        box(l,t,r,b,"#a58369")
    box(-1,-6,2,2,ink)
    box(0,0,8,3,ink)


def draw_spot(c, index, phase, progress):
    """Draw only the current moving target, on the 'motion' canvas layer."""
    if phase == "quiet":
        return
    x = (181, 480, 779)[index]
    t = min(1, max(0, progress))
    if phase == "open":
        dx = round(4 * math.sin(2*math.pi*t))
        dy = -round(3 * abs(math.sin(2*math.pi*t)))
        _rect(c, x-20, 424, x+21, 428, "#213744", "motion")
        draw_clock(c, x+dx, 403+dy, tags="motion")
        for sign in (-1, 1):
            l = x+dx+sign*(29 + round(3*t))
            _rect(c, l, 390+dy, l+5, 393+dy, "#eab775", "motion")
            _rect(c, l-sign*3, 384+dy, l-sign*3+4, 387+dy, "#eab775", "motion")
        return
    # An indistinct rustle for the clue; a stray sock for the false alarm.
    sway = round(4 * math.sin(4*math.pi*t))
    if phase == "fake":
        x += sway
        _poly(c, (x-10,397, x+5,397, x+5,411, x+15,411, x+19,416,
                  x+19,422, x-8,422, x-12,416), "#9caab4", "motion")
        _rect(c, x-11,398, x+6,402, "#c3c8c2", "motion")
        _rect(c, x-10,404, x+5,407, "#6b8695", "motion")
    for sign in (-1, 1):
        l = x+sign*(17 + abs(sway))
        _poly(c, (l,416, l+sign*5,409, l+sign*8,409, l+sign*3,416),
              "#9bbbbb", "motion")
