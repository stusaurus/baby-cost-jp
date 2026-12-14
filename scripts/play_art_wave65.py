"""Original play vignettes: quiet gesture, choosing, handling and making marks."""
from random import Random
from scripts.play_art_wave45 import path,ell,g,r,face,hands,arrow,ink,coral,blush,peach,teal,gold,paper,deep
from scripts.play_art_wave55 import grown, bubble, toyface

def cup(color,inner):
 return path('M-43-31L-32 41Q1 57 33 40L43-31Z',color,3)+ell(0,-31,43,15,paper,ink,3)+ell(0,-31,31,9,inner,ink,2)+path('M-26-6l7 29','none',4,paper)
def disk(col,a,b):
 return ell(0,9,a,b,col,ink,3)+ell(0,0,a,b,paper,ink,3)+ell(0,0,a*.64,b*.58,'#f3e7d4',ink,2)
def loaf(col,pressed=False):
 return path('M-49 21Q-62-11-38-25Q-21-36 0-14Q20-36 42-24Q64-11 51 23Q22 44-32 39Z' if pressed else 'M-49 21Q-62-4-39-24Q-4-49 41-23Q63-6 51 23Q22 44-32 39Z',col,4)+path('M-33 20q32 10 67-3','none',2,paper)
scenes={
'soft-wall-light-border':('#e7dfcc','#d1b88e',r(43,43,391,141,19,'#f2e4c6')+path('M43 152L301 43H415Q435 43 435 59V185H52Q44 185 44 170Z','#c4c9b4',0)+path('M124 119l71-31m139 2l28-12','none',3,'#fff4dd')+g(165,191,-19,face())+path('M90 226q70 20 149-2','none',3,'#a69070')),
'same-phrase-before-care':('#ebddd4','#d9b29e',path('M66 180q87 13 147 0l32 34H51Z','#d7b4af',3)+g(159,171,-18,'<g transform="scale(.80)">'+face()+'</g>')+g(330,126,-9,grown(True))+g(228,77,-12,bubble(33,teal))+path('M107 217q92 7 172-5','none',2,'#936750')),
'two-still-toys-choose':('#e6e9d9','#c0c9a7',g(116,132,-7,'<g transform="scale(.79)">'+toyface(False)+'</g>')+g(351,132,13,'<g transform="scale(.79)">'+toyface(True)+'</g>')+g(236,181,0,'<g transform="scale(.61)">'+face()+'</g>')+path('M163 164l40 18m72-5 32-16','none',2,'#968263')),
'eyebrow-after-smile':('#eee1d8','#d8b299',g(142,130,-6,face(True))+g(333,131,5,grown())+path('M304 100q10-9 18-4m18 0q10-4 20 4','none',4,deep)+arrow('M334 85l0-18m-6 8l6-8 6 8')+path('M197 153q46 25 83 1','none',3,'#ab8070')),
'big-toy-two-hands':('#e3e6d8','#b9c3ad',g(243,141,0,loaf(gold))+g(128,171,-22,'<g transform="scale(.81)">'+hands()+'</g>')+g(351,167,148,'<g transform="scale(.81)">'+hands()+'</g>')+path('M170 156l17-7m102 0 18 9','none',4,paper)),
'two-rings-short-slide':('#e7ded4','#c9af9c',g(143,160,-8,disk(teal,64,28))+g(166,138,-13,disk(coral,44,20))+g(340,156,3,disk(teal,64,28))+g(371,107,13,disk(coral,44,20))+arrow('M233 113q37-31 72-7m-14 0l14 0-11-12')),
'nested-cups-separate':('#e9dfcf','#d8ba9b',g(111,145,-10,cup(teal,'#536f65'))+g(112,115,-12,'<g transform="scale(.70)">'+cup(gold,'#765941')+'</g>')+g(290,151,5,cup(teal,'#536f65'))+g(393,155,10,'<g transform="scale(.72)">'+cup(gold,'#765941')+'</g>')+arrow('M179 139q21-48 57-36m-13-1 13 1-6-12')),
'soft-toy-press-slow-return':('#e9e3d7','#ccb09e',g(142,151,0,loaf(coral,True))+g(334,148,0,loaf(coral))+g(135,83,90,'<g transform="scale(.58)">'+hands()+'</g>')+arrow('M190 127q42-30 78-9m-13-1l13 1-9-12')),
'wipe-a-floor-circle':('#dde6dc','#b7bea4',path('M79 190q63-61 139-57t157 48','none',2,'#8a8a6d')+path('M90 208q123-36 309-13','none',3,'#8a8a6d')+path('M124 165L205 140 261 172 184 205Z',coral,3)+g(192,119,-20,hands())+arrow('M281 183q37-2 34-27q-5-25-42-17m17-12l-17 12 12 8')),
'first-crayon-different-lines':('#eee1cb','#d6bd93',path('M79 101L356 82 407 204 111 221Z',paper,3)+path('M136 181Q161 124 222 143Q250 167 199 171Q160 155 179 132Q205 117 245 149','none',5,coral)+path('M271 175l63-51','none',5,teal)+g(332,112,10,path('M-31 7l53-25 10 8-52 30-16 1Z',teal)+path('M-34 19l10-11 7 10Z',deep,2)+g(5,-21,-26,'<g transform="scale(.69)">'+hands()+'</g>'))),
}
def wave65(key):
 if key not in scenes:return None
 bg,mat,body=scenes[key]
 q=Random('play-ed-65-'+key)
 dots=''.join(ell(q.randrange(13,469),q.randrange(15,263),.7,.7,'#735846') for _ in range(112))
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 280"><rect width="480" height="280" rx="24" fill="{bg}"/><path d="M18 195Q100 167 228 202T462 197V260H18Z" fill="{mat}"/><g opacity=".16">{dots}</g>{body}</svg>'
