import streamlit as st
from html import escape
from pathlib import Path
import csv

st.set_page_config(page_title='Class media diary', page_icon='✳', layout='wide', initial_sidebar_state='expanded')
# Published aggregate values only. No student records or identifiers.
P={'Normal day':(0.77,3.41,1.72,6.80,1662,51),'Exam day':(1.33,2.87,1.49,6.77,162,67),'Deadline day':(1.71,2.26,1.84,6.66,147,72)}
D={'Exam days':dict(n=39,ai=.59,med=.49,aci=(.36,.85),ent=-1.04,eci=(-1.49,-.61),study=2.45,sci=(1.92,2.95),up=26,down=31,swap=21,bins=[14,17,8],before=.52,after=-.01,steady=(29,.55,-.95,20,24)), 'Deadline days':dict(n=34,ai=.85,med=.75,aci=(.54,1.17),ent=-.42,eci=(-.83,0),study=1.22,sci=(.59,1.94),up=28,down=25,swap=23,bins=[8,12,14],before=.83,after=.57,steady=(24,.89,-.19,22,None))}
colors=['#7838ec','#f6a35e','#28beb0','#d9d9de']
chapters=['00 · Start','01 · Our question','02 · What changed','03 · Who changed','04 · Is it just studying?','05 · Korea & society','06 · How to read']
if 'chapter' not in st.session_state: st.session_state.chapter=chapters[0]
if 'context' not in st.session_state: st.session_state.context='Exam days'
if 'steady' not in st.session_state: st.session_state.steady=False
if 'answer' not in st.session_state: st.session_state.answer=''
def navigate(c): st.session_state.chapter=c
st.markdown('''<style>
.stApp{background:#fff;color:#171717;font-family:Arial,sans-serif}.block-container{max-width:940px;padding:1.2rem 3rem 2rem} [data-testid="stSidebar"]{background:#f7f7f7;border-right:1px solid #eee;min-width:220px;max-width:250px} [data-testid="stSidebar"] .stButton button{justify-content:flex-start;text-align:left;border:0;background:transparent;width:100%;font-size:13px} [data-testid="stSidebar"] .stButton button[kind="primary"]{background:#e9e9e9;color:#151515} [data-testid="stHeader"]{background:rgba(255,255,255,.95)} h1,h2,h3{letter-spacing:-.035em} .brand{font-weight:700;font-size:15px}.muted{color:#777;font-size:12px}.top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #eee;padding-bottom:12px;margin-bottom:24px}.pill{border:1px solid #e5e5e5;border-radius:30px;padding:5px 10px;font-size:11px;color:#777}.bubble{background:#f3f3f3;border-radius:24px;padding:14px 19px;max-width:90%;margin:10px 0 25px auto;width:fit-content;font-size:14px}.check{color:#777;font-size:12px;margin-bottom:14px}.answer{font-size:16px;line-height:1.65;margin-bottom:15px}.card{border:1px solid #e8e8e8;border-radius:17px;padding:20px;margin:13px 0;background:#fff;box-shadow:0 1px 3px #00000006}.card h2{font-family:Georgia,serif;font-size:24px;margin:0 0 4px;letter-spacing:-.6px}.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:#666;margin:14px 0}.sq{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:5px}.bar{display:flex;gap:3px;height:31px;margin:6px 0 15px;align-items:stretch}.seg{border-radius:5px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:bold;overflow:hidden;white-space:nowrap}.barlabel{display:flex;justify-content:space-between;font-size:13px}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:15px 0}.metric{border-radius:13px;padding:15px;min-height:110px}.metric b{display:block;font-size:29px;letter-spacing:-1px;margin:6px 0}.metric small{font-size:12px;line-height:1.4;display:block;color:#555}.dots{display:flex;flex-wrap:wrap;gap:7px;max-width:540px;margin:12px 0}.dot{width:16px;height:16px;border-radius:50%;display:inline-block}.warning{border:1px dashed #e9a1a1;background:#fff5f4;border-radius:14px;color:#8a3232;padding:15px;font-size:12px;line-height:1.6;margin:14px 0}.compare{display:grid;grid-template-columns:1.25fr 1fr;gap:18px}.big{font-size:30px;font-weight:bold;letter-spacing:-1px}.line{display:grid;grid-template-columns:105px 1fr 48px;gap:8px;align-items:center;font-size:12px;margin:12px 0}.track{height:9px;background:#eee;border-radius:10px}.fill{height:100%;border-radius:10px}.note{font-size:12px;color:#666;line-height:1.55}.sub{font-weight:700;margin:16px 0 5px}.stButton button{border-radius:24px;font-size:12px}.stButton button[kind="primary"]{background:#171717;border-color:#171717;color:white}.stRadio [role="radiogroup"]{gap:8px} div[data-testid="stChatInput"]{border-radius:20px}.foot{text-align:center;color:#777;font-size:11px;margin-top:12px} @media(max-width:650px){.block-container{padding:1rem}.metrics{grid-template-columns:1fr}.compare{grid-template-columns:1fr}.line{grid-template-columns:95px 1fr 45px}}

/* Pointer-driven motion: nothing plays automatically on load. */
.card,.metric,.bubble,.warning,.seg,.dot,.line,.fill,.legend span,.stButton button {transition:transform .28s cubic-bezier(.2,.8,.2,1),box-shadow .28s,filter .25s,background-color .25s,border-color .25s,opacity .25s;}
@media (hover:hover) and (pointer:fine) {
.card:hover {border-color:#d8c8f6;box-shadow:0 10px 28px #39236a12;transform:translateY(-3px)}
.bubble:hover {transform:translateX(-5px);background:#ede8f8}
.metric:hover {transform:translateY(-8px) scale(1.035);box-shadow:0 12px 25px #39236a20;z-index:2}
.metric b {transition:transform .3s;transform-origin:left center}
.metric:hover b {transform:scale(1.13)}
.media-row {transition:opacity .25s}
.media-row:hover {opacity:1!important}
.bar {overflow:visible}
.seg {position:relative;overflow:visible;transform-origin:center;cursor:default;}
.bar:has(.seg:hover) .seg:not(:hover) {opacity:.38;filter:saturate(.65)}
.seg:hover {transform:translateY(-5px) scaleY(1.22);filter:saturate(1.2);box-shadow:0 6px 12px #0002;z-index:4}
.seg::after,.dot::after,.fill::after {content:attr(data-tip);position:absolute;bottom:calc(100% + 9px);left:50%;transform:translate(-50%,5px);opacity:0;pointer-events:none;white-space:nowrap;background:#202026;color:white;border-radius:7px;padding:7px 10px;font:11px Arial,sans-serif;box-shadow:0 4px 12px #0002;transition:opacity .18s,transform .18s;z-index:20}
.seg:hover::after,.dot:hover::after,.line:hover .fill::after {opacity:1;transform:translate(-50%,0)}
.dot {position:relative;cursor:default}
.dot:hover {transform:scale(1.65) translateY(-2px);box-shadow:0 3px 10px #7838ec44;z-index:10;filter:saturate(1.3)}
.dot::after {transform:translate(-50%,5px) scale(.7);transform-origin:bottom center}
.dot:hover::after {transform:translate(-50%,0) scale(.7)}
.line:hover {transform:translateX(4px)}
.fill {position:relative;transform-origin:left center}
.line:hover .fill {transform:scaleY(1.65);filter:saturate(1.25);box-shadow:0 2px 8px #7838ec33}
.line:hover .fill::after {transform:translate(-50%,0) scaleY(.606)}
.legend span:hover {transform:translateY(-2px);color:#171717}
.warning:hover {transform:translateY(-2px);box-shadow:0 5px 16px #b44a4a14}
.stButton button:hover {transform:translateY(-3px);box-shadow:0 5px 12px #0001;border-color:#b89ae8}
.stButton button:active {transform:scale(.97)}
[data-testid="stSidebar"] .stButton button:hover {transform:translateX(5px);background:#eee8f8}
.stRadio label {transition:transform .2s,background-color .2s;border-radius:10px}
.stRadio label:hover {transform:translateY(-2px);background:#f3edff}
}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;transform:none!important}}
</style>''',unsafe_allow_html=True)
def html(x): st.markdown(x,unsafe_allow_html=True)
def card(title,subtitle,body): html(f'<div class="card"><h2>{title}</h2><div class="muted">{subtitle}</div>{body}</div>')
def warn(x): html(f'<div class="warning"><b>△ Read with care.</b> {x}</div>')
def metric(label,value,detail,bg,fg): return f'<div class="metric" style="background:{bg}"><span style="color:{fg};font-size:12px">{label}</span><b>{value}</b><small>{detail}</small></div>'
def legend(names): return '<div class="legend">'+''.join(f'<span><i class="sq" style="background:{c}"></i>{n}</span>' for n,c in zip(names,colors))+'</div>'
def barline(label,val,maxval=100,color='#7838ec',suffix='%'):
 return f'<div class="line"><span>{label}</span><div class="track"><div class="fill" data-tip="{escape(label)}: {val:g}{escape(suffix)}" style="width:{val/maxval*100}%;background:{color}"></div></div><b>{val:g}{suffix}</b></div>'
