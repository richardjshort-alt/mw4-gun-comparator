"""Which rule best turns CODMunity's bare recoil capture into its meta-build capture?

Run: python3 validate_recoil_method.py
Each method is scored on guns it wasn't fitted to (leave one out). The best rule is then applied to the owner's bare traces.
Climb, drift and spread are CODMunity's bare and meta captures. The attachment percentages are for the build CODMunity
listed for each gun, read from search summaries of its pages on 2026-12-29. Its pages can't be opened automatically, so a
build may have changed since its capture. The M4 is left out: its captured build is unclear (recorded 74%; listed 54% with
the Locus optic, 84% with a holo). PATRIOT and AXION come from the owner's
screenshots. PATRIOT was captured on 2 Dec, the day a patch raised its barrel from 10% to 18%, so its cut may have been 46%
(leaving 54%), not 54% (leaving 46%). The SQUALL's
barrel (1%) is worked out from our own build's total. X-58, VEL and PPSH may be missing an attachment.
"""
import math,random
# name: listed attachment cuts (V), (H or None=same), bare/meta climb, bare/meta drift(signed), bare/meta spread, rpm, bareV, bareKick
G={
'AXION':([-30,-6,-4,-8],None,13.9,6.2,1.9,.4,1.1,.9,706,45.3,16.8),
'HAN 86':([-10,-6,-10],None,9.1,5.4,2.4,.8,1.2,1.0,741,41.9,19.3),
'OSPREY':([-30,-8,-8,-6],None,15,7.5,5.4,2.8,1.1,1.0,882,42.5,16.8),
'KASTOV':([-10,-6,-4,-7],None,32,25.7,11.9,8.8,1.4,1.2,600,51.9,17.2),
'PATRIOT':([-30,-6,-18],None,16.8,9.1,-3.5,-2.1,1.0,.9,645,51.2,35.1),
'SQUALL':([-10,-6,-1],None,13.7,11.4,-4.3,-3.6,1.3,1.2,674,50.4,17.1),
'ODEN':([-10,-6],None,17.2,11.9,-1.8,-1.3,1.3,1.1,414,49.4,59.4),
'CSG-35':([-6,-8,4],None,21.2,17.5,.5,.4,1.1,1.2,1200,39.6,49.3),
'STRIGA':([-6,-4,-23],None,19.4,11.4,.5,.5,1.9,1.3,651,56.1,298.3),
'ISO':([7,3,5],None,23.2,27.1,1.3,1.5,1.2,2.0,923,41.8,36.9),
'VEL 46':([-8,-8],[-8,-8,6],30.1,25,1.6,1.3,2.4,2.1,952,39.6,52.2),
'X-58':([6,3],None,14.9,14.7,.8,.8,1.1,1.6,800,36,34.6),
'PPSH':([-10],[-6,-10],36.8,37.6,6.6,9.5,3.0,3.4,1110,39.7,39.5)}
def D(over={}):
    o=[]
    for n,g in {**G,**over}.items():
        if g is None:continue
        v,h=g[0],g[1] or g[0];mul=lambda q:math.prod(1+a/100 for a in q)
        o.append(dict(n=n,V=1+sum(v)/100,H=1+sum(h)/100,VM=mul(v),R=g[3]/g[2],Dr=g[5]/g[4],b=abs(g[4]),S=g[7]/g[6],rpm=g[8],bv=g[9],k=g[10]))
    return o
def fit(f,gr,T,y):
    return min(gr,key=lambda p:sum(abs(f(d,p)-d[y]) for d in T))
F=lambda a,b,n=81:[a+(b-a)*i/(n-1) for i in range(n)]
C={'no change at all':(lambda d,p:1,[0]),'ADD listed % (now)':(lambda d,p:d['V'],[0]),'MULTIPLY listed %':(lambda d,p:d['VM'],[0]),
'listed x constant':(lambda d,p:p*d['V'],F(.7,1.2)),'listed ^ power':(lambda d,p:d['V']**p,F(.3,2.5)),
'partial (1-w+w*listed)':(lambda d,p:1-p+p*d['V'],F(.2,2)),
'centering, same all':(lambda d,p:(d['V']-p)/(1-p),F(-.5,.45)),
'centering by fire rate':(lambda d,p:max(0,(d['V']*d['bv']-p*60/d['rpm'])/(d['bv']-p*60/d['rpm'])),F(-50,150)),
'extra for big gun kick':(lambda d,p:d['V']-p*math.log(d['k']/17),F(-.1,.2)),
'average of the others':(lambda d,p:p,F(.4,1.2))}
def score(L,y,C,show=True):
    r={}
    for n,(f,gr) in C.items():
        e=[]
        for i,d in enumerate(L):
            p=fit(f,gr,L[:i]+L[i+1:],y);e.append(f(d,p)-d[y])
        r[n]=e
        if show:print(f"  {n:26} avg miss {100*sum(map(abs,e))/len(e):5.1f} pts  worst {100*max(map(abs,e)):4.0f}  bias {100*sum(e)/len(e):+5.1f}  fit {fit(f,gr,L,y):.2f}")
    return r
