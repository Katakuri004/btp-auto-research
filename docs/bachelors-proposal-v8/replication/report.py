"""Audit Chapter 7, including the differences between archived and local fits.

No laboratory data. Python 3.11+ standard library for checks, Matplotlib for --plot.
"""
import json
from math import comb, pi, sin, radians, sqrt
from pathlib import Path
from statistics import NormalDist
import sys

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'figures'
db = json.loads((HERE / 'inputs.json').read_text(encoding='utf8'))
labels = ['CT017', 'CT018', 'CT019']
routes = ['from_0_ff','from_0_ffl','consecutive_ff','same_time_ff_to_ffl']


def wilson(k, n):
    p = k/n
    z = NormalDist().inv_cdf(.975)
    centre = p + z*z/(2*n)
    h = z*sqrt((p*(1-p) + z*z/(4*n))/n)
    return ((centre-h)/(1+z*z/n), (centre+h)/(1+z*z/n))


def chance(n, p, lo, hi):
    return sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(lo,hi+1))


def apparent(i, grid):
    c = db['geometry']['cases'][i]
    height = c['height_um']
    fraction = {'interior':0, 'qj_protruding':1, 'qj_straddle_half':.5, 'qj_masking':-1}[c['mode']]
    return [height*fraction if abs(x-500) <= c['width_um']/2 else 0. for x in grid]


def shifts(i, grid):
    return sum(apparent(i,grid))/len(grid)


def counts(data):
    return [[sum(x["supported"] for x in edge[route]) for edge in data["edges"].values()]
            for route in routes]


def check():
    assert list(db['edges']) == ['CT017_1','CT018_1','CT019_1']
    assert counts(db)==[[1,6,0],[1,9,2],[14,15,19],[15,16,21]]
    print('Archived numbers of supported pairs by route:', counts(db))
    assert all(x['raw_full']['bar_inlier_frac']==1 and not x['raw_full']['supported']
               for x in db['wrong'])
    print('Raw cross-edge matches:',[x['raw_full']['inliers'] for x in db['wrong']])
    print('After masking:',[x['cropped_interior']['inliers'] for x in db['wrong']])
    assert sum(x['absent_triplets'] for x in db['missing'].values()) == 42
    assert sum(x['texture_false_selections'] for x in db['missing'].values()) == 4
    rerun=json.loads((HERE/'recheck.json').read_text())
    print('Rerun:', counts(rerun))
    assert counts(rerun)==[[1,5,0],[1,8,2],[14,15,19],[15,16,21]]
    differences = []
    for key in db['edges']:
        for route in routes:
            for new,old in zip(rerun['edges'][key][route],db['edges'][key][route],strict=True):
                assert new.get('dt_s',new.get('t_s',new.get('pair'))) == old.get('dt_s',old.get('t_s',old.get('pair')))
                if new['supported'] != old['supported']:
                    differences.append((key, route, new['dt_s'], old['inliers'], new['inliers']))
    assert differences == [('CT018_1','from_0_ff',90,56,56),('CT018_1','from_0_ffl',180,67,65)]
    print("Changed decisions:", differences)
    wrong = [w['raw_full'] for w in rerun['wrong'] if w['raw_full']['supported']]
    assert len(wrong)==1 and wrong[0]['span_xy_px']==[869,783]
    assert wrong[0]['inliers']==37 and wrong[0]['bar_inlier_frac']==.9821
    assert not any(w['cropped_interior']['supported'] for run in (rerun,db) for w in run['wrong'])
    for name in db['scales']:
        assert db['scales'][name]['um_per_px_fwhm_mean']==rerun['scales'][name]['um_per_px_fwhm_mean']
    speed = 100000/(50*pi)
    volume = pi*(50**2-46**2)*100/4/1000
    minutes = 100/(.30*speed)
    print('One pass: rpm, axial mm/min, s, cm^3, cm^3/min:',speed,.30*speed,60*minutes,volume,volume/minutes)
    assert [round(speed),round(.30*speed),round(60*minutes,1),round(volume,2),round(volume/minutes,1)]==[637,191,31.4,30.16,57.6]
    print('Rotation in um at 1 mm:',1000*sin(radians(.3)))
    for i in [0,2,3,4,5]:
        c=db['geometry']['cases'][i]
        assert c['height_um']*c['width_um']==24000
        estimate=shifts(i,range(0,1001,100))
        assert round(estimate,3)==c['delta_w_geom_st11_um']
        print(c['mode'], c['width_um'], 'eleven / ten midpoints / 1 um shift:',
              estimate,shifts(i,range(50,1000,100)),shifts(i,range(1,1002,100)))
    b=db['budget']
    direct=sum(c['u_before_um']**2+c['u_after_um']**2-
               2*c['rho_01']*c['u_before_um']*c['u_after_um'] for c in b['components'])
    combined=b['var_before_um2']+b['var_after_um2']-2*b['cov_01_um2']
    assert abs(direct-combined)<.003
    assert abs(2*sqrt(combined)-b['U_k2_diff_um']) < .001
    print('Variance from rounded components and state totals:',direct,combined,'U:',2*sqrt(combined))
    print('MC standard uncertainty:',db['mc']['mc_u_diff_um'])
    for n,t in [(8,1.89458),(9,1.85955),(10,1.83311)]:
        print('Clear group n, maximum SD for mean 0 and 2:',n,5*sqrt(n)/t,3*sqrt(n)/t)
    for k in range(6,11):
        print(k,'of 10, Wilson 95%:', [round(100*x,1) for x in wilson(k,10)])
    for p in [.7,.8,.9,.95]:
        q=chance(10,p,8,10)
        print('Yield p, one and both groups:',p,q,q*q)
    for p in [.1,.2,.25,.3,.4,.5]:
        print('Screening p, both quotas in 40:',p,chance(40,p,10,30))


