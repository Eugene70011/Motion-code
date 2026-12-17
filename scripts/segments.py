import json,numpy as np,soundfile as sf
W=json.load(open('timeline/words.json')); a,sr=sf.read('build/v48.wav')
hop=int(0.01*sr); n=len(a)//hop
env=np.array([20*np.log10(np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2))+1e-9) for i in range(n)])
TH=-47
act=env>TH
names=['intro','email','signin','tabs','date','address','pts','note','rest','submit','overview','ntitle','n1','n2','n3','n4','outro']
rng=[(0,9),(10,32),(33,55),(56,86),(87,101),(102,112),(113,128),(140,152),(153,174),(175,186),(187,209),(210,215),(216,225),(226,235),(236,247),(273,286),(287,301)]
def onset(t):
    lo=int((t-0.4)*100); hi=int((t+0.45)*100)
    # last inactive run (>=8 frames) before first active run of >=5 frames
    for i in range(max(lo,1),hi):
        if act[i:i+5].all() and not act[i-8:i].any(): return i/100
    for i in range(max(lo,1),hi):
        if act[i]: return i/100
    return t
def offset(t,limit):
    i=int((t+0.15)*100)
    while i<int(limit*100):
        if not act[i:i+12].any(): return i/100
        i+=1
    return limit
out=[]
for k,(n_,(i,j)) in enumerate(zip(names,rng)):
    on=onset(W[i][1]); lim=(W[j+1][1]+0.3) if j+1<len(W) else len(a)/sr
    off=offset(W[j][1],lim)
    out.append([n_,round(on-0.07,3),round(off+0.12,3)])
for k in range(1,len(out)):
    if out[k][1]<out[k-1][2]:
        m=(out[k][1]+out[k-1][2])/2; out[k-1][2]=m; out[k][1]=m
for o in out: print(o, round(o[2]-o[1],2))
json.dump(out,open('timeline/segs.json','w'))
