"""Ten original picture-book vignettes, authored geometry only."""
from random import Random
from scripts.play_art_wave45 import path,ell,g,r,face,hands,arrow,ink,coral,peach,teal,gold,paper,deep
from scripts.play_art_wave55 import grown
sea='#356c65'
def soft(col):
 return path('M-44 18Q-50-3-32-13Q-28-37-10-35Q6-41 17-24Q47-29 49 8Q47 37 12 39Q-21 41-44 18Z',col,3)+path('M-31 12q4 14 22 17','none',2,paper)
def block(col):
 return path('M-38-18L-11-33 41-13 15 0Z',paper,3)+path('M-38-18L15 0V31L-38 13Z',col,3)+path('M15 0L41-13V17L15 31Z','#b88160',3)
def ball():
 return ell(0,0,27,27,coral,ink,3)+path('M-22-1q24-13 46 0m-25-23q13 25 1 47','none',2,paper)
def profile():
 return path('M-55 65Q-49 38-23 31L-25 17Q-47-1-42-30Q-26-62 14-53Q43-52 43-19L55-4 41 4Q45 20 32 29L14 30V40Q42 39 64 68Z',teal,3)+path('M-26 29Q-40 22-43 2Q-55-59-10-58Q31-62 42-28L43-17 53-4 40 4 43 14 31 28 12 30L12 42Q-7 44-25 34Z',peach,3)+path('M-44-3Q-58-57-7-62Q31-60 41-31Q19-32-3-46Q-10-19-44-3Z','#6a463a',3)+ell(27,-13,3,3,ink)+path('M31 12l10 1','none',2)
def wave():
 return path('M-49 0q17-24 33 0t33 0 33 0 M-42 17q17-20 30 0t30 0 29-1','none',4,sea)
def child(x,y,a=.6):
 return g(x,y,0,f'<g transform="scale({a})">'+face()+'</g>')
def hold(x,y,ang,a=.68):
 return g(x,y,ang,f'<g transform="scale({a})">'+hands()+'</g>')
def window():
 return r(-69,-62,138,124,9,'#bfd0cf')+path('M0-59v119M-67 3H67','none',3,paper)+''.join(path(f'M{x} {y}l-7 15','none',2,'#6e9fa0') for x,y in [(-44,-36),(-20,-22),(27,-40),(48,-19),(-22,22),(-50,17),(33,25),(49,10)])
def kidhand(x,y,turn):
 return hold(x,y,turn,.92)
S={
"quiet-rain-together":('#e4e9e4','#c4cfbf',g(305,111,0,window())+path('M124 182q61-17 108 6l22 35H116Z','#d4b5a6',2)+child(182,190,.72)+g(77,145,-13,'<g transform="scale(.65)">'+grown()+'</g>')+path('M88 226q125 11 244-3','none',2,'#809086')),
"same-face-turned-side":('#f0e0d0','#ceb39d',g(134,127,4,grown())+g(341,127,0,profile())+child(242,207,.48)+arrow('M204 114q23-24 59-3m-13-3l13 3-8-12')),
"my-fingers-open-close":('#eadfd3','#d2b49e',kidhand(146,139,-27)+g(331,143,166,path('M-58 44L-33 27Q-44 4-26-21Q-12-38 15-27Q35-25 39-2Q40 20 25 33L-24 53-58 63Z',peach,3)+path('M-18-8q18-10 36 4m-36 10q15-6 32 5','none',3))+child(240,205,.56)+arrow('M201 101q42-27 77-6')),
"soft-toy-touchdown-sound":('#e1ebdf','#b6cab1',g(141,124,-9,soft(gold))+hold(116,107,-2)+g(343,169,0,soft(gold))+hold(339,111,23)+path('M50 208h378','none',3,'#819981')+arrow('M240 104q11 16 15 41m-7-8l7 8 6-9')+path('M384 170l14-9m-10 19l18-2','none',2,sea)),
"toy-top-and-shallow-dip":('#e6e5d6','#c4c6af',g(248,148,-6,ell(0,10,112,50,teal,ink,3)+ell(0,0,111,49,'#92baab',ink,3)+ell(0,0,58,25,'#678d7e',ink,3)+path('M-32 10q27 12 59 1','none',3,paper))+hold(169,106,-12)+hold(316,111,141)+path('M125 91l25 8m174 0l-20 7','none',2,sea)),
"look-under-your-hand":('#efdccc','#d8baa2',g(139,163,-10,soft(gold))+hold(157,140,165,.88)+g(351,164,-10,soft(gold))+hold(353,86,165,.88)+arrow('M329 131l2-29m-7 9l7-10 6 10')+path('M56 209q83-4 174 0m38 0h150','none',2,'#a78a73')),
"soft-ball-between-big-blocks":('#e8e4cb','#cbc6a4',path('M98 104q136 51 284 4m-284 67q150 73 284 10','none',5,'#f8f4db')+g(219,80,-6,block(teal))+g(227,202,4,block(teal))+g(130,152,0,ball())+g(360,151,0,ball())+arrow('M169 151Q232 139 322 151m-14-8l14 8-17 7')),
"page-trace-big-shape":('#f0e4d8','#e1c6ac',path('M62 98Q161 79 241 106Q332 82 418 102V212Q318 203 240 228Q146 203 63 212Z',paper,3)+path('M240 106v119','none',3)+path('M105 164Q124 108 190 134Q186 176 152 192Q115 196 105 164Z',teal,3)+path('M286 176q25-29 47 0m-34-5v27','none',4,coral)+hold(169,170,-78,.72)+arrow('M112 153q18-28 39-29')),
"block-as-boat-pretend":('#deebe0','#aabfb3',g(232,141,-8,block(coral))+g(233,201,0,wave())+g(93,120,-11,'<g transform="scale(.57)">'+grown()+'</g>')+child(383,127,.73)+hold(346,178,145,.56)+path('M186 91q45-27 87 0','none',3,sea)),
"long-short-air-lines":('#e8e3d7','#ccb7a5',g(115,171,-8,'<g transform="scale(.64)">'+grown()+'</g>')+child(384,168,.74)+hold(178,192,-11,.63)+hold(328,184,158,.57)+path('M177 102h93m-93 18h41','none',4,sea)+path('M177 96v12m93-12v12m-93 6v11m41-11v11','none',2,sea)),
}
def wave75(key):
 if key not in S:return None
 bg,mat,body=S[key];rng=Random('75-'+key)
 grain=''.join(ell(rng.randrange(17,464),rng.randrange(16,264),.65,.65,'#705645') for _ in range(140))
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 280"><rect width="480" height="280" rx="24" fill="{bg}"/><path d="M18 198Q98 159 231 202T462 197V259H18Z" fill="{mat}"/><g opacity=".16">{grain}</g>{body}</svg>'
