"""Ten hand-composed editorial vignettes; no imported imagery or product art."""
from random import Random
from scripts.play_art_wave45 import path,ell,g,r,face,hands,arrow,book,ink,coral,blush,peach,teal,gold,paper,deep

def limb():
 return path('M-84 43Q-98 36-92 16L-74-29Q-65-51-45-39L-15-7Q3-12 17-3Q26 10 19 27Q10 38-10 34L-35 26L-49 48Z',teal)+path('M-31-3L-16-10Q3-15 18-4Q31 10 19 27Q6 39-14 34L-39 25Z',peach)+path('M13 3q7 4 4 10m-12-14q5 2 5 7','none',2)
def grown(openmouth=False):
 return path('M-63 72Q-56 37-34 28H35Q58 40 65 72Z',teal)+face(openmouth)+path('M-41-20Q-43-54-16-56Q16-64 39-35L42-20Q17-27 3-47Q-16-28-41-20Z','#714f41',3)
def bubble(w,f):
 return path(f'M-{w} -20Q-{w+8} -43 0 -43Q{w} -43 {w} -20Q{w} 4 2 6L-13 17L-14 5Q-{w} 3-{w} -20Z',f,3)+path('M-17-20h9m8 0h9m8 0h7','none',3)
def toyface(k):
 return r(-46,-52,92,104,13,teal if k else coral)+(path('M-27-24l54 49M-29-4l33 30M-4-26l32 30','none',5,paper) if k else ell(0,0,26,26,gold,ink,4))
def car():
 return path('M-63 26L-58-3L-35-9L-16-35H26Q41-33 51-11L66-3V25Z',coral)+ell(-37,23,12,12,deep,ink,3)+ell(42,23,12,12,deep,ink,3)+path('M-22-9L-12-25H20L32-9Z',paper,2)
def wobbler():
 return path('M-42 33Q-49 6-30-16Q-23-25-18-30Q-27-35-20-49Q0-65 20-49Q28-35 17-30Q23-25 32-16Q53 6 41 33Q30 59 0 61Q-29 59-42 33Z',gold)+path('M-42 28Q0 48 42 28Q34 58 0 61Q-33 59-42 28Z',teal)+ell(-14,-38,3,3,ink)+ell(14,-38,3,3,ink)+path('M-7-31Q0-25 7-31','none',3)+path('M-27 13Q-24 1-16-5','none',4,paper)
def block(col):
 return path('M-34-24L0-41L37-25L2-7Z',paper)+path('M-34-24L2-7L1 34L-34 17Z',col)+path('M2-7L37-25V18L1 34Z',gold)
def leaf():
 return path('M-36 22Q-51-9-22-28Q2-38 31-17Q1-13-3 10Q-12 36-36 22Z',teal)+path('M-34 23Q-25-2 6-13','none',3,paper)
scenes={
'foot-says-hello':('#eee0c4', '#e7c891',g(177,132,-9,limb())+g(311,119,164,hands())+arrow('M194 71q38-23 66 6m-17-4l17 4-4-15')+ell(239,130,6,6,gold)),
'two-voices-one-spot':('#e8dbd5','#d8ad94',g(139,125,-6,grown())+g(346,136,7,grown(True))+g(216,79,-6,bubble(29,gold))+g(289,83,4,bubble(25,coral))+path('M222 168q18 15 37 1','none',3,'#b68073')),
'toy-slow-turn':('#dfeae0','#b8cbbc',g(131,136,-10,toyface(False))+g(335,131,11,toyface(True))+arrow('M192 132q39-45 85-4m-17-2l17 2-7-17')+path('M156 195q73 15 172 1','none',3,'#a3b7a0')),
'pat-on-own-knees':('#f2e0c8','#deb99d',path('M65 192Q115 126 185 127Q258 130 286 193Z',teal)+path('M93 177Q125 148 167 149','none',4,paper)+g(234,103,-30,hands())+arrow('M275 123l7 13m10-25l10 9m-28-23l4 11')+g(363,161,17,face())),
'book-meets-toy':('#efe2ce','#e0bd9c',book(164,131,-8)+g(170,115,-8,g(-43,18,0,'<g transform="scale(.55)">'+car()+'</g>'))+g(363,151,5,car())+arrow('M273 159q14-12 28-4m-9-8l9 8-11 5')),
'rocking-rounded-base':('#e0e8de','#bacaac',g(148,132,-19,wobbler())+g(330,127,0,wobbler())+arrow('M211 176Q242 191 269 178m-13-1l13 1-5 10')+path('M82 199h103m105-2h84','none',3,'#9daf93')),
'pull-a-flat-tray':('#f0dfce','#d8b096',g(231,154,-7,path('M-106-17L77-17L111 44L-82 44Z',teal)+path('M-82 44L111 44L109 60H-79Z','#53857f')+path('M-92-7H73L91 32H-76Z','#a1c1ab',2)+g(29,-16,0,block(coral)))+g(94,165,-16,hands())+arrow('M369 128l31 15m-11-13l11 13-19 2')),
'point-and-find-together':('#e8e2d4','#c8c4a8',g(129,146,0,block(coral))+g(365,145,-8,leaf())+g(241,117,-18,hands())+arrow('M263 105q38-28 75-15m-13-9l13 9-15 4')+path('M120 189q50 15 86 4m96 0q39 7 67-10','none',2,'#998c72')),
'stop-and-go-hands':('#e8e4e9','#cab8c9',g(140,139,-26,hands())+g(352,137,150,hands())+path('M224 84V135M250 84V135','none',6,coral)+arrow('M220 171Q237 192 258 172m-13-2l13 2-6 12')),
'play-sort-two-spots':('#e9e6d6','#bfcaad',ell(131,173,78,35,'#e8b0a1',ink,3)+ell(353,173,79,35,'#c1d7c5',ink,3)+g(138,133,4,block(coral))+ell(351,138,35,30,gold,ink,4)+path('M332 123q16-12 31 0','none',4,paper)+arrow('M214 133Q240 104 270 134m-14-3l14 3-4-14')),
}
def wave55(m):
 if m not in scenes:return None
 bg,ground,subject=scenes[m]
 noise=''.join(ell(x,y,a,b,'#fff9ef') for x,y,a,b in [(81,87,2,2),(102,71,3,2),(393,68,2,3),(382,90,3,2),(252,57,2,2),(422,178,2,2)])
 stipple=Random('play-editorial/55/'+m)
 grain=''.join(ell(stipple.randrange(18,462),stipple.randrange(18,258),.8,.8,'#8c7162') for _ in range(95))
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 280"><rect width="480" height="280" rx="24" fill="{bg}"/><path d="M18 199Q116 173 228 200T462 192V260H18Z" fill="{ground}"/><g opacity=".18">{grain}</g><g opacity=".71">{noise}</g>{subject}</svg>'
