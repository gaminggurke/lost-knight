import sys, subprocess, numpy as np, glob, os
R=sys.argv[-1]
def lies(f):
    return np.fromfile(f,np.float32)
for f in sorted(glob.glob(R+'/*.f32')):
    x=lies(f); sr=22050; n=os.path.basename(f)[:-4]
    h=441; m=len(x)//h
    e=np.sqrt((x[:m*h].reshape(m,h)**2).mean(1)+1e-12); db=20*np.log10(e); pk=db.max()
    an=db>pk-26; seg=[]; i=0
    while i<m:
        if an[i]:
            j=i
            while j<m and an[j:j+8].any(): j+=1
            seg.append((i,j)); i=j
        else: i+=1
    out=[]
    for a,b in seg[:40]:
        s=x[a*h:b*h]
        if len(s)<1500: continue
        c=s[len(s)//4:len(s)//4+2048]; c=c-c.mean(); ac=np.correlate(c,c,'full')[len(c)-1:]; lo,hi=int(sr/900),min(int(sr/60),len(ac)-1)
        k=lo+ac[lo:hi].argmax(); S=abs(np.fft.rfft(s)); fr=np.fft.rfftfreq(len(s),1/sr); out.append('%.2f-%.2f f0=%d(%.1f) c=%d %ddB'%(a*.02,b*.02,sr/k,ac[k]/(ac[0]+1e-9),(S*fr).sum()/S.sum(),db[a:b].max()))
    print('TON',n,'%.2fs'%(len(x)/sr),'pk %d'%pk,'|',' ; '.join(out))