def draw():
    import matplotlib
    matplotlib.use('pdf')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,
                         'axes.linewidth':.8,'axes.labelsize':10,'legend.frameon':False,
                         'pdf.fonttype':42,'font.family':'DejaVu Sans','axes.axisbelow':True})
    dark,mid,light='#182c3c','#3d6974','#8d989b'

    def finish(fig,name):
        fig.savefig(OUT/(name+'.pdf'),bbox_inches='tight',pad_inches=.055,
                    metadata={'CreationDate':None,'ModDate':None})
        plt.close(fig)

    def frame(h=2.7):
        fig,ax=plt.subplots(figsize=(5.65,h))
        ax.grid(axis='y',color='#dcdfe1',lw=.55)
        return fig,ax

    fig,ax=frame(2.45)
    for theta,style,col in zip([.1,.3,.5],[':','-','--'],[mid,dark,mid]):
        ax.plot(range(0,1001,100),[x*sin(radians(theta)) for x in range(0,1001,100)],
                style,marker='o',color=col,ms=3,lw=1.5,label=f'{theta}°')
    ax.axhline(5,lw=1,color='#555',ls='-.')
    ax.text(5,5.3,'5 µm limit',fontsize=9)
    ax.set(xlim=(0,1000),ylim=(0,9.5),xlabel='Distance from fixed point (µm)',ylabel='Normal error (µm)')
    ax.legend(loc='upper left',ncol=3,columnspacing=1)
    finish(fig,'rotation')

    fig,axes=plt.subplots(2,1,figsize=(5.7,3.45),sharex=True,sharey=True)
    for ax,i in zip(axes,[2,3]):
        w = db['geometry']['cases'][i]['width_um']
        h = db['geometry']['cases'][i]['height_um']
        l,r=500-w/2,500+w/2
        ax.fill_between([0,1000],0,250,color='#dce4e5')
        ax.fill_between([l,r],250,250+h,color='#9eacaf')
        ax.plot([0,l,l,r,r,1000],[250,250,250+h,250+h,250,250],color=dark,lw=1)
        for x,y in zip(range(0,1001,100),apparent(i,range(0,1001,100))):
            ax.plot([x,x],[0,250+y],color=mid,lw=.65,ls=':')
            ax.scatter(x,250+y,s=18,color=dark,zorder=3)
        ax.text(12,345,f'{int(w)} × {int(h)} µm',fontsize=9)
        ax.set(xlim=(-12,1012),ylim=(-4,410),ylabel='Width (µm)',yticks=[0,125,250,375])
    axes[-1].set(xlabel='Position along the edge (µm)',xticks=list(range(0,1001,100)))
    finish(fig,'shapes')

    fig,ax=frame(2.95)
    for i,(name,edge) in enumerate(db['edges'].items()):
        for offset,route in enumerate(['from_0_ff','consecutive_ff']):
            y=6-3*i-offset
            for k,row in enumerate(edge[route]):
                ax.scatter(30*(k+1),y,s=45,marker='s',color=dark if row['supported'] else 'white',
                           edgecolors=dark,linewidths=.8)
        ax.text(635,5.5-3*i,labels[i],va='center',fontsize=9,weight='bold')
    ax.set(yticks=[6,5,3,2,0,-1],yticklabels=['First','Previous']*3,xticks=[30,150,300,450,600],
           xlabel='Cutting time of later view (s)',xlim=(8,726),ylim=(-1.65,6.65))
    ax.grid(False)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0)
    finish(fig,'matches')

    fig,axes=plt.subplots(3,1,figsize=(5.65,4.6),sharex=True)
    for idx,(ax,edge) in enumerate(zip(axes,db['edges'].values())):
        for route,label,marker,ls,col in [('from_0_ff','First view','o','-',dark),('consecutive_ff','Previous view','^','--',mid)]:
            rows=edge[route]
            ax.plot([30*(j+1) for j in range(len(rows))],[x['inliers'] for x in rows],
                    ls,marker=marker,lw=1.15,ms=3.6,color=col,label=label)
        ax.set(ylim=(-18,650),yticks=[0,250,500],xlim=(18,620))
        ax.text(.985,.86,labels[idx],transform=ax.transAxes,ha='right',fontsize=9,weight='bold')
        ax.grid(axis='y',color='#dcdfe1',lw=.5)
    axes[1].set_ylabel('Consistent feature matches')
    axes[0].legend(ncol=2,loc='lower left',bbox_to_anchor=(0,1))
    axes[-1].set(xlabel='Cutting time of later view (s)',xticks=[30,150,300,450,600])
    finish(fig,'inliers')

    fig,ax=frame(2.25)
    raw=[x['raw_full']['inliers'] for x in db['wrong']]
    inside=[x['cropped_interior']['inliers'] for x in db['wrong']]
    for sign,seq,col,label in [(-1,raw,dark,'Whole image'),(1,inside,light,'Flank interior')]:
        bars=ax.bar([i+sign*.18 for i in range(6)],seq,width=.36,label=label,color=col)
        ax.bar_label(bars,fontsize=9,padding=1)
    ax.set(ylabel='Consistent matches',xticks=range(6),xticklabels=['17–18','17–19','18–19']*2,ylim=(0,49))
    ax.text(1,-13,'150×',ha='center',va='top')
    ax.text(4,-13,'100×',ha='center',va='top')
    ax.axvline(2.5,color=light,lw=.65)
    ax.legend(ncol=2,loc='lower left',bbox_to_anchor=(0,1))
    finish(fig,'annotation')

    fig,ax=frame(2.55)
    cases=[5,0,4,3,2]
    v=[shifts(i,range(0,1001,100)) for i in cases]
    bars=ax.barh(range(5),v,color=[mid if x<0 else dark for x in v],height=.58)
    ax.bar_label(bars,labels=[f'{x:+.1f}' if x else '0' for x in v],padding=3,fontsize=9.5)
    ax.set(yticks=range(5),yticklabels=['Masking','Interior','Straddling','Wide','Narrow'],xlabel='Change in the eleven-position mean (µm)',xlim=(-33,44))
    ax.grid(False)
    ax.axvline(0,color='#444',lw=.8)
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y',length=0)
    finish(fig,'changes')

    fig,ax=frame(2.5)
    for seq,name,marker,col in [(range(0,1001,100),'Eleven stations','o',dark),(range(50,1000,100),'Ten midpoints','s',mid)]:
        ax.plot([0,1],[shifts(i,seq) for i in (2,3)],marker=marker,lw=1.6,color=col,label=name)
    ax.axhline(24,color=light,ls='--')
    ax.text(.5,23.35,'Continuous mean',color='#383838',ha='center',va='top',fontsize=9.5)
    ax.set(xticks=[0,1],xticklabels=['200 × 120 µm','600 × 40 µm'],ylabel='Apparent increase (µm)',ylim=(20,35),xlim=(-.18,1.18))
    ax.legend(ncol=2,loc='lower left',bbox_to_anchor=(0,1))
    finish(fig,'spacing')

    fig,ax=frame(2.6)
    b=db['budget']
    byname={c['name']:c['var_share_diff_pct'] for c in b['components']}
    weights=[byname[k] for k in ['remounting_error','registration_error','operator_variability','edge_localization']]
    weights.append(100-sum(weights))
    bars=ax.barh(range(5),weights,height=.56,color=[dark,mid,mid,mid,light])
    ax.bar_label(bars,fmt='%.1f%%',fontsize=9.5,padding=3)
    ax.set(yticks=range(5),yticklabels=['Remounting','Registration','Reader','Edge location','Other terms'],xlim=(0,56),xlabel='Share of modelled variance (%)')
    ax.invert_yaxis()
    ax.grid(False)
    finish(fig,'budget')

    fig,ax=frame(2.7)
    z=[k/1000 for k in range(1001)]
    for n,c,ls in [(20,light,':'),(30,mid,'--'),(40,dark,'-')]:
        ax.plot(z,[100*chance(n,t,10,n-10) for t in z],color=c,ls=ls,lw=1.8,label=f'{n} screened')
    ax.set(xlim=(0,1),ylim=(0,102),xlabel='Assumed fraction carrying a deposit',ylabel='Chance of both quotas (%)')
    ax.legend(ncol=3,loc='lower left',bbox_to_anchor=(0,1),fontsize=9.25,columnspacing=1.2)
    finish(fig,'screen')

    fig,ax=frame(2.62)
    for k in range(6,11):
        lo,hi=wilson(k,10)
        ax.plot([lo*100,hi*100],[k,k],color=mid,lw=1.3,marker='|',ms=9)
        ax.scatter(10*k,k,color=dark,s=28,zorder=3)
    ax.set(xlim=(20,103),ylim=(5.55,10.45),yticks=range(6,11),yticklabels=[f'{n} of 10' for n in range(6,11)],xlabel='Usable pairs (%)')
    finish(fig,'yield')


if __name__=='__main__':
    check()
    if '--plot' in sys.argv:
        draw()