html('''<style>
.block-container{max-width:1080px;padding-top:2rem}.card h2{font-family:Arial,sans-serif;font-size:21px}.card{padding:22px}.hero{padding:35px 8px 12px}.hero h1{font-size:43px;line-height:1.15;max-width:790px}.hero p{font-size:17px;color:#555}.tag{font-size:12px;color:#7838ec;font-weight:700;letter-spacing:.07em}.section{font-size:13px;color:#777;margin:22px 0 4px}.person{display:inline-block;width:18px;height:27px;position:relative;transition:transform .3s;cursor:default}.person:before{content:'';position:absolute;left:5px;top:0;width:9px;height:9px;border-radius:50%;background:currentColor}.person:after{content:'';position:absolute;left:2px;top:10px;width:15px;height:17px;border-radius:8px 8px 3px 3px;background:currentColor}.person:hover{transform:translateY(-6px) scale(1.35);filter:drop-shadow(0 4px 4px #7838ec55)}.distribution{display:flex;align-items:flex-end;justify-content:space-around;height:245px;padding:12px 0;gap:22px}.distcol{flex:1;max-width:130px;text-align:center}.diststack{height:205px;display:flex;flex-direction:column;justify-content:flex-end;gap:2px}.distpart{display:flex;align-items:center;justify-content:center;border-radius:4px;font-size:12px;font-weight:bold;transition:transform .25s,filter .25s;position:relative}.distpart:hover{transform:scale(1.1) translateY(-3px);filter:saturate(1.5);z-index:3}.distcol:hover .diststack{animation:rise .45s ease-out}@keyframes rise{0%{transform:scaleY(.92);transform-origin:bottom}100%{transform:scaleY(1);transform-origin:bottom}}.point{transition:r .2s;cursor:default}.point:hover{r:8;filter:drop-shadow(0 2px 4px #7838ec66)}.postit{background:#faf4df;border-radius:12px;padding:17px;margin:12px 0;transition:transform .3s,box-shadow .3s}.postit:hover{transform:rotate(-1deg) translateY(-4px);box-shadow:0 8px 18px #0001}.stExpander{transition:transform .25s}.stExpander:hover{transform:translateY(-2px)}.barlabel span{color:#777}.card:hover .big{color:#7838ec}.big{transition:color .25s}.stButton button{transition:all .25s}.stButton button:hover{transform:translateY(-3px)}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;transform:none!important}}
</style>''')
def heading(t,s): html(f'<div class="answer"><b>{t}</b> {s}</div>')
def cards(items): html('<div class="metrics">'+''.join(metric(*x) for x in items)+'</div>')
def section(t): html(f'<div class="section">{t}</div>')
def mix(selected):
 body=legend(['Generative AI','Entertainment','SNS + messenger','Other media'])
 for name,(a,e,c,t,n,u) in P.items():
  vals=[a,e,c,round(t-a-e-c,2)]; op=1 if selected==name else .55
  body+=f'<div class="media-row" style="opacity:{op}"><div class="barlabel"><b>{name} · {n:,} days</b><span>{t:.2f} h</span></div><div class="bar">'+''.join(f'<div class="seg" data-tip="{label}: {v:.2f} h" style="width:{v/7.1*100}%;background:{col};color:{"white" if j==0 else "#222"}">{v:.2f}</div>' for j,(v,col,label) in enumerate(zip(vals,colors,['AI','Entertainment','SNS','Other'])))+'</div></div>'
 card('Same media time, different mix','Mean hours per participant-day · all logged media · zero baseline',body+'<div class="note">Other media = total minus the three shown categories, using rounded report values. Self-estimated in 0.5 h steps.</div>')
