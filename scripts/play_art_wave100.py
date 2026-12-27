"""Original illustrated play stories: different gestures, props, and sightlines."""
from random import Random
from scripts.play_art_wave45 import path,ell,g,r,face,hands,arrow,ink,coral,peach,teal,gold,paper
from scripts.play_art_wave55 import grown

mint='#8eada0'
clay='#c9836f'
blue='#7192a2'
leaf='#718671'
def group(x,y,s,art,theta=0):
    return g(x,y,theta,f'<g transform="scale({s})">{art}</g>')
def parent(x,y,s=.78,t=0):
    return group(x,y,s,grown(),t)
def child(x,y,s=.66,t=0):
    return group(x,y,s,face(),t)
def hand(x,y,s=.58,t=0):
    return group(x,y,s,hands(),t)
def speech(x,y,lines=2,f=paper):
    body=path('M0 13Q0 0 13 0h86q14 0 14 13v24q0 14-14 14H48L33 65l2-14H13Q0 51 0 37Z',f,2)
    body+=path('M16 19h68'+('M19 32h49' if lines==2 else ''),'none',3,leaf)
    return g(x,y,0,body)
def toy(x,y,c=mint,s=1):
    body=path('M-38 16V-5q0-19 17-23l30-5Q38-32 38-8v24Q38 29 24 29h-50Q-38 29-38 16Z',c,3)
    return group(x,y,s,body+path('M-27 2Q-16-18 16-14M-24 18h50','none',3,paper))
def teddy(x,y,s=.9,t=0,c='#caa387'):
    body=ell(-22,-30,13,14,c,ink,2)+ell(22,-30,13,14,c,ink,2)+ell(0,25,29,29,c,ink,2)+ell(0,-12,29,26,c,ink,3)+ell(-21,39,13,11,c,ink,2)+ell(21,39,13,11,c,ink,2)+ell(0,-3,13,9,'#e4c3a3',ink,2)+ell(-10,-14,2.3,2.8,ink)+ell(10,-14,2.3,2.8,ink)+ell(0,-7,3.5,2.6,ink)
    return group(x,y,s,body,t)
def sock(x,y,s=1):
    return group(x,y,s,path('M-16-41H22L18 4l27 10q21 17 1 26L0 43q-25-3-21-26Z','#dfaa94',3)+path('M-14-31h33M16 8l-13 19m-8 7l40-2','none',3,paper))
def floor():
    return path('M64 218q170 24 355-5M61 237q171 23 348-5','none',2,'#9c8a75')
def note(x,y):
    return g(x,y,0,ell(0,22,8,5,clay,ink,2)+path('M7 21V-8l21 7v20m-21-27L28-1','none',2,ink)+ell(21,19,8,5,clay,ink,2))
def sleeve(x,y,t):
    return g(x,y,t,path('M-57 24L-48-25l94 13L53 22-46 37Z',blue,3)+path('M33-13l5 36m-19-37l5 38M-40-15l38 7','none',3,paper))
def foot(x,y,t,s=.92):
    return group(x,y,s,path('M-19 43Q-21 20-22 2L-25-15Q-28-27-18-32q7-4 13 2 6-11 13-5 5-6 11-1 9-3 11 6l-3 12Q24-6 12-3L21 30Z','#e9ab89',3)+path('M-20 16l33-5 8 19-40 13Z',blue,2)+path('M-15-26l5 5m13-10l3 7m11-8l2 5','none',2,'#b77564'),t)
def tray(x,y):
    return g(x,y,0,path('M-62-6q60-28 124 0L43 41q-45 14-86 0Z','#9ab6b4',3)+ell(0,-4,61,14,'#577f87',ink,3)+path('M-42 29q40 11 82-2','none',3,paper))
def towel(x,y,t=0):
    return g(x,y,t,path('M-56-20l97-8 16 40-105 13Z','#e1ad91',3)+path('M-39-13l8 30m6-32l10 31m46-34l9 27','none',2,paper))

