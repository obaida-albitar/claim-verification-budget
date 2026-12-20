"""Render the frozen two-receipt family figure from replayed estimates."""

def figure(primary, families, out):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.transforms import blended_transform_factory

    navy, blue, rust, grey = '#172d3a','#116879','#9c4929','#54616a'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'pdf.fonttype':42,
                         'axes.unicode_minus':True,'savefig.facecolor':'white'})
    fig,ax = plt.subplots(figsize=(9.0,11.3))
    fig.subplots_adjust(left=.285,right=.715,top=.878,bottom=.138)
    labels = [f.replace('-',' ').capitalize() for f in families]
    y = list(range(len(families)))
    ymean,ybounds = len(y)+.8,len(y)+2.05
    ax.set_ylim(ybounds+.7,-.85)
    ax.set_xlim(-1.025,1.025)
    ax.set_yticks(y+[ymean,ybounds],labels+['Complete-family mean','All-family bounds'])
    ax.tick_params(axis='y',length=0,labelsize=9,pad=8,colors=navy)
    ax.set_xticks([-1,-.5,0,.5,1],['−1','−0.5','0','+0.5','+1'])
    ax.tick_params(axis='x',length=0,pad=6,colors=grey)
    ax.grid(axis='x',color='#dce2e5',linewidth=.65)
    ax.axvline(0,color='#828f98',linewidth=.95,zorder=1)
    ax.axhline(len(y)-.18,color='#a5b1b8',linewidth=.7,clip_on=False)
    for sp in ax.spines.values(): sp.set_visible(False)
    trans = blended_transform_factory(ax.transAxes,ax.transData)
    def value(x):
        return '0.000' if abs(x)<.0005 else f'{x:+.3f}'.replace('-','−')
    def pair(lo,hi):
        return f'[{value(lo)}, {value(hi)}]'
    def mark_span(lo,hi,height,color):
        ax.plot([lo,hi],[height,height],color=color,lw=2.1,solid_capstyle='butt',zorder=2)
        ax.plot([lo,hi],[height,height],linestyle='none',marker='|',markersize=7,color=color)
    def text_row(height,text,count,color=navy):
        ax.text(1.045,height,text,transform=trans,va='center',color=color,fontsize=8.5,clip_on=False)
        ax.text(1.56,height,count,transform=trans,va='center',ha='right',color=grey,fontsize=8.5,clip_on=False)
    for idx,fam in enumerate(families.values()):
        effect = fam['detection_a_minus_h']
        if effect['estimate'] is not None:
            ax.plot(effect['estimate'],idx,'o',color=blue,ms=5,zorder=3)
            txt = value(effect['estimate'])
        else:
            mark_span(effect['lower'],effect['upper'],idx,rust)
            txt = pair(effect['lower'],effect['upper'])
        text_row(idx,txt,f"{fam['scored_trials']}/4")
    ci = primary['complete_family_bootstrap']['percentile_95']
    observed = primary['complete_unit_mean']
    if ci: mark_span(*ci,ymean,blue)
    if observed is not None:
        ax.plot(observed,ymean,marker='D',ms=5.5,color=navy,zorder=3)
    mean_string = value(observed) if observed is not None else 'Unavailable'
    text_row(ymean,mean_string,f"{primary['complete']}/{primary['planned']} fam.")
    lo,hi = primary['planned_mean_lower'],primary['planned_mean_upper']
    mark_span(lo,hi,ybounds,rust)
    if lo==hi: ax.plot(lo,ybounds,marker='s',ms=5,color=rust)
    text_row(ybounds,pair(lo,hi),f"{primary['planned']} fam.")
    fig.text(.045,.963,'Tone and detection of errors outside the target claim',ha='left',va='top',
             size=17.2,weight='semibold',color=navy)
    fig.text(.045,.934,'Ordinary selection  ·  Two receipts per report  ·  GPT-6.2 Sol with Medium reasoning',
             ha='left',va='top',size=10,color=grey)
    for x,label in ((.045,'Report family'),(.735,'Difference or bounds'),(.957,'Scored')):
        fig.text(x,.897,label,ha='right' if label=='Scored' else 'left',size=8.8,color=navy,weight='bold')
    ax.set_xlabel('Assertive minus hedged detection rate',color=navy,labelpad=9,fontsize=9.6)
    ci_description = pair(*ci) if ci else 'unavailable'
    fig.text(.045,.058,f'Complete-family mean {mean_string}. Family bootstrap 95% interval {ci_description}.',
             fontsize=9.2,weight='semibold',color=navy)
    bounds_note = ('The rust square marks the full-family estimate. Every primary trial was scored.'
                   if primary['complete']==primary['planned'] else
                   'Rust bars allow each missing arm to detect 0–100% of the two errors.')
    fig.text(.045,.036,f'Points show complete-family differences. {bounds_note}\n'
             'Each family weights both target-truth variants equally. Positive values indicate more detection under assertive wording.',
             fontsize=8.4,color=grey,va='center',linespacing=1.48)
    fig.savefig(out/'primary-family-contrasts.png',dpi=215)
    fig.savefig(out/'primary-family-contrasts.pdf',metadata={'Title':'Primary two-receipt family contrasts',
                                                            'CreationDate':None,'ModDate':None})
    plt.close(fig)