def distribution():
 vals=[[48.6,31.1,12.2,8.2],[32.7,24.7,22.8,19.8],[27.9,21.1,29.3,21.8]]; labels=['0 h','0.5–1 h','1.5–2 h','Over 2 h']; cs=['#f0eafa','#c7b2f5','#9a73ed','#6531d2']
 body='<div class="distribution">'
 for name,vs in zip(P,vals):
  body+='<div class="distcol"><div class="diststack">'+''.join(f'<div class="distpart" title="{name}: {labels[i]} · {v}%" style="flex:{v};background:{cs[i]};color:{"white" if i>1 else "#33244e"}">{v:.0f}%</div>' for i,v in enumerate(vs))+f'</div><small>{name}</small></div>'
 body+='</div><div class="legend">'+''.join(f'<span><i class="sq" style="background:{c}"></i>{l}</span>' for c,l in zip(cs,labels))+'</div>'
 card('Daily AI time distribution','Share of logged days · hover each column or segment',body+'<div class="note">AI-free days fell from 48.6% to 27.9%; days over 2 h rose from 8.2% to 21.8%.</div>')
def weekly():
 # Only anchor values explicitly reported; no invented intermediate weekly observations.
 card('AI across the semester','Selected reported weekly anchors · not a complete weekly series','''<svg viewBox="0 0 600 155" width="100%" role="img" aria-label="AI hours: first week 0.50, midterm week 1.30, November approximately 0.70"><path d="M55 122 H555 M55 75 H555 M55 28 H555" stroke="#eee" fill="none"/><path d="M65 91 L300 28 L540 75" stroke="#7838ec" stroke-width="3" stroke-dasharray="6 5" fill="none"/><g fill="#7838ec"><circle class="point" cx="65" cy="91" r="5"><title>First week: 0.50 h</title></circle><circle class="point" cx="300" cy="28" r="5"><title>Oct 12 week: 1.30 h</title></circle><circle class="point" cx="540" cy="75" r="5"><title>November: approx. 0.7 h</title></circle></g><g font-size="13" fill="#444" text-anchor="middle"><text x="65" y="78">0.50 h</text><text x="300" y="16">1.30 h</text><text x="540" y="62">~0.70 h</text><text x="65" y="145">Early Sep</text><text x="300" y="145">Oct 12</text><text x="540" y="145">Nov</text></g></svg><div class="note">Dashed connectors guide the eye only. Midterm week was the peak; weekly CSV not supplied. Fewer students logged late in November.</div>''')