S={
 'same-name-speech-and-song':('#ecdcd0','#d4bcab',parent(98,146,.88,5)+speech(143,63,1)+child(381,160,.85,-8)+note(287,75)+note(324,101)+floor()),
 'sleeves-come-together':('#e2e9e5','#b9cbc3',parent(244,82,.66,0)+path('M192 100q51-22 100 0l-7 78h-85z',blue,3)+sleeve(180,128,9)+sleeve(302,128,170)+hand(225,137,.42,-68)+hand(264,137,.42,98)+path('M207 172q17 5 33 1m-7-7l7 7-10 4m61-5q-18 5-32 0m8-7l-8 7 10 5','none',3,leaf)+child(252,229,.6)),
 'copy-baby-little-expression':('#ebded4','#c9b6a7',child(116,139,.98,5)+parent(359,139,1.1,-7)+path('M174 110q77-64 129 0m-11-3l11 3-3-12','none',3,leaf)+ell(232,167,31,18,paper,ink,2)+path('M219 166q12 13 26-1','none',3,clay)+floor()),
 'still-toy-and-walking-fingers':('#e2e9da','#b8c5aa',toy(342,157,mint,1.16)+hand(146,120,1,-67)+path('M176 177l14 8m15-3l13 7m20-3l17 6','none',3,clay)+child(106,219,.66)+floor()),
 'smooth-floor-foot-no-touch':('#ede2cf','#cec0a2',foot(117,145,-32)+foot(185,135,8)+parent(370,96,.79,-6)+foot(347,186,35,.75)+path('M211 113q18-19 44-17m-8-6l8 6-9 5M281 128h35','none',3,leaf)+floor()),
 'adult-echo-two-paces':('#e8ddd4','#cabbaf',hand(115,141,.87,-34)+hand(282,150,.68,-15)+hand(361,142,.68,15)+path('M107 94V60m-8 11l8-11 8 11m172 21V57m-7 12l7-12 7 12m64 12V49m-8 13l8-13 7 13M211 79v96','none',3,leaf)+child(212,223,.52)),
 'toy-slide-versus-lift':('#e5eadd','#b8c7b1',floor()+toy(98,174,blue,.89)+toy(361,112,mint,1.07)+hand(392,76,.57,21)+arrow('M148 186h138m-16-8l16 8-16 8')+path('M147 151q75-93 157-45m-12-14l12 14-19 1','none',3,clay)),
 'brush-texture-with-fingertips':('#eddfca','#cdb599',toy(145,146,gold,1.36)+toy(329,146,gold,1.36)+path('M105 133l4 28m11-35l4 32m11-37l4 34m11-36l4 32','none',4,'#93634d')+hand(139,93,.76,-15)+hand(320,96,.76,12)+floor()),
 'other-end-of-long-toy':('#e1e9e1','#b2c5b8',floor()+path('M131 139q-38-44 9-55 27-4 41 29h102q22-37 50-17 46 19 8 50-12 9-43 18H163q-21-3-32-25Z',mint,3)+path('M179 128h103m-101 17h107','none',3,paper)+hand(94,143,.72,-70)+path('M124 164h210','none',2,'#8d8a6f')+path('M345 169q30 20 67 6m-12-3l12 3-9 11','none',3,clay)+child(190,220,.55)),
 'soft-lid-rests-not-snaps':('#ebe1d1','#c9b9a3',tray(126,162)+tray(349,159)+towel(126,143,0)+towel(377,125,-12)+hand(408,102,.56,25)+arrow('M206 127q40-28 72-19m-13-11l13 11-16 3')+floor()),
 'friend-waits-in-empty-spot':('#e6e8d9','#bfc5a9',path('M210 199q22-40 80-37 51 6 47 35Z','none',2,leaf)+teddy(128,154,.91,0)+teddy(394,132,.74,-29,blue)+hand(358,153,.56,21)+arrow('M364 190q-29 16-57 4m15 0l-15 0 10 11')+floor()),
 'palm-up-request-and-wait':('#eadfd7','#ccb8b1',child(92,132,.85,7)+toy(174,186,blue,.85)+hand(303,161,1.04,80)+parent(401,102,.63,-12)+path('M226 119h21m-21 15h21m-21 15h21','none',3,clay)+floor()),
 'pretend-shoe-for-toy':('#eddfd1','#cab39b',teddy(123,138,1.05,0)+sock(212,191,.72)+path('M274 151q47-36 105-18l23 32-111 15Z','#b8c7a9',3)+teddy(333,133,.75,85)+sock(361,173,.56)+arrow('M229 116q37-24 72-18m-14-9l14 9-15 6')+floor()),
 'line-of-big-toys-near-far':('#e5eadf','#b7c4b4',path('M57 245L207 45m69 200L316 45M88 199h298m-268-41h248m-211-36h204','none',2,'#a09a83')+toy(205,166,clay,1.12)+toy(262,101,blue,.67)+child(88,189,.66)+parent(380,176,.82,-14)+path('M129 145l31-20m172 17l-31-20','none',3,leaf)),
 'teddy-what-happens-next':('#ebdfd6','#c9b9ab',parent(87,139,.67)+teddy(207,158,1.11,15)+child(396,147,.77,-15)+path('M219 91q66-53 127-10m-10-12l10 12-17 4M231 188q26 30 88 28','none',3,leaf)+hand(365,195,.53,-40)+floor()),
}
def wave100(key):
    if key not in S:
        return None
    bg,field,body=S[key]
    rng=Random('picture-book-100-'+key)
    grain=''.join(ell(rng.randrange(16,464),rng.randrange(16,265),.62,.76,'#85684c') for _ in range(200))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 280"><rect width="480" height="280" rx="24" fill="{bg}"/><path d="M17 202Q141 172 253 196T462 190V258H17Z" fill="{field}"/><g opacity=".16">{grain}</g>{body}</svg>'
