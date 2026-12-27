"""Original vector vignettes for the play book. No third-party assets."""
from pathlib import Path
import random
from src.play_catalog_data import GROUPS
from scripts.play_art_wave45 import expanded_vignette
from scripts.play_art_wave55 import wave55
from scripts.play_art_wave100 import wave100
from scripts.play_art_wave85 import wave85
from scripts.play_art_wave75 import wave75
from scripts.play_art_wave65 import wave65

OUT=Path(__file__).resolve().parents[1]/"src/static"
INK="#694e42"
def circle(x,y,r,fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
def path(d,fill="none",stroke=INK,w=4):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def rect(x,y,w,h,fill,rx=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
def eyes(x,y):
    return circle(x-12,y,2,INK)+circle(x+12,y,2,INK)+path(f'M{x-7} {y+12}q7 8 14 0',w=2)
def face(x,y,baby=False):
    r=36 if baby else 43
    return circle(x,y,r,"#f5c49e")+path(f'M{x-r} {y-8}q-3 -{r+15} {r} -{r}q{r} -4 {r} {r-7}q-{r//2} -12 -{r//2} -28q-12 22 -{r+r//2} 29Z',"#785145")+eyes(x,y+3)+circle(x-22,y+15,5,"#e49c8b")+circle(x+22,y+15,5,"#e49c8b")
def hand(x,y,angle=0):
    return f'<g transform="translate({x} {y}) rotate({angle})">'+path('M-24 23Q-36 0 -31 -9Q-26 -17 -18 -5L-16 -31Q-11 -40 -5 -31L-4 -45Q1 -54 8 -45L10 -30Q17 -42 23 -32L23 -15Q31 -26 36 -15L34 8Q32 31 13 38L-9 38Z',"#f5c49e")+ '</g>'
def book(x,y,color="#f6db85"):
    return f'<g transform="translate({x} {y})">'+path('M-87 -53Q-44 -68 0 -43Q44 -68 87 -53V55Q43 40 0 65Q-44 40 -87 55Z',"#fff8e7")+path('M0 -43V65')+circle(-43,-4,20,color)+path('M22 18L37 -17L53 9L67 -9L77 18Z',"#8cb8a0")+ '</g>'
def bubble(x,y,col):
    return f'<g transform="translate({x} {y})">'+path('M-55 -25Q-55 -48 0 -48Q55 -48 55 -25V8Q55 31 15 31L-8 48L-5 30Q-55 30 -55 8Z',col)+''.join(circle(i,-7,4,INK) for i in (-20,0,20))+'</g>'
def heart(x,y):
    return f'<g transform="translate({x} {y})">'+path('M0 14C-54 -18 -20 -48 0 -18C20 -48 54 -18 0 14Z',"#dc8c79")+'</g>'
def note(x,y):
    return f'<g transform="translate({x} {y})">'+circle(-10,20,12,"#c59159")+path('M2 20V-36L35 -25V-11L2 -22',"#c59159")+'</g>'
def ball(x,y):
    return circle(x,y,43,"#f1cc7d")+path(f'M{x-39} {y-16}Q{x} {y+58} {x+38} {y-16}M{x} {y-43}Q{x-58} {y} {x} {y+43}',stroke="#c17d68",w=6)
def scene(m):
    if m=="smile": return face(148,133)+face(328,148,True)+heart(240,79)
    if m=="music": return face(140,145)+note(250,90)+note(322,150)+heart(370,85)
    if m=="talk": return bubble(155,135,"#e3b99c")+bubble(330,155,"#a9c4b2")
    if m=="facebook": return book(240,141)+face(196,140,True)
    if m=="sun": return circle(240,123,46,"#f4d178")+''.join(path(f'M{240+int(61*__import__("math").cos(a))} {123+int(61*__import__("math").sin(a))}l{int(20*__import__("math").cos(a))} {int(20*__import__("math").sin(a))}',stroke="#c2915e") for a in range(0,7))+eyes(240,123)+bubble(359,164,"#eac3ad")
    if m=="sound": return face(140,140)+''.join(path(f'M{214+i*24} {90-i*12}Q{252+i*24} 140 {214+i*24} {190+i*12}',stroke="#9eaf92") for i in range(3))
    if m=="hand": return hand(170,140,-18)+hand(310,140,18)+path('M215 90Q240 68 265 90',stroke="#9ba990")
    if m=="peek": return face(240,135)+hand(207,140,-15)+hand(273,140,15)
    if m=="color": return circle(156,140,43,"#df9280")+rect(213,96,78,88,"#a2b9a2")+path('M330 184L382 96L429 184Z',"#f2cb77")
    if m=="cloth": return book(240,140,"#d88f83")+path('M153 90q20 12 10 30m131 59q16 10 25 0',stroke="#a5b89f",w=3)
    if m=="rattle": return circle(240,105,48,"#e5af8c")+rect(226,150,28,64,"#b4c6a7")+circle(240,105,20,"#f4d17c")+path('M165 85q-20 20 0 40M315 85q20 20 0 40',stroke="#c38875")
    if m=="feet": return path('M145 174q-32 -49 6 -78q32 -19 47 14l22 40q20 45 -27 54Z',"#f5c49e")+path('M335 174q32 -49 -6 -78q-32 -19 -47 14l-22 40q-20 45 27 54Z',"#f5c49e")+heart(240,89)
    if m=="book": return book(240,140,"#a7c1ae")+heart(358,75)
    if m=="reach": return hand(156,160,65)+circle(322,123,49,"#d99884")+path('M212 140Q247 105 268 111',stroke="#a5b29d")
    if m=="clap": return hand(182,155,35)+hand(298,155,-35)+path('M240 71V47M215 80L202 62M265 80L278 62',stroke="#c38875")
    if m=="drop": return rect(210,55,60,54,"#ddb489")+path('M240 119v55m-15 -17 15 20 15 -20',stroke="#9dba9d")+rect(210,188,60,40,"#a9c0aa")
    if m=="eye": return path('M96 137Q170 58 244 137Q170 216 96 137Z',"#fff8e7")+circle(170,137,27,"#b5c8a8")+circle(170,137,10,INK)+circle(339,137,46,"#ebbf80")
    if m=="voices": return bubble(145,100,"#f1d28d")+bubble(280,80,"#e8b4a0")+bubble(330,180,"#abc2ae")
    if m=="wave": return hand(240,146,15)+path('M152 90q-30 36 -12 64M321 86q30 36 12 64',stroke="#c78d7c")
    if m=="basket": return rect(175,66,65,63,"#dfaa89")+path('M240 139v34m-12 -14 12 14 12 -14',stroke="#9eac91")+path('M135 150H345L320 224H160Z',"#b5c6aa")+path('M174 177h132M179 199h122',stroke="#e8ebc9")
    if m=="exchange": return hand(111,157,90)+circle(240,134,35,"#e9c176")+hand(369,157,-90)
    if m=="hide": return circle(294,113,43,"#dfaa89")+book(224,151,"#a6b89d")
    if m=="route": return path('M125 195C125 85 270 235 270 116S365 80 380 102',stroke="#b8c7a4",w=22)+heart(380,103)+circle(125,195,16,"#e2a586")
    if m=="faces": return circle(152,137,45,"#efca9d")+eyes(152,137)+circle(328,137,45,"#efca9d")+circle(316,137,3,INK)+circle(340,137,3,INK)+circle(328,155,6,"#d79381")
    if m=="ball": return ball(240,145)+path('M103 123h58M98 151h44M310 180h52',stroke="#a4b59e",w=5)
    if m=="tower": return rect(143,170,100,60,"#d6a287")+rect(243,170,94,60,"#99b9a5")+rect(193,108,96,62,"#ecd18d")+rect(224,48,60,60,"#d7a6a0")
    if m=="body": return circle(240,86,38,"#f5c49e")+eyes(240,86)+path('M199 224L210 169H270L281 224H255L240 185L225 224Z',"#cb9c82")+path('M210 126H270L305 174L283 188L268 164V179H212V164L197 188L175 174Z',"#a4bfa7")+note(350,111)
    if m=="choice": return book(240,140,"#d88f83")+heart(174,82)+heart(306,82)
    if m=="phone": return face(240,123)+hand(309,148,-32)+bubble(122,93,"#a9c4b2")
    if m=="towel": return rect(137,112,206,89,"#a8c2b2")+rect(160,80,160,88,"#e8b6a2")+path('M180 98H300M180 112H300M180 126H300',stroke="#f7d9ca",w=3)+heart(351,73)
    if m=="palm-touch": return hand(180,145,15)+hand(310,145,-60)+heart(255,78)
    if m=="safe-mirror": return face(139,138,True)+rect(245,54,139,171,"#d9e9e6",25)+face(315,138,True)+path('M259 70l20 -8',stroke="#ffffff")
    if m=="texture-pair": return rect(110,91,110,110,"#dfaa89",24)+rect(260,91,110,110,"#a9c4b2",24)+''.join(circle(x,y,7,"#f4d17c") for x in (138,165,192) for y in (119,146,173))
    if m=="cup-tapping": return path('M170 100H295L276 215H189Z',"#a9c4b2")+path('M170 100q63 -25 125 0q-63 25 -125 0',"#fff8e7")+hand(335,86,-95)+path('M301 62l12 -18M312 78l21 -9',stroke="#c38875")
    if m=="animal-hands": return hand(156,160,65)+hand(322,155,-65)+''.join(circle(x,y,6,"#d99884") for x,y in ((220,100),(235,86),(250,100),(264,88)))+circle(242,119,15,"#d99884")
    raise ValueError(m)

def main():
    palette=["#fff2dd","#f4ebdf","#edf1df","#fae9e3","#fbf0ce"]
    for i,group in enumerate(GROUPS):
        for j,row in enumerate(group):
            motif=row[-1]
            if (original := wave100(motif) or wave85(motif) or wave75(motif) or wave65(motif) or wave55(motif) or expanded_vignette(motif)) is not None:
                (OUT/f"play-{motif}.svg").write_text(original,encoding="utf-8")
                continue
            rng=random.Random(i*6+j if j<6 else 1000+i*100+j)
            speck=''.join(f'<circle cx="{rng.randrange(18,462)}" cy="{rng.randrange(18,262)}" r="{rng.choice([1,1,2])}" fill="#bfa58b" opacity=".23"/>' for _ in range(70))
            svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 280"><rect width="480" height="280" rx="24" fill="{palette[i]}"/><path d="M24 215Q100 190 186 213T456 206V256H24Z" fill="#e2d7bf" opacity=".48"/>{speck}<ellipse cx="240" cy="145" rx="155" ry="104" fill="#fffdf7" opacity=".56"/>{scene(motif)}<path d="M37 44q9 -8 18 0q-9 8 -18 0M432 237q9 -8 18 0q-9 8 -18 0" stroke="#bba78b" fill="none" stroke-width="2"/></svg>'
            (OUT/f"play-{motif}.svg").write_text(svg,encoding="utf-8")
if __name__=="__main__":
    main()