def context(turn_id):
 selected=st.radio('Compare with own normal days',list(D),horizontal=True,key=f'context_{turn_id}'); return D[selected]
def robust():
 with st.expander('Hmm… coincidence? · Four checks'):
  st.table({'Method':['Main mean','Median','10% trimmed mean','At least 3 context days','Coverage ≥70%'],'Exam (h)':[.59,.49,.49,.59,.55],'Deadline (h)':[.85,.75,.80,.82,.89]})
  st.caption('All four alternative calculations preserve the direction of AI change. Different subsets have different sample sizes.')
html("""<style>
.block-container{max-width:1220px!important}.hero h1{font-size:58px!important}.chaptertitle{font-size:44px;font-weight:800;letter-spacing:-1.8px;line-height:1.12;margin:15px 0 25px}.card h2{font-size:26px!important;line-height:1.15}.metrics:has(>.metric:nth-child(2):last-child){grid-template-columns:repeat(2,1fr)}.stampgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:18px;padding:18px 0}.stamp{border:3px double currentColor;border-radius:50%;aspect-ratio:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;transform:rotate(-8deg);font-size:14px;transition:transform .3s,box-shadow .3s}.stamp:nth-child(even){transform:rotate(7deg)}.stamp:hover{transform:rotate(0) scale(1.12);box-shadow:0 8px 20px #0002}.stamp b{font-size:19px}.sticky{background:#fff29c;padding:22px;transform:rotate(-2deg);box-shadow:3px 5px 8px #0002;margin:15px 8px;transition:transform .25s}.sticky:hover{transform:rotate(0) translateY(-6px) scale(1.03)}.sticky b{font-size:23px;font-style:italic}.slice{transition:stroke-width .25s,filter .25s;cursor:pointer}.slice:hover{stroke-width:58;filter:brightness(1.12)}.diststack{animation:rise .65s ease-out;transform-origin:bottom}.distcol:hover .diststack{animation:rise .55s ease-out}.person{animation:pop .35s both;animation-delay:calc(var(--i)*25ms)}@keyframes pop{from{opacity:0;transform:translateY(10px) scale(.5)}to{opacity:1;transform:none}}.person:hover{animation:none;transform:translateY(-7px) scale(1.3)}.scrap{border:1px dashed #ccc;padding:15px;border-radius:15px}.scrap .postit:nth-child(2){background:#f0eaff}.scrap .postit:nth-child(3){background:#e8f4ff}.scrap .postit:nth-child(4){background:#fff0e6}.coverart{background:linear-gradient(135deg,#f4edff,#fff);border:1px solid #eee;border-radius:28px;padding:30px;min-height:360px}.coverart svg{width:100%;transition:transform .4s}.coverart:hover svg{transform:scale(1.04) rotate(-2deg)}.stApp [data-testid="stMarkdownContainer"] p{line-height:1.6}.stApp{color:#181818}.card{overflow:visible}.stButton button{font-size:15px}.section{font-size:14px;font-weight:700}.mini{font-size:12px;color:#777}.sourceflag{background:#fff6dd;border:1px solid #e6cc80;padding:10px;border-radius:8px;font-size:12px;color:#6e5320}
</style>""")
def bigtitle(t): html(f'<div class="chaptertitle">{t}</div>')
def sticky(t,sub): html(f'<div class="sticky"><b>{t}</b><br><small>{sub}</small></div>')
def pict(n,color): return '<div class="dots">'+''.join(f'<span class="person" style="color:{color};--i:{i}" title="Aggregate group of {n} students"></span>' for i in range(n))+'</div>'
def donut():
 # Values reproduced from structure p.6, not measured class purposes.
 body='<svg viewBox="0 0 360 250" width="100%"><g transform="rotate(-90 180 120)">'
 offset=0
 for v,c,l in [(60.2,'#6743d6','Learning support'),(31.7,'#b7a4f0','Task efficiency'),(8.1,'#d2cfd8','Exploration')]:
  body+=f'<circle class="slice" cx="180" cy="120" r="78" fill="none" stroke="{c}" stroke-width="48" pathLength="100" stroke-dasharray="{v} {100-v}" stroke-dashoffset="{-offset}"><title>{l}: {v}%</title></circle>'; offset+=v
 body+='</g><text x="180" y="116" text-anchor="middle" font-size="17" font-weight="bold">AI uses</text><text x="180" y="137" text-anchor="middle" font-size="11">Structure figure</text></svg>'
 body+='<div class="legend"><span>🟣 60.2% Learning support</span><span>● 31.7% Task efficiency</span><span>● 8.1% Exploration</span></div><p><b>Exam days:</b> AI rose in step with study time.<br><b>Deadline days:</b> +34 min of AI even at equal study time.</p><div class="sourceflag">Percentages reproduced from the supplied structure illustration; population and original survey source not verified. They are not measured purposes of our class.</div>'
 card('Where they use AI?','Generative AI activities',body)
