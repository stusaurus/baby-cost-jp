"""Ten original, deliberately literal parent-child picture-book illustrations."""
from random import Random
from scripts.play_art_wave45 import path,ell,g,r,face,hands,arrow,ink,coral,peach,teal,gold,paper
from scripts.play_art_wave55 import grown

sage='#658b79'
def scale(n,body):
    return f'<g transform="scale({n})">{body}</g>'
def kid(x,y,n=.68):
    return g(x,y,0,scale(n,face()))
def adult(x,y,n=.75,rotate=0):
    return g(x,y,rotate,scale(n,grown()))
def hand(x,y,turn=0,n=.7):
    return g(x,y,turn,scale(n,hands()))
def glasses():
    return r(-35,-12,29,21,8,'none')+r(6,-12,29,21,8,'none')+path('M-6-3Q0-8 6-3M-35-5h-9m79 0h9','none',3)
def holdbook(pattern):
    return r(-49,-43,99,86,8,'#aac7a7')+r(-42,-34,84,67,5,paper)+path(pattern,'none',7,'#537d71')
def rattle():
    return ell(-5,-16,29,30,gold,ink,3)+r(-14,13,17,42,8,'#98b6aa')+path('M-25-12q15-18 35-7m-21 26q11 3 21-1','none',3,'#fff3cb')
def bookwave():
    return path('M-48-31Q-18-39 0-23Q24-36 49-31V39Q22 33 0 48Q-24 35-48 41Z',paper,3)+path('M0-22v65','none',2)+g(-24,1,0,scale(.34,face()))+g(25,2,17,scale(.39,hands()))
def fold(opened):
    if opened:
        return path('M-65-34L49-38 62 27-51 37Z','#e7b490',3)+path('M-49-30L-36 33M32-35l13 63','none',3,paper)+path('M-10-32L4 33','none',2,'#b67867')
    return path('M-32-35L37-41 58 31-15 39Z','#e7b490',3)+path('M-27-25L32-30 46 23-12 30Z','#f2c3a2',3)+path('M-15 27l61-5m-54 10 58-6','none',2,paper)
def blockface(front):
    s=r(-36,-31,72,62,10,'#8cb6a7' if front else '#d7a787')
    return s+(ell(0,0,14,14,'#f7de90',ink,2) if front else path('M-18 4Q0-20 18 4M-16 12Q0-5 16 12','none',4,paper))

S={
'grown-glasses-no-glasses':('#edddd1','#cfbaaa',adult(130,122,1)+g(130,116,0,glasses())+adult(344,122,1)+g(402,154,-11,scale(.55,glasses()))+kid(238,223,.60)+arrow('M205 111q25-16 61 0m-9-6l9 6-11 2')),
'pause-when-baby-looks-away':('#e0e9dd','#bacab5',adult(102,125,.71,8)+kid(178,168,.68)+path('M125 95q14-8 24 4','none',3,sage)+kid(341,172,.72)+adult(406,119,.7,-10)+path('M304 108l-23-8m23 26l-27 3','none',3,sage)+r(229,85,6,33,3,sage)+r(243,85,6,33,3,sage)),
'same-stripes-two-directions':('#ece2d3','#cdbfa4',g(144,132,-6,holdbook('M-35-19h70m-70 18h70m-70 18h70'))+g(345,132,-1,holdbook('M-23-25v49m22-49v49m22-49v49'))+hand(111,164,-48,.48)+hand(308,166,-45,.48)+arrow('M220 122q17-23 44 1m-10-7l10 7-13 2')+kid(240,223,.48)),
'soft-tap-open-hand':('#e9ddd0','#cbb093',path('M54 157L420 157 438 218H43Z','#c79d78',2)+path('M70 174h349M58 199h372m-278-42l-7 59m136-59l5 56','none',3,'#966d58')+g(324,168,-6,fold(False))+hand(119,145,-91,.75)+hand(321,134,-86,.75)+path('M114 92l-7-14m24 11V76m13 19l9-12M314 96l-6-10','none',3,sage)),
'toy-front-back-in-hands':('#e3ebe1','#b3c6b4',g(139,142,-7,blockface(True))+g(347,142,7,blockface(False))+hand(104,167,-52,.48)+hand(378,164,49,.48)+arrow('M194 124Q241 99 291 124m-11-8l11 8-15 3')+kid(240,228,.60)),
'rattle-moving-still':('#efe0cf','#d0b598',g(145,140,-14,rattle())+g(344,140,9,rattle())+hand(145,182,1,.5)+hand(349,182,-7,.48)+path('M99 112q-11 12-4 23m101-23q11 14 6 25','none',3,sage)+path('M113 75q20-10 29-3','none',3,coral)+r(233,121,5,27,2,sage)+r(245,121,5,27,2,sage)),
'familiar-objects-say-one':('#e7eadc','#bdc5a9',adult(105,117,.72,12)+kid(363,157,.75)+g(234,172,-10,bookwave())+ell(184,185,27,27,coral,ink,3)+path('M164 179q20-17 41 2','none',3,paper)+path('M148 80h87q10 0 10 9v13q0 10-10 10h-39l-11 8v-8h-37q-8 0-8-10V89q0-9 8-9Z',paper,2)+path('M157 94h54','none',2,sage)),
'book-action-in-person':('#eee3d6','#cdb6a0',g(118,162,-9,bookwave())+adult(308,113,.8,-8)+hand(352,107,-9,.62)+path('M388 83q15 10 10 24m-10-6q11 9 7 14','none',3,sage)+kid(409,204,.48)+arrow('M170 133q30-20 60-15m-9-7l9 7-10 4')),
'fold-wide-and-small-cloth':('#efe6d4','#c9bca3',g(131,159,-8,fold(True))+g(336,156,9,fold(False))+hand(113,117,-30,.54)+hand(360,120,20,.55)+arrow('M210 139q27-17 62-2m-12-6l12 6-15 6')+path('M70 227h139m117 0h60','none',3,sage)),
'pretend-knock-switch-roles':('#e4e9d8','#bac6aa',adult(109,138,.77,10)+kid(356,150,.76)+hand(162,168,-31,.57)+hand(310,171,23,.58)+path('M216 193V92q0-14 15-14h31q15 0 15 14v101','none',3,sage)+path('M223 111l7-7m-17 24l12-3m-12 14l12 4','none',3,coral)+arrow('M197 211q46 25 101 0m-15-2l15 2-10 12')),
}
def wave85(key):
    if key not in S:return None
    bg,mat,body=S[key]; rng=Random('85-'+key)
    grain=''.join(ell(rng.randrange(19,461),rng.randrange(16,264),.58,.63,'#705645') for _ in range(160))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 280"><rect width="480" height="280" rx="24" fill="{bg}"/><path d="M17 203Q107 160 223 198T462 195V258H17Z" fill="{mat}"/><g opacity=".18">{grain}</g>{body}</svg>'
