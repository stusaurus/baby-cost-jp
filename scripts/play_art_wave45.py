"""Hand-designed original vignettes for the 35 → 45 catalog wave."""
from random import Random
ink='#674a3e'; coral='#d98975'; blush='#e7a996'; peach='#f6c6a3'; teal='#659e95'; gold='#e8bf72'; paper='#fffcf1'; deep='#524458'
def path(d,f='none',w=4,s=ink): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def ell(x,y,rx,ry,f,s='none',w=0): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{s}" stroke-width="{w}"/>'
def g(x,y,r,content): return f'<g transform="translate({x} {y}) rotate({r})">{content}</g>'
def r(x,y,w,h,rr,f): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rr}" fill="{f}" stroke="{ink}" stroke-width="4"/>'
def face(openmouth=False):
    return ell(0,0,42,44,peach,ink,4)+path('M-33 -23Q-12 -22 -7 -40Q11 -26 34 -22','none',3)+ell(-16,0,2,3,ink)+ell(16,0,2,3,ink)+ell(-23,10,8,4,blush)+ell(23,10,8,4,blush)+(ell(0,15,9,11,coral,ink,3) if openmouth else path('M-9 14Q0 23 9 14','none',3))
def hands(f=peach):
    return path('M-69 34Q-55 32 -40 5L-13 -17Q-4 -20 0 -13L-12 1L13 -8Q24 -9 24 -1Q21 7 9 11L20 12Q29 15 24 21L10 24Q14 31 7 34L-15 39L-42 57H-69Z',f)
def cup(f):
    return ell(0,56,52,8,'#bb9a73')+path('M-47 -23L-35 53Q0 69 35 53L47 -23Z',f)+ell(0,-23,47,13,paper,ink,4)+path('M-26 1L-19 40','none',3,paper)
def arrow(d): return path(d,'none',3,'#8b6e51')
def book(x,y,a,col=teal):
    return g(x,y,a,path('M-109 -57Q-56 -70 0 -40Q56 -70 109 -57V54Q47 50 0 70Q-47 50 -109 54Z',col)+path('M-101 -59Q-51 -73 0 -44Q52 -73 101 -59V43Q53 44 0 62Q-53 44 -101 43Z',paper)+path('M0 -44V62','none',3))
assets={
'bold-shapes':(book(237,139,-6)+g(237,139,-6,ell(-54,-1,24,23,deep)+path('M22 -29L22 30M38 -32L38 25M54 -34L54 22M70 -35L70 20M86 -35L86 18','none',7,deep))+arrow('M104 62l-14 -10m22 -2l-8 -15M377 196l12 12m-1 -26l19 6'),'#ebd9b7'),
'soft-lips':(g(171,135,-9,face())+g(306,126,9,face(True))+arrow('M223 113Q238 91 256 109m-12 -11l13 11l-14 4M257 164Q243 181 224 167m13 4l-13 -4l6 12'), '#eed9be'),
'tummy-face':(path('M65 196Q204 205 427 189','none',3,'#a98165')+path('M176 197Q152 180 157 161Q160 149 181 146L211 137Q248 133 253 161Q260 178 246 195Z',teal)+path('M158 170L136 180Q127 188 146 193L179 188',gold)+g(264,152,-12,face())+path('M230 183L253 194L280 193Q291 197 280 200H256L230 195',peach)+g(375,145,-21,face())+arrow('M311 118q17 -12 27 -5'),'#e9dabf'),
'follow-the-move':(g(194,141,-12,path('M-66 25L-69 -18Q-66 -30 -54 -24L-26 -9L-14 -47Q-8 -58 6 -49L26 -31Q32 -22 24 -15L9 -14L2 27Q-7 54 -37 53Z',teal)+path('M-55 -23L-74 -34Q-88 -29 -84 -19L-62 -8M-13 -45L-11 -68Q-1 -78 11 -65L17 -52',peach))+g(327,153,-34,hands())+arrow('M192 62l-7 -15m-16 18l-14 -10M244 122q17 -16 34 -10'),'#ebd7bb'),
'hand-handoff':(g(177,150,-11,hands())+f'<g transform="translate(306 165) scale(-1 1)">{hands("#e4ae86")}</g>'+g(235,118,-13,ell(0,0,29,26,coral,ink,4)+path('M-24 1Q0 15 23 -5','none',4,paper))+arrow('M193 89Q230 54 272 79m-15 -2l15 2l-9 -13'),'#e3dbbb'),
'rolling-toy':(arrow('M85 188H394M104 115h47m-29 14h35m-53 12h40')+path('M164 153L194 148L219 102Q229 93 262 93Q301 93 323 146L355 154Q364 161 362 178L159 178Z',teal)+path('M221 145L238 111L266 112L287 146Z',paper)+ell(205,181,21,21,deep,ink,4)+ell(315,181,21,21,deep,ink,4)+ell(205,181,7,7,gold)+ell(315,181,7,7,gold),'#e7dbbc'),
'flip-board':(book(241,143,-7,coral)+g(241,143,-7,r(24,-28,59,63,6,gold)+path('M25 -28V30L10 13V-45Z',teal)+ell(53,4,14,14,coral)+path('M51 -4Q57 -16 65 -13','none',3)+arrow('M77 -39Q61 -60 43 -52m9 -7l-9 7l12 2')),'#ecdbc3'),
'tip-the-cup':(g(150,150,74,cup(coral))+g(328,139,0,cup(teal))+arrow('M205 87Q247 55 288 83m-17 -5l17 5l-9 -14'),'#eadabf'),
'pretend-snack':(g(187,127,0,ell(-30,-30,17,18,gold,ink,4)+ell(30,-30,17,18,gold,ink,4)+ell(0,47,36,37,gold,ink,4)+ell(0,0,45,37,gold,ink,4)+ell(0,9,22,16,peach)+ell(-15,-5,4,4,ink)+ell(15,-5,4,4,ink)+ell(0,7,6,4,ink)+path('M-8 15Q0 23 8 15','none',3))+g(316,169,-16,hands())+path('M240 106q2 -8 8 -1q6 -8 10 1q0 7 -10 13q-9 -5 -8 -13Z',coral,2),'#eddac0'),
'shape-homes':(g(240,158,-9,path('M-126 -43H127L135 42L120 53H-124L-136 39Z',teal)+ell(-65,2,31,29,'#4e7f76',ink,4)+r(15,-24,64,58,5,'#4e7f76'))+g(290,75,17,r(-26,-25,52,50,6,gold))+g(126,116,-16,ell(0,0,24,24,coral,ink,4))+arrow('M306 102Q327 121 309 134m5 -14l-5 14l17 -3'),'#e4dcbc'),
}
def expanded_vignette(name):
    """Return an original SVG if the motif belongs to the illustrated wave."""
    if name not in assets:
        return None
    art, floor = assets[name]
    rng=Random(name)
    dots=''.join(ell(rng.randrange(20,460),rng.randrange(20,260),1.2,1.2,'#b78d73') for _ in range(36))
    mat=path('M22 201Q112 183 182 203T456 196V255H22Z',floor,0)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 280"><rect width="480" height="280" rx="24" fill="#fff3df"/>{mat}<g opacity=".33">{dots}</g>{ell(240,140,153,100,"#fffcf2")}{art}{path("M34 44q7 -6 14 0q-7 6 -14 0m396 194q7 -6 14 0q-7 6 -14 0","none",2,"#ba9e82")}</svg>\n'
    return svg