def render_chapter(idx, turn_id):
 if idx==0:
  left,right=st.columns([1,1.15],gap='large')
  with left:
   html('<div class="coverart"><div class="tag">MEDIA DIARY / TEAM 02</div><svg viewBox="0 0 320 300"><rect x="94" y="20" width="132" height="255" rx="24" fill="#222"/><rect x="102" y="34" width="116" height="225" rx="16" fill="white"/><rect x="116" y="65" width="88" height="46" rx="10" fill="#7838ec"/><text x="160" y="93" fill="white" text-anchor="middle" font-size="18">AI ✦</text><rect x="116" y="122" width="88" height="35" rx="8" fill="#f6a35e"/><path d="M151 132 L151 147 L168 139 Z" fill="white"/><rect x="116" y="168" width="88" height="35" rx="8" fill="#28beb0"/><text x="160" y="190" text-anchor="middle" fill="white">SNS</text><circle cx="160" cy="247" r="5" fill="#ddd"/><path d="M40 155 L40 65 M28 79 L40 65 L52 79" stroke="#7838ec" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M280 65 L280 155 M268 141 L280 155 L292 141" stroke="#f6a35e" stroke-width="6" fill="none" stroke-linecap="round"/></svg><b>Same time. Different media.</b></div>')
  with right:
   html('<div class="hero"><div class="tag">CLASS MEDIA DIARY</div><h1>Media shifts on exam and deadline days</h1><p>Did generative AI rise and entertainment fall?</p><p>Team 02 · 49 students · Sep 1–Nov 22, 2026</p></div>'); heading('Preview.','Total media time stayed the same, AI increased and entertainment decreased.'); st.button('Start →',type='primary',key=f'start_{turn_id}',on_click=ask,args=(1,))
 elif idx==1:
  bigtitle('Does the content on our screens change on study days?'); left,right=st.columns(2,gap='large')
  with left:
   card('Research question','', '<p>On exam and deadline days, do students use more generative AI instead of entertainment, compared with their own normal days?</p>'); card('Why ask this?','','<p>Even during exams, daily media time did not decrease, while study time increased. So what were we actually doing on our screens?</p>'); card('One message','','<p>See AI use as part of studying, rather than a habit to blame.</p>')
  with right:
   card('Our data','','<p><b>49 students · 83 days · 2,829 participant-days</b></p><p>Normal: <b>1,662</b> days / Exam: <b>162</b> days / Deadline: <b>147</b> days</p>'); cards([('AI','+0.59 h','Exam; deadline +0.85 h vs own normal','#f2ebff','#7838ec'),('Entertainment','−1.04 h','Exam days','#fff1e4','#a85c19'),('Total media','~6.8 h','Normal / exam / deadline','#e5f7f3','#167e73')]); card('Three steps to check','','<p>① Compare each student with their own normal days.<br>② Recheck with regression at equal study hours.<br>③ Confirm using four alternative calculations.</p>')
   with st.expander('Read the full conclusion ↗'): st.write('In this class, we observed that students used more generative AI and less entertainment media on their own exam and deadline days; compared with KISDI, this suggests that generative AI has become a regular study tool for students, used far more and more intensely than in the general population, but it does not prove that exams or deadlines cause this shift.')
 elif idx==2:
  bigtitle('Same time, different content'); left,right=st.columns(2,gap='large')
  with left:
   selected=st.radio('Select day type',list(P),horizontal=True,key=f'day_focus_{turn_id}'); mix(selected); a,e,c,t,n,u=P[selected]
   for label,detail in [('AI time',f'{a/.77:.1f}× normal day'),('Entertainment',f'{e-3.41:+.1f} h vs normal'),('Total media',f'{t:.2f} h vs 6.80 h — nearly unchanged')]:
    with st.expander(label+' ↗'): st.write(detail)
  with right:
   distribution(); html('<div class="note">AI-free days (light) ↓ · Days over 2 hours (dark) ↑</div>');
   if st.toggle('Show the shift ↑',key=f'shift_{turn_id}'): html('<div class="postit">0 hours: 49% → 33% → 28% ↓<br>Over 2 hours: 8% → 20% → 22% ↑</div>')
   weekly(); warn('Day-level analysis gives more weight to students who logged more often. Next: compare at the person level.')
 elif idx==3:
  bigtitle('My normal day vs my exam day'); left,right=st.columns(2,gap='large')
  with left:
   d=context(turn_id); card('Who changed?',f'{d["n"]} students · paired comparison',f'<div class="sub">More AI · {d["up"]} of {d["n"]}</div>'+pict(d['up'],'#33236c')+f'<div class="sub">Same or less AI · {d["n"]-d["up"]} of {d["n"]}</div>'+pict(d['n']-d['up'],'#b9a6e5')+'<div class="note">Groups below five are combined for privacy.</div>'); cards([('Mean change',f'{d["ai"]:+.2f} h',f'95% CI [{d["aci"][0]:.2f}, {d["aci"][1]:.2f}]; median +{d["med"]:.2f} h','#f2ebff','#7838ec'),('AI ↑ Entertainment ↓',f'{d["swap"]} of {d["n"]}','Students','#fff1e4','#a85c19')])
  with right:
   card('How much did they change?','', ''.join(barline(l,n,20,c,' people') for l,n,c in zip(['Same or less / small change','A little more','Over 1 hour'],d['bins'],['#c5b8ef','#9b80ed','#7838ec']))+'<p>Even on the same exam day, the size of each person’s response differs. Every group has at least five students.</p>'); sticky('Hmm… coincidence?','TAP TO CHECK ↗'); robust(); card('Without the biggest increases','','<p>Even after excluding students who increased AI by more than an hour, AI use still rose by about 15 minutes a day.</p>'); warn('Groups below five are hidden; individual student values are never shown.')
 elif idx==4:
  bigtitle('Is it just studying?'); left,right=st.columns(2,gap='large')
  with left:
   heading('Exam-day AI rose with extra study.','Deadline-day AI rose beyond that.'); body='<div class="legend"><span>● Extra-study-associated AI</span><span>🟣 AI beyond study time</span></div>'
   for label,parts,total in [('Exam day',[31,0],31),('Deadline day',[16,34],50)]:
    body+=f'<div class="sub">{label} · +{total} min AI</div><div class="bar">'+''.join(f'<div class="seg" data-tip="{v} min" style="width:{v/55*100}%;background:{c};color:{fg}">{v} min</div>' for v,c,fg in zip(parts,['#c4b3ee','#6743d6'],['#222','white']) if v)+'</div>'
   card('What if study hours were equal?','Light: associated with extra study · Dark: remaining at equal study hours',body+'<p>Exam: +0.52 → −0.01 h. Deadline: +0.83 → +0.57 h.</p><div class="note">These are model associations, not observed AI purposes.</div>'); st.code('AI time ~ day type + study hours + student fixed effects',language=None)
   with st.expander('Variable selection ↗'): st.table({'Variable':['Day type','Study hours','Student fixed effects','Sleep, stress, mood'],'Decision':['Include','Include','Include','Exclude'],'Why':['Compare contexts','Account for study time','Account for stable differences','May be outcomes of AI use']})
  with right:
   heading('What did students use AI for?','No purpose was recorded, so we use indirect evidence.'); cards([('Days with friends','−0.32 h','AI use fell; if it were leisure, we might expect an increase.','#f2ebff','#7838ec'),('Moves with study','0.45','Within-student correlation','#e5f7f3','#167e73'),('Late-night AI','4 → 7 → 11%','Normal / exam / deadline','#fff1e4','#a85c19')]); card('Devices used for AI','',barline('PC / laptop',77)+barline('Smartphone',18,color='#bda7ed')+'<p>AI is mostly used on PCs and laptops, suggesting a tool used at a desk while studying.</p>');
   with st.expander('What if we exclude the biggest increases?'): st.write('Both exam and deadline AI use still increased by +0.24 hours (about 15 minutes).')
   warn('These changes occurred together within students; we cannot say exams caused AI use.')
 elif idx==5:
  bigtitle('Korea vs our class'); left,right=st.columns(2,gap='large')
  with left:
   card('Generative AI use','Our class and KISDI', ''.join(barline(l,v,color=c) for l,v,c in [('Our class',96,'#7838ec'),('Korea, 20s',92.6,'#b5a4e8'),('Korea, 19–69',78.1,'#b5a4e8'),('Korea, 18–72',38.9,'#b5a4e8')])); card('Minutes on a day of AI use','','<div class="big">50 min &lt; <span style="color:#7838ec">86 min</span></div><p>Korean AI users (49.6 min, rounded) vs our class · +36 min a day · about 1.7×</p>'); sticky('Is it fair?','TAP TO CHECK ↗')
   with st.expander('Comparison of measurement, period and population'): st.table({'':['Measurement','Period','Population'],'Our class':['Daily self-logs','12 weeks','49 students'],'KISDI':['Survey estimates','Annual / recent 3 months','Different age groups']}); st.write('KISDI does not have equivalent exam/deadline or study-hour indicators.')
   warn('Daily logs vs annual surveys: approximate comparison only.');
   with st.expander('Sources ↗'): st.markdown('[KISDI official website](https://www.kisdi.re.kr/) · 2025 Intelligent Information Society User Panel; 2025 Value-added Telecommunications Survey; Korea Media Panel.')
  with right:
   donut(); card('In our university life','Social context from the supplied structure','<div class="scrap"><div class="postit"><b>Assessment and academic integrity</b><p>AI cheating has occurred repeatedly in university exams, and many universities lack guidelines.</p></div><div class="postit"><b>Reading goes digital</b><p>Adult reading rate is at a record low of 38.5%; people in their twenties read more e-books than paper books.</p></div><div class="postit"><b>Time pressure and burnout</b><p>On exam days, extra study time came from sleep (−1.55 h) and entertainment (−1.04 h); stress rose by 1.31 points. Could students use AI to reduce pressure?</p></div></div><div class="sourceflag">Social claims and sleep figure are reproduced from the structure; original evidence was not supplied for verification. The proposed burnout link is a hypothesis.</div>')
   with st.expander('Source links ↗'): st.markdown('[KISDI](https://www.kisdi.re.kr/) · Exact article links for the additional social claims were not supplied.')
 else:
  bigtitle('What this data cannot tell us'); left,right=st.columns(2,gap='large')
  with left:
   card('Teacher’s note','Four limitations','<div class="scrap"><p><b>Measurement</b> · Time is self-estimated; we do not know what AI was used for.</p><p><b>Sample</b> · Only 49 students in one class; exam days are self-labelled.</p><p><b>Model</b> · Changes occur together, not necessarily because of each other.</p><p><b>Comparison</b> · Daily logs and annual surveys allow only approximate comparisons.</p></div>'); card('Fairness check','','<p>18 of 49 students logged fewer than 70% of days. Does this change the results?</p><p>Even among steady loggers, AI rose: <b>+0.55 h</b> on exams (20 of 29) and <b>+0.89 h</b> on deadlines (22 of 24).</p>'); html('<div class="metrics"><div class="postit" style="background:#ffe5e5"><b>CAUTION</b><p>Exams do not cause AI use. More AI is not good or bad.</p></div><div class="postit" style="background:#e2eaff"><b>NEXT QUESTION</b><p>What is AI used for on deadline days?</p></div></div>'); card('Tomorrow’s to-do','','<p>Add just one diary question: “What did you use AI for today?” Then we can directly check its purpose.</p>')
  with right:
   card('From raw diary to this dashboard','Method note · how we got here','<p>☑ Freeze: logs through Nov 22, 49 students.<br>☑ Clean: impossible values set to NA, no rows deleted in value cleaning.<br>☑ Blank AI box: counted as 0 h on media diary days.<br>☑ Methods: own-baseline change, confidence intervals, regression.</p>'); card('Can we trust it?','Four checks','<div class="stampgrid"><div class="stamp" style="color:#b78136">MEASUREMENT<b>Caution</b>Self-report</div><div class="stamp" style="color:#687abb">SAMPLE<b>Class only</b>No generalising</div><div class="stamp" style="color:#278e73">STABILITY<b>AI rise: stable</b>Checks agree</div><div class="stamp" style="color:#278e73">REPRODUCIBLE<b>Pass*</b>Report scripts rerun</div></div><div class="note">*Original report documents R reruns; this dashboard uses published values.</div>'); card('Privacy','','<p>No student IDs, groups of five or more only, no rankings.</p>'); card('AI transparency','','<p>Claude helped draft the original code. All figures were rechecked in R (see 05_ai_log). This dashboard was implemented with ChatGPT.</p>')

