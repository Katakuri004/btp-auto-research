"""Stress tests behind knowledge/reviews/proposal-v7.md. Public ExtraDrey masks and workbook only, exploratory.

Run from the project root: .venv/Scripts/python knowledge/reviews/proposal_v7_stress.py
A effect of marked metal on a whole-edge reading. B pairs where metal goes, stays or appears. C random clear stretches.
D laboratory design under the proposal's own uncertainty. E published VB_Max against the supplied masks.
"""
import sys
sys.path.insert(0,'docs/bachelors-proposal-v7/replication')
import natural as N, numpy as np
sys.stdout.reconfigure(encoding='utf-8')
UM=2.0; A={r['name']:r for r in N.ALL}
def ends(r):
    m=r['mask_strip'];worn=(m==85)|(m==255);tool=m>0;ok=worn.any(0)&tool.any(0)
    up=tool.argmax(0).astype(float);lo=m.shape[0]-worn[::-1].argmax(0).astype(float)
    return np.where(ok,up,np.nan),np.where(ok&(lo<m.shape[0]-6),lo,np.nan)
dil=lambda a:N.cv2.dilate(a.astype(np.uint8)[None],np.ones((1,11),np.uint8))[0].astype(bool)
def fit(u,clear):      # robust line through clear stretches
    x=np.arange(len(u));k=clear&np.isfinite(u)
    if k.sum()<60:return None
    for _ in range(3):
        p=np.polyfit(x[k],u[k],1);e=u-np.polyval(p,x);s=np.nanmedian(np.abs(e[k]));k=k&(np.abs(e)<=4*max(s,1))
    return np.polyval(p,x)
# A single-photo bias of the whole reading
rows=[]
for r in N.ALL:
    if r['parent'] not in('CT011','CT012','CT013') or r['t']==0 or r['mask_adh'].sum()<15:continue
    u,l=ends(r);a=r['mask_adh'];g=np.isfinite(u+l);c=g&~dil(a);f=fit(u,c)
    if f is None:continue
    w=(l-u)*UM;wf=np.where(a,l-f,l-u)*UM
    rows.append((r['name'],a[g].mean(),w[g].mean(),w[g].mean()-wf[g].mean(),np.nanmax(w[g])-np.nanmax(wf[g]),np.nanmean((f-u)[a&g])*UM))
R=np.array([q[1:] for q in rows]);print('A n',len(R),'marked share median/max',np.median(R[:,0]).round(3),R[:,0].max().round(3))
print(' mean width',R[:,1].mean().round(1),'effect on mean width: mean',R[:,2].mean().round(2),'max',R[:,2].max().round(1),'min',R[:,2].min().round(1),'| >15um:',(np.abs(R[:,2])>15).sum())
print(' effect on max width: mean',R[:,3].mean().round(1),'max',R[:,3].max().round(1),'>15um',(R[:,3]>15).sum(),'| metal above fitted edge',R[:,4].mean().round(1))
# contrasts for any (first,next) and any marked set
def pair(a,b,mark,exclude):
    s=N.shift(a,b)
    if s is None:return None
    (u0,l0),(u1,l1)=ends(a),ends(b);W=len(u0);i=np.arange(W)+s[0];g=(i>=0)&(i<len(u1));U,L=np.full(W,np.nan),np.full(W,np.nan)
    U[g],L[g]=u1[i[g]]-s[1],l1[i[g]]-s[1];bad=np.zeros(W,bool);bad[g]=b['mask_adh'][i[g]]
    ok=np.isfinite(u0+l0+U+L);on=ok&mark(a['mask_adh'],bad);off=ok&~dil(a['mask_adh'])&~dil(bad)
    if on.sum()<30 or off.sum()<60:return None
    f0,f1=fit(u0,off),fit(U,off)
    d=lambda v:(v[on].mean()-v[off].mean())*UM
    return d(U-u0),d(L-l0),d((L-l0)-(U-u0)),d((L-l0)-(f1-f0)),on.sum()*UM,(u0,l0,U,L,off)
