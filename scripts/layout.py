import json
D=7.4
segs=json.load(open('timeline/segs.json'))
# original animation scene boundaries (T)
T=[0,3.6,11.2,18.0,26.0,30.6,34.8,39.0,42.8,51.0,58.8,66.0,67.0,68.6,70.2,71.8,79.8,83.0]
lead=[0.55,0.5,0.5,0.5,0.45,0.4,0.4,0.4,0.45,0.45,0.5,0.45,0.25,0.25,0.25,0.25,0.55]
tail=[0.55,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.7,0.3,0.35,0.35,0.35,1.3,0.9]
O=[0.0]; place=[]
for k,(n,a,b) in enumerate(segs):
    orig=T[k+1]-T[k]
    need=lead[k]+(b-a)+tail[k]
    mins = orig*0.9 if k<11 else 0
    dur=max(need,mins)
    place.append({'name':n,'src_a':a,'src_b':b,'at':round(O[-1]+lead[k],3)})
    O.append(round(O[-1]+dur,3))
json.dump({'O':O,'T':T,'place':place,'main_end':O[-1]},open('timeline/layout.json','w'),indent=1)
for k,p in enumerate(place): print(f"{p['name']:9s} scene {O[k]:6.2f}-{O[k+1]:6.2f}  voice@{p['at']:6.2f} len {p['src_b']-p['src_a']:.2f}  stretch {(O[k+1]-O[k])/(T[k+1]-T[k]):.2f}")
print('main end',O[-1])

W=json.load(open('timeline/words.json'))
L=json.load(open('timeline/layout.json'))
pl={p['name']:p for p in L['place']}
def wt(scene,idx,off=0): p=pl[scene]; return round(p['at']+(W[idx][1]-p['src_a'])+off,3)
SUB=[(9.6,'email',26,0.35),(12.4,'signin',33,0.1),(16.3,'signin',44,0.1),
     (20.2,'tabs',67,0.0),(21.6,'tabs',76,0.05),
     (19.8+D,'date',87,0.1),(20.9+D,'date',93,0.0),
     (29.4+D,'pts',123,0.1),(36.2+D,'rest',153,0.3),
     (45.0+D,'submit',175,0.2),(48.2+D,'submit',185,0.15),
     (52.4+D,'overview',187,0.0),(54.4+D,'overview',196,-0.2)]
anch=[(o,t) for o,t in zip(L['O'],L['T'])]+[(wt(s,i,f),Tt) for Tt,s,i,f in SUB]
anch=sorted(anch,key=lambda x:x[1])
# verify monotonic
for (o1,t1),(o2,t2) in zip(anch,anch[1:]):
    assert o2>o1 and t2>t1,(o1,t1,o2,t2)
L['anchors']=anch; json.dump(L,open('timeline/layout.json','w'),indent=1)
print('anchors ok',len(anch))