# Conversation layer. Each turn has independent widget state.
QUESTIONS = [
 'What can you tell me about our media habits?',
 'What are we trying to find out?',
 'Did our media habits change on exam and deadline days?',
 'Did everyone respond in the same way?',
 'Why did we use more AI? Was it just studying?',
 'How do we compare with the rest of Korea?',
 'Can we really trust these findings?']
INTROS = [
 'Let’s explore how our class used media when academic life got busy. Here is the story in one glance.',
 'We wanted to understand what students did on their screens, not simply how long they used them. Here is our question, data and approach.',
 'Yes. Total media time stayed almost unchanged, but the mix shifted toward generative AI and away from entertainment. Let’s look at the daily composition and distribution.',
 'Not everyone. Comparing each student with their own normal days reveals very different responses. Here are the paired results and four robustness checks.',
 'Exam days and deadline days tell different stories. The increase almost disappears on exam days after accounting for study hours, but remains on deadline days.',
 'Our class reports intensive AI use. We can place that in a national context, as long as we keep the differences in measurement in mind.',
 'We checked measurement, sample, stability and reproducibility. The rise in AI is consistent, but there are important limits to what these records can tell us.']
if 'history' not in st.session_state:
 st.session_state.history=[]
 st.session_state.serial=0
 st.session_state.fresh=None