V=N.series([r for r in N.ALL if r['parent'] in('CT011','CT012','CT013') and r['t']>0])
def show(n,o):
    o=[q for q in o if q];e=np.array([q[:4] for q in o]) if o else np.empty((0,4))
    print(n,'n',len(e),'upper,lower,width,width-from-fitted',e.mean(0).round(1),'sd',e.std(0,ddof=1).round(1) if len(e)>1 else '','width<0:',(e[:,2]<0).sum())
P=[(a,b) for v in V for a,b in zip(v,v[1:])]
show('B gone   ',[pair(a,b,lambda m,n:m&~n,0) for a,b in P])
show('B stayed ',[pair(a,b,lambda m,n:m&n,0) for a,b in P])
show('B appears',[pair(a,b,lambda m,n:~m&n,0) for a,b in P])
# placebo: random clear stretches as long as the real marked length
rng=np.random.default_rng(0);pl=[]
for v in N.series([r for r in N.ALL if r['t']>0 and r['mask_ok'].sum()>150]):
    for a,b in zip(v,v[1:]):
        q=pair(a,b,lambda m,n:~dil(m)&~dil(n),0)
        if not q:continue
        u0,l0,U,L,off=q[5];w=(L-l0)-(U-u0);x=np.flatnonzero(off)
        for _ in range(20):
            s=rng.integers(0,max(1,len(x)-80));k=np.zeros(len(off),bool);k[x[s:s+80]]=True;r=off&~k
            if r.sum()>60:pl.append((a['parent'],(w[k].mean()-w[r].mean())*UM))
z=np.array([q[1] for q in pl]);print('C placebo 160um clear stretches n',len(z),'mean',z.mean().round(1),'sd',z.std().round(1),'share <= -17.3:',(z<=-17.3).mean().round(3))
z3=np.array([q[1] for q in pl if q[0] in('CT011','CT012','CT013')]);print('  same three inserts sd',z3.std().round(1),'share<=-17.3',(z3<=-17.3).mean().round(3))

# D laboratory design, u = 5.97 um from the proposal
from scipy import stats
M=20000;u=5.97
def welch(mu,n,sd=0,signed=False):
    x=rng.normal(mu,np.hypot(u,sd),(M,n));y=rng.normal(0,u,(M,n))
    if not signed:x,y=abs(x),abs(y)
    v,w=x.var(1,ddof=1)/n,y.var(1,ddof=1)/n;df=(v+w)**2/(v*v/(n-1)+w*w/(n-1))
    return ((x.mean(1)-y.mean(1))>stats.t.ppf(.975,df)*(v+w)**.5).mean().round(2)
for mu in(5,10,17):print('D true shift',mu,'detected with 8 per group: |change|',welch(mu,8),'signed',welch(mu,8,0,True))
for k in(1.5,2,3):print('D no true shift, deposit readings',k,'x noisier: false effect with |change|',welch(0,8,u*(k*k-1)**.5),'signed',welch(0,8,u*(k*k-1)**.5,True))
for n in(8,10):
    x=rng.normal(0,u,(M,n));h=stats.t.ppf(.95,n-1)*x.std(1,ddof=1)/n**.5
    print('D harmless treatment passes the clear-control gate, n',n,((x.mean(1)-h>-5)&(x.mean(1)+h<5)&(abs(x)<=15).all(1)).mean().round(2))
x=rng.normal(0,5,(M,3,1))+rng.normal(0,3.16,(M,1,3));p=((x.max((1,2))-x.min((1,2)))<=15).mean();print('D nine readings within 15 um: one state',p.round(2),'both states',(p*p).round(2))
q=stats.binom.sf(7,10,.8)
for s in(.2,.3,.5):print('D both quotas filled and 8/10 usable in both, deposit share',s,round((stats.binom.cdf(30,40,s)-stats.binom.cdf(9,40,s))*q*q,2))

# E published labels
import re,zipfile,collections,xml.etree.ElementTree as T
z=zipfile.ZipFile('data/public/extradrey-v1/workbook.xlsx');m='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}';VB={}
for r in T.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(m+'row'):
    d={re.sub(r'\d','',c.get('r') or ''):''.join(q.text or '' for q in c.iter() if q.tag in(m+'v',m+'t')) for c in r}
    try:VB[(d['N'],round(float(d['R'])))]=float(d['AG'])
    except Exception:pass