def corr(a,b):
    A,B=sum(a)/len(a),sum(b)/len(b);return sum((x-A)*(z-B) for x,z in zip(a,b))/math.sqrt(sum((x-A)**2 for x in a)*sum((z-B)**2 for z in b))
L=D();print('CLIMB kept: listed vs recorded');[print(f"  {d['n']:8} listed {100*d['V']:.0f}  recorded {100*d['R']:.0f}  miss {100*(d['V']-d['R']):+.0f}") for d in L]
print('corr %.2f'%corr([d['V'] for d in L],[d['R'] for d in L]));r=score(L,'R',C)
random.seed(1);x=[d['V'] for d in L];y=[d['R'] for d in L];c=corr(x,y);print('chance p',sum(corr(x,random.sample(y,len(y)))>=c for _ in range(20000))/20000)
b=[abs(v) for v in r['ADD listed % (now)']]
for n,e in r.items():
    q=[abs(v)-w for v,w in zip(e,b)];m=sorted(sum(random.choice(q) for _ in q)/len(q)*100 for _ in range(4000));print(f"    vs ADD: {n:26} {sum(q)/len(q)*100:+.1f} (95% {m[100]:+.1f}..{m[3900]:+.1f})")
print('sens: PATRIOT 18% barrel, no PPSH');score(D({'PATRIOT':([-10,-6,-18],)+G['PATRIOT'][1:],'PPSH':None}),'R',C)
print('M4 recorded .74; listed 54 with Locus, 84 with holo')
Q=[d for d in L if d['b']>=1.3];print('DRIFT (bare >=1.3%)',[(d['n'],round(100*d['H']),round(100*d['Dr'])) for d in Q],'corr %.2f'%corr([d['H'] for d in Q],[d['Dr'] for d in Q]))
CD={'no change':(lambda d,p:1,[0]),'listed horizontal':(lambda d,p:d['H'],[0]),'recorded climb change':(lambda d,p:d['R'],[0]),'power':(lambda d,p:d['H']**p,F(.3,2.5)),'partial':(lambda d,p:1-p+p*d['H'],F(.2,2)),'average':(lambda d,p:p,F(.3,1.2))};score(Q,'Dr',CD)
print('SPREAD',[(d['n'],round(100*d['V']),round(100*d['S'])) for d in L],'corr %.2f'%corr([d['V'] for d in L],[d['S'] for d in L]))
CS={'no change':(lambda d,p:1,[0]),'listed recoil':(lambda d,p:d['V'],[0]),'partial':(lambda d,p:1-p+p*d['V'],F(0,2)),'power':(lambda d,p:d['V']**p,F(0,2.5)),'average':(lambda d,p:p,F(.5,1.4))};score(L,'S',CS)
AR=[d for d in L if d['n'] in('AXION','HAN 86','OSPREY','KASTOV','PATRIOT','SQUALL','ODEN')];print('ARs only: climb');score(AR,'R',C);print('ARs spread');score(AR,'S',CS)

# CODMunity's "at 30 bullets" figure for a build is its full-magazine climb split evenly (full climb x 30 / magazine). This
# reproduces its printed number for HAN 86, KASTOV, CSG-35, STRIGA and AXION. If guns slow down as they spray, builds with
# longer magazines than the bare gun look steadier than they are. Climb ~ shots ^ power recovers how much they slow.
MAGS={'AXION':100/30,'HAN 86':45/30,'OSPREY':2,'KASTOV':1.5,'PATRIOT':2,'SQUALL':1.5,'ODEN':1.5,'CSG-35':40/28,'STRIGA':2,'ISO':40/30,'VEL 46':1,'X-58':1.5,'PPSH':53/71}
for d in L:d['m']=MAGS[d['n']]
slow=lambda T:1+sum(math.log(d['m'])*math.log(d['R']/d['V']) for d in T)/sum(math.log(d['m'])**2 for d in T)
random.seed(3);b=sorted(slow([random.choice(L) for _ in L]) for _ in range(8000))
print('CLIMB ~ SHOTS ^ %.2f (95%% %.2f..%.2f); the AXION and PATRIOT curves each give 0.74; the page uses 0.8'%(slow(L),b[200],b[7800]))
score(L,'R',{'ADD listed %':(lambda d,p:d['V'],[0]),'ADD, slowing climb':(lambda d,p:d['V']*d['m']**(p-1),F(.5,1.1))})