def ask(idx, question=None):
 st.session_state.serial+=1
 uid=st.session_state.serial
 st.session_state.history=st.session_state.history+[(uid,idx,question or QUESTIONS[idx])]
 st.session_state.fresh=uid

def reset_chat():
 st.session_state.history=[]
 st.session_state.fresh=None

def classify(q):
 import re
 q=q.casefold().strip()
 for i,v in enumerate(QUESTIONS):
  if q==v.casefold(): return i
 rules=[(6,r'limit|trust|privacy|caus|fairness|reliab|missing|clean|ethic|reproduc|한계|개인정보|신뢰'),(5,r'korea|kisdi|national|society|nationwide|한국|전국|비교 조사'),(4,r'stud(y|ying)|regression|device|friend|purpose|why|공부|회귀|기기|이유'),(3,r'everyone|individual|respond|robust|median|confidence|student[s]? (increase|decrease)|how many|개인차|학생별|민감도'),(1,r'research question|trying to find|data collection|sample size|research goal|연구 질문|데이터 수집'),(2,r'exam|deadline|media|entertainment|screen|distribution|weekly|ai use|시험|마감|오락|미디어'),(0,r'overview|start|summary|introduce|hello|hi\b|시작|요약')]
 return next((i for i,pat in rules if re.search(pat,q)),None)

def submit_question():
 q=st.session_state.get('composer','').strip()
 if q: ask(classify(q),q)

