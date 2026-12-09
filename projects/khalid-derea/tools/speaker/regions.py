import json, re, sys, numpy as np
sys.path.insert(0,'.'); from spk import *
from faster_whisper import WhisperModel
M=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=4)
S=json.load(open(K+'spec.json'))
which=sys.argv[1]  # rice | milk | founded
out={}
for arg in sys.argv[2:]:
    c=arg.split(':')[0]
    W=[w for s in json.load(open(K+f'tx/{c}.json')) for w in s['w']]; T=[w[2].strip() for w in W]
    def first(pred, after=0):
        for i,t in enumerate(T):
            if W[i][0]>=after and pred(i,t): return W[i][0]
    qr=first(lambda i,t:'حبة' in t or (t=='رز' and i>0 and T[i-1]=='حبة'))
    qd=first(lambda i,t:'الفرق' in t or 'الاختلاف' in t, (qr or 0)+3)
    qm=first(lambda i,t:'حليب' in t or 'حاليب' in t, (qd or 0)+3)
    qf=first(lambda i,t:'تأسس' in t, (qm or 0)+2)
    end=len(load(c))/SR
    a,b={'rice':(qr,qd),'milk':(qm,qf),'founded':(qf,min(end,(qf or 0)+40))}.get(which,(None,None))
    if ':' in arg: a,b=map(float,arg.split(':')[1:]); a+=1.5
    if a is None or b is None: print(c,'window not found',qr,qd,qm,qf); continue
    a-=1.5
    x=load(c)
    host=[]
    for i,t in enumerate(T):
        if t in('كم','متى') and i+3<len(T):
            for j in range(i+1,min(i+7,len(T))):
                if 'الصورة' in T[j] or 'الدرع' in T[j]: host.append((W[i][0],W[j][1])); break
    guest=[(g['a'],g['b']) for v in S['videos'][:3] for g in v['segs'] if g['c']==c and not g.get('host')]
    H,_=vec(x,host); G,_=vec(x,guest)
    y=x[int(a*SR):int(b*SR)]; n=len(y)//160
    e=20*np.log10(np.sqrt((y[:n*160].reshape(n,160)**2).mean(1))+1e-7)
    e=np.convolve(e,np.ones(5)/5,'same'); thr=np.percentile(e,15)+7
    on=e>thr; regs=[]; i=0
    while i<n:
        if on[i]:
            j=i
            while j<n and on[j]: j+=1
            regs.append([i,j]); i=j
        else: i+=1
    m=[]
    for r in regs:
        if m and r[0]-m[-1][1]<22: m[-1][1]=r[1]
        else: m.append(r)
    print(f"== {c} {which} window {a:.1f}-{b:.1f}")
    rows=[]
    for i,j in m:
        if j-i<10: continue
        s,t=a+i/100,a+j/100
        v,_=vec(x,[(s,t)]); dh=np.linalg.norm(v-H); dg=np.linalg.norm(v-G)
        seg=x[int((s-0.25)*SR):int((t+0.25)*SR)]
        lv=20*np.log10(np.sqrt((x[int(s*SR):int(t*SR)]**2).mean())+1e-7)
        txt=" ".join(z.text.strip() for z in M.transcribe(seg,language="ar",condition_on_previous_text=False,vad_filter=False)[0])
        who='G' if dg<dh else 'h'
        rows.append([round(float(s),2),round(float(t),2),who,round(float(dh-dg),2),round(float(lv),1),txt])
        print(f"  {s:7.2f}-{t:7.2f} {who} margin {dh-dg:+5.2f} lvl {lv:5.1f} | {txt}",flush=True)
    out[c]=rows
json.dump(out,open(f'reg_{which}.json','w'),ensure_ascii=False)
