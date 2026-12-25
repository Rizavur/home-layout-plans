"""flicker.py plan_a.json ... : faces of two different materials that lie in the same plane, overlap and are drawn with equal rank. They flicker
on screen (the model is stored in whole millimetres, so parts less than 1 mm apart end up level). Run it after changing furniture; what it
lists on a wall side or under a base is hidden and harmless."""
import sys,json,re,base64,collections
import numpy as np
def rank(layer,mat):
    if layer in('Walls_and_Beams','Ceiling','Structural_Highlight','Beams_Highlight'): return 0
    if layer=='Floor': return 0 if re.search('Homogeneous|Concrete|Vinyl_Greige_Seamless$',mat) else 1
    if layer in('Partitions','False_Ceiling','Ceiling_Wood','Toilet_Pipe_Boxups'): return 1
    if layer in('Doors','Windows','Lighting','Power_Points','LED_Strips'): return 3
    return 3 if re.search('Gold|Steel|Chrome|Brass|LED|Cove|Mirror|Art_|Handle|Shadow_Gap|Cushion|Linen|Diffuser|Grille|Trim|Reveal',mat) else 2
def tris(ch): return np.frombuffer(base64.b64decode(ch['b64']),np.int16).reshape(-1,3,3).astype(np.float64)
def run(path,quiet=False,minarea=150):
    d=json.load(open(path)); P=collections.defaultdict(list); modes=d.get('modes') or {}
    for ci,ch in enumerate(d['chunks']):
        if ch.get('v')==1 or ch['mat'].startswith('Cove_'): continue
        a=tris(ch); n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); L=np.abs(n)
        for ax in range(3):
            o=[i for i in range(3) if i!=ax]; m=(L[:,ax]>2*20)&(L[:,o[0]]==0)&(L[:,o[1]]==0)
            for t in np.nonzero(m)[0]: P[(ax,int(a[t,0,ax]),np.sign(n[t,ax]))].append((ci,a[t][:,o]))
    out=collections.Counter(); where={}
    for (ax,pos,sg),L in P.items():
        if len({d['chunks'][c]['mat'] for c,_ in L})<2: continue
        A=np.array([t for _,t in L]); C=np.array([c for c,_ in L]); lo=A.min(1); hi=A.max(1)
        order=np.argsort(lo[:,0]); 
        for ii,i in enumerate(order):
            for j in order[ii+1:]:
                if lo[j,0]>=hi[i,0]-1: break
                if C[i]==C[j]: continue
                a,b=d['chunks'][C[i]],d['chunks'][C[j]]
                if a['mat']==b['mat'] or rank(a['layer'],a['mat'])!=rank(b['layer'],b['mat']): continue
                G=('Kitchen_Glass_','Shower_Screen_','Yard_Laundry_','Option_')
                if a['layer']!=b['layer'] and any(a['layer'].startswith(g) and b['layer'].startswith(g) for g in G): continue
                if ax==1 and pos==0 and sg<0: continue
                w=min(hi[i,0],hi[j,0])-max(lo[i,0],lo[j,0]); h=min(hi[i,1],hi[j,1])-max(lo[i,1],lo[j,1])
                if w<2 or h<2 or w*h<minarea: continue
                k=tuple(sorted((a['layer']+'/'+a['mat'],b['layer']+'/'+b['mat']))); 
                if a['layer']!=b['layer'] and any(a['layer'] in m['hide'] and b['layer'] not in m['hide'] or b['layer'] in m['hide'] and a['layer'] not in m['hide'] for m in modes.values()) and not any(a['layer'] not in m['hide'] and b['layer'] not in m['hide'] for m in modes.values()): continue
                # exact overlap of the two triangles
                import cv2
                q,_=cv2.intersectConvexConvex(A[i].astype(np.float32),A[j].astype(np.float32))
                if q<minarea: continue
                out[k]+=q; x=[0,0,0]; oo=[z for z in range(3) if z!=ax]; x[ax]=pos; x[oo[0]]=(max(lo[i,0],lo[j,0])+w/2); x[oo[1]]=max(lo[i,1],lo[j,1])+h/2; where.setdefault(k,(round(x[0]),round(x[2]),round(x[1]),'xzy'[ax]))
    if not quiet:
        for k,v in out.most_common(60): print('%9.0f mm2'%v,k[0],'|',k[1],where[k])
    return out,where
if __name__=='__main__':
    for p in sys.argv[1:]: print('=====',p); run(p)