html('''<style>
.block-container{max-width:1040px!important;padding:1.5rem 2.5rem 4rem!important}.chatbrand{font-size:17px;font-weight:700;letter-spacing:-.5px}.chatmark{width:32px;height:32px;border-radius:50%;background:#171717;color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:21px;flex-shrink:0}.assistantline{display:flex;align-items:center;gap:10px;font-size:14px;font-weight:650;margin:14px 0}.assistantline small{color:#777;font-weight:400}.bubble{font-size:16px;max-width:82%;padding:13px 20px;background:#f1f1f1;line-height:1.5;overflow-wrap:anywhere}.chatintro{font-size:17px;line-height:1.7;margin:4px 0 18px}.word{display:inline;animation:wordin .18s both;animation-delay:calc(var(--i)*23ms)}@keyframes wordin{from{opacity:0}to{opacity:1}}.turnend{border-bottom:1px solid #eee;margin:24px 0 35px;padding-bottom:12px;color:#777;font-size:12px}.welcome{text-align:center;padding:35px 0 12px}.welcome h1{font-size:44px!important;letter-spacing:-1.8px}.welcome p{color:#666;font-size:16px}.suggest{color:#777;font-size:12px;margin-top:20px}.chaptertitle{font-size:44px!important}.card h2{font-size:26px!important}.stButton button{min-height:40px}.chat-history-link{font-size:12px}.stApp [data-testid="stChatInput"]{border-radius:26px}.newturn{scroll-margin-top:80px}.turnend span{margin-right:12px} [data-testid="stSidebar"] a{color:#555;text-decoration:none;font-size:12px} [data-testid="stSidebar"] a:hover{color:#7838ec}.stApp [data-testid="stBottomBlockContainer"]{max-width:1040px} @media(max-width:700px){.block-container{padding:1rem!important}.chaptertitle{font-size:32px!important}.welcome h1{font-size:34px!important}.bubble{max-width:95%}} 
</style>''')
with st.sidebar:
 html('<div class="chatbrand">✳ &nbsp; Media Diary GPT</div>')
 st.button('＋ New conversation',key='newchat',on_click=reset_chat,use_container_width=True)
 st.caption('EXPLORE THE DATA')
 for i,c in enumerate(chapters):
  st.button(c,key=f'nav{i}',on_click=ask,args=(i,),use_container_width=True)
 if st.session_state.history:
  st.divider(); st.caption('THIS CONVERSATION')
  for uid,idx,q in st.session_state.history:
   html(f'<a href="#turn-{uid}">{escape(q[:65])}{"…" if len(q)>65 else ""}</a>')
 st.divider(); st.caption('Team 02 · ML4HS · 49 students · 83 days')
 st.caption('Aggregate data only · groups under 5 hidden')
 st.toggle('Reduce motion',key='reduce_motion')
 st.caption('Hover to explore · Click to reveal details')
if st.session_state.reduce_motion:
 html('<style>*,*::before,*::after{animation:none!important;transition:none!important;transform:none!important}</style>')
html('<div class="top"><span><b>Media Diary GPT</b> <span class="muted"> · Team 02 data</span></span><span class="pill">Self-logged · not causal</span></div>')
if not st.session_state.history:
 html('<div class="welcome"><div class="chatmark" style="width:48px;height:48px;font-size:30px">✳</div><h1>What would you like to know?</h1><p>Ask your data. Explore our class media diary, one question at a time.</p></div>')
 render_chapter(0,'welcome')
 html('<div class="suggest">SUGGESTED QUESTIONS</div>')
 for i in [1,2,3,5]:
  st.button(QUESTIONS[i]+' ↗',key=f'welcome_q{i}',on_click=ask,args=(i,),use_container_width=True)
else:
 for uid,idx,q in st.session_state.history:
  html(f'<div id="turn-{uid}" class="newturn"></div><div class="bubble">{escape(q)}</div><div class="assistantline"><span class="chatmark">✳</span><span>Media Diary GPT<br><small>Based on the Team 02 report</small></span></div>')
  intro=INTROS[idx] if idx is not None else 'I can answer questions about our class media diary using the report and its published aggregate results. I cannot verify that question from these sources. Try one of the suggested topics below.'
  if uid==st.session_state.fresh and not st.session_state.reduce_motion:
   intro=' '.join(f'<span class="word" style="--i:{j}">{escape(w)}</span>' for j,w in enumerate(intro.split()))
  else: intro=escape(intro)
  html(f'<div class="chatintro">{intro}</div>')
  if idx is not None: render_chapter(idx,uid)
  html('<div class="turnend"><span>✳ Report-based answer</span> Sources · Team 02 report §§1–8 · structure pp. 1–7 · ML4HS Weeks 10–15</div>')
 last=st.session_state.history[-1][1]
 suggestions=list(dict.fromkeys(([last+1] if last is not None and last<6 else [])+[3,4,5,6,2,1]))
 suggestions=[i for i in suggestions if i!=last][:3]
 html('<div class="suggest">SUGGESTED FOLLOW-UP QUESTIONS</div>')
 for i in suggestions:
  st.button(QUESTIONS[i]+' ↗',key=f'follow_{i}',on_click=ask,args=(i,),use_container_width=True)
 st.session_state.fresh=None
st.chat_input('Ask about our class media diary…',key='composer',on_submit=submit_question)
html('<div class="foot">Report-based offline answers · No API key required · Association, not causation.</div>')