print('labels',len(VB))
def ends(r):
    k=r['mask_strip'];w=(k==85)|(k==255);t=k>0;ok=w.any(0)&t.any(0)
    u=t.argmax(0).astype(float);l=k.shape[0]-w[::-1].argmax(0).astype(float);return np.where(ok,u,np.nan),np.where(ok&(l<k.shape[0]-6),l,np.nan)
dil=lambda a:N.cv2.dilate(a.astype(np.uint8)[None],np.ones((1,11),np.uint8))[0].astype(bool)
rows=[]
for r in N.ALL:
    v=VB.get((r['edge'],round(r['t'])))
    if v is None or r['t']==0:continue
    u,l=ends(r);a=r['mask_adh'];g=np.isfinite(u+l);c=g&~dil(a);x=np.arange(len(u));k=c.copy()
    if k.sum()<60:continue
    for _ in range(3):
        p=np.polyfit(x[k],u[k],1);e=u-np.polyval(p,x);k=k&(np.abs(e)<=4*max(np.nanmedian(np.abs(e[k])),1))
    f=np.polyval(p,x);w=(l-u)*2;wf=np.where(a,l-f,l-u)*2
    i=np.nanargmax(np.where(g,w,-1));rows.append((r['name'],r['parent'],r['t'],v,np.nanmax(w[g]),np.nanmax(wf[g]),np.nanmax(w[c]),bool(a[max(0,i-3):i+4].any()),a.sum()*2))
A=[q for q in rows if q[8]>=30];C=[q for q in rows if q[1] in('CT011','CT012','CT013') and q[8]==0]
def rep(n,q):
    q=np.array([[t[3],t[4],t[5],t[6]] for t in q],float);print(n,'n',len(q),'| label mean',q[:,0].mean().round(1),'| |label-max(silhouette)|',np.abs(q[:,0]-q[:,1]).mean().round(1),'bias',(q[:,1]-q[:,0]).mean().round(1),'| fitted edge under metal',np.abs(q[:,0]-q[:,2]).mean().round(1),'bias',(q[:,2]-q[:,0]).mean().round(1),'| clear only',np.abs(q[:,0]-q[:,3]).mean().round(1),'bias',(q[:,3]-q[:,0]).mean().round(1))
rep('with metal',A);rep('no metal, same inserts',C)
B=[q for q in A if q[7]];print('widest point lies on marked metal:',len(B),'of',len(A));rep('  those',B)
for q in B:print('   ',q[0],'label',round(q[3],1),'mask max',q[4],'fitted',round(q[5],1),'clear',q[6])
d={}
for (e,t),v in VB.items():d.setdefault(e,[]).append((t,v))
down=[(e,sum(b[1]<a[1]-10 for a,b in zip(sorted(v),sorted(v)[1:])),len(v)-1) for e,v in d.items()]
print('published VB_Max falls by >10 µm between visits:',sum(q[1] for q in down),'of',sum(q[2] for q in down),'steps on',sum(q[1]>0 for q in down),'of',len(down),'edges');print([q for q in down if q[0] in('CT011_1','CT012_4','CT013_2')])
print('CT012_4',[(t,round(v)) for t,v in sorted(d['CT012_4'])])
print('=== more')
print('any fall at all:',sum(b[1]<a[1]-1e-6 for v in d.values() for a,b in zip(sorted(v),sorted(v)[1:])),'; flat steps',sum(abs(b[1]-a[1])<1e-6 for v in d.values() for a,b in zip(sorted(v),sorted(v)[1:])))
import collections
for nm,q in(('metal',A),('none',C)):
    e=collections.defaultdict(list)
    for t in q:e[t[0].rsplit('_',2)[0]].append((t[4]-t[3],t[5]-t[3]))
    print(nm,{k:(len(v),np.mean(v,0).round(1).tolist()) for k,v in e.items()})
# falls in the supplied-mask maximum on the same visits
W=collections.defaultdict(list)
for q in rows:W[q[0].rsplit('_',2)[0]].append((q[2],q[4],q[3]))
f=[(b[1]-a[1]) for v in W.values() for a,b in zip(sorted(v),sorted(v)[1:])];print('mask maximum falls in',sum(x<0 for x in f),'of',len(f),'steps; by >10 µm in',sum(x<-10 for x in f))
