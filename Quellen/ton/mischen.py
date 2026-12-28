# Mischt alle Spielgeraeusche aus ton/an (roh, 44100 mono) nach ton/wav
import numpy as np, wave, sys, os
R='/var/home/cornichon/Downloads/minigame/Quellen/ton/'; SR=44100; rng=np.random.default_rng(7)
def L(n,a=0,b=None):
    x=np.fromfile(R+'an/'+n+'.f32',np.float32).astype(float); return x[int(a*SR):None if b is None else int(b*SR)].copy()
def tempo(x,p):  # p<1: tiefer und laenger
    return np.interp(np.arange(0,len(x)-1,p),np.arange(len(x)),x)
def fil(x,lo=None,hi=None):
    n=len(x); m=n+4096; X=np.fft.rfft(x,m); f=np.fft.rfftfreq(m,1/SR)
    if hi: X/=np.sqrt(1+(f/hi)**4)
    if lo: X*=(f/lo)**2/np.sqrt(1+(f/lo)**4)
    return np.fft.irfft(X,m)[:n]
def aus(x,ein=.004,aus_=.03):
    x=x.copy(); a=max(1,int(ein*SR)); b=min(len(x),max(1,int(aus_*SR))); x[:a]*=np.linspace(0,1,a)[:len(x[:a])]; x[-b:]*=np.linspace(1,0,b); return x
def lau(x,db=-14,w=.06):
    h=int(w*SR); c=np.cumsum(np.r_[0,x**2]); r=np.sqrt(max((c[h:]-c[:-h]).max()/h if len(x)>h else (x**2).mean(),1e-12)); return x*10**(db/20)/r
def mix(*t):  # (klang, zeit, db)
    n=max(int(z*SR)+len(x) for x,z,_ in t); o=np.zeros(n)
    for x,z,d in t: i=int(z*SR); o[i:i+len(x)]+=lau(x,-14+d)
    return o
def hall(x,s=1.2,nass=.25,tief=5000):
    n=int(s*SR); o=[]
    for k in range(2):
        ir=rng.normal(size=n)*np.exp(-6*np.arange(n)/n); ir[:int(.012*SR)]=0; ir=fil(ir,150,tief); ir/=np.sqrt((ir**2).sum()); m=len(x)+n
        o.append(np.r_[x,np.zeros(n)]+nass*np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(ir,m),m)[:m])
    return np.stack(o,1)
def raus(n,x,db=-14,ein=.003,aus_=.04):
    st=x.ndim==2; y=x if st else x[:,None]
    y=np.stack([aus(y[:,k],ein,aus_) for k in range(y.shape[1])],1)
    m=y.mean(1); g=(lau(m,db)@m)/(m@m+1e-12); y=y*g; y=np.where(abs(y)>.6,np.sign(y)*(.6+.38*np.tanh((abs(y)-.6)/.38)),y)
    w=wave.open(R+'wav/'+n+'.wav','wb'); w.setnchannels(y.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
    print('TON %-16s %.2fs spitze %.2f'%(n,len(y)/SR,abs(y).max()))
# --- Stimme der Ritterin: eine klare Stimme (Warfork, CC0), kurz und ohne Effekte
def frau(n,p=1.0): return aus(fil(tempo(L('female_'+n),p),160,None),.003,.05)
for i,n in enumerate(('jump_2','dash_2','jump_1')): raus('frau_hieb%d'%(i+1),frau(n))
for i,n in enumerate(('dash_1','pain100')): raus('frau_schwer%d'%(i+1),frau(n))
raus('frau_e',hall(frau('dash_2',.97),.6,.06),aus_=.25); raus('frau_q',hall(frau('pain100',.97),1.2,.16),aus_=.5); raus('frau_sturz',hall(frau('dash_1',.98),.6,.06),aus_=.25)
for i,n in enumerate(('pain25','pain50')): raus('frau_schmerz%d'%(i+1),frau(n))
g2=L('g_gong_02')
# Tod: kurzer Laut, dann faellt sie mit der Ruestung hin (Aufkommen im Bild nach ca. 0,9 s), leiser tiefer Gong
raus('frau_tod',hall(mix((frau('pain100',.93),0,0),(aus(fil(L('d_sturz',.90,3.3),60,None),.01,.6),.78,-3),(fil(L('Audio_impactPunch_heavy_000'),None,1500),.88,-4),(aus(fil(tempo(g2,.5),None,1200),.01,1.2),.88,-7)),1.2,.10),aus_=.8)
raus('frau_absturz',hall(aus(frau('dash_1',.93),.003,.2),1.8,.30),aus_=.8)
# --- Schwert: echte Aufnahmen, je Schlag nur ein bis zwei Klaenge, kein Hall
def S(n,a,b,vor=.05,nach=.14): return aus(fil(L(n,max(0,a-vor),b+nach),70,None),.02,.10)
zs=[('s_schwung_a',2.90,3.10),('s_schwung_a',5.52,5.70),('s_schwung_a',8.18,8.34),('s_schwung_a',10.10,10.32),('s_schwung_a',11.92,12.18),('s_schwung_a',16.34,16.58),('s_schwung_b',4.68,4.80),('s_schwung_b',14.46,14.62),('s_schwung_b',19.98,20.14),('s_schwung_c',7.14,7.36),('s_schwung_c',10.76,10.98),('s_schwung_c',14.64,14.86)]
for i,z in enumerate(zs): raus('schwung%d'%(i+1),S(*z),aus_=.08)
for i,(a,b) in enumerate([(5.92,6.18),(9.94,10.16),(13.82,14.04),(17.76,18.04)]): raus('schwung_schwer%d'%(i+1),S('s_gross',a,b),aus_=.08)
st=[(3.10,3.30),(12.06,12.26),(14.34,14.54),(18.18,18.50),(21.90,22.20)]
for i,(a,b) in enumerate([(8.50,8.62),(9.98,10.08),(12.98,13.10),(17.16,17.32),(19.84,20.0),(21.60,21.74),(24.48,24.62),(26.58,26.74)]):
    raus('treffer%d'%(i+1),mix((S('f_dumpf',a,b,.01,.12),0,0),(S('s_stich',*st[i%5],.01,.10),.0,-7 if i%2 else -10)),ein=.001)
for i,((a,b),(c,d)) in enumerate(zip([(3.10,3.50),(5.50,5.78),(7.96,8.22)],[(3.04,3.42),(5.72,6.08),(9.52,9.86)])):
    raus('treffer_schwer%d'%(i+1),mix((S('f_faust',a,b,.01,.2),0,0),(S('f_polster',c,d,.01,.1),0,-1),(S('s_stich',*st[(i+2)%5],.01,.15),0,-8)),ein=.001)
for i,(a,b) in enumerate([(.20,.96),(4.54,5.18),(8.28,9.18)]): raus('krach%d'%(i+1),S('x_stein',a,b,.01,.3),ein=.001,aus_=.2)
raus('block',hall(mix((S('s_treffer',15.32,15.52,.01,.5),0,0),(L('Audio_impactPlate_heavy_001'),0,-3)),.5,.06),ein=.001,aus_=.3)
# --- Fluegel: Gans, tiefer gemacht, plus Luftstoss
sw=[tempo(L('Micro_Pack_Organic_Wooshes_Swish_%d'%k),.30) for k in (1,2,3,6)]
for i,t in enumerate((3.82,5.08,7.80,8.58)):
    g=tempo(fil(L('gans',t,t+.30),90,3800),.62); g*=np.minimum(1,np.arange(len(g))/(.05*SR))*np.exp(-np.arange(len(g))/(.16*SR))
    s=fil(sw[i],70,1500)[:int(.45*SR)]; raus('fluegel%d'%(i+1),mix((g,.03,-1),(aus(s,.05,.2),0,0)),ein=.03,aus_=.15)
raus('fluegel_falten',mix((tempo(fil(L('gans',2.6,3.3),120,4500),.8),0,0),(fil(sw[1],70,1500)[:int(.5*SR)],.05,-3)),ein=.05,aus_=.3)
# --- Zombies
zl=[('mann_stoehn',.32,1.14),('mann_stoehn',1.32,2.75),('mann_stoehn',5.28,7.3),('mann_stoehn',8.75,10.7),('tier',.59,1.57),('tier',2.13,3.79),('tier',6.0,7.3)]
for i,(n,a,b) in enumerate(zl):
    x=fil(L(n,a,b),70,3000); y=tempo(x,.74); y=y*(1+.35*np.sin(2*np.pi*27*np.arange(len(y))/SR+3*np.sin(np.arange(len(y))/9000))); raus('zombie%d'%(i+1),hall(np.tanh(lau(y,-12)*2.2),.9,.2,2500),ein=.08,aus_=.5)
for i,(a,b) in enumerate([(.24,.60),(2.30,2.70),(4.46,4.96),(6.22,6.62)]): raus('zombie_wut%d'%(i+1),tempo(fil(L('mann_knurr',a,b),80,4200),.72),ein=.01,aus_=.1)
for i,(n,a,b,p) in enumerate([('mann_knurr',7.92,8.76,.62),('tier',2.13,3.4,.60),('mann_stoehn',14.0,15.1,.66)]): raus('zombie_tod%d'%(i+1),hall(tempo(fil(L(n,a,b),70,3600),p),1.0,.25,2500),aus_=.6)
raus('umfallen',mix((L('Audio_impactPunch_heavy_000'),0,0),(fil(L('75_cc0_breaking_falling_hit_sfx_bfh1_rock_breaking_03'),None,2500),.02,-8)))
# --- Portale in der Wand
ge=fil(L('geist',10.6,13.6),60,2600)
raus('portal_auf',hall(mix((L('magic_portal_1'),0,0),(tempo(L('explosion_implosion_1'),.6)[::-1],0,-5),(aus(ge[:int(2.0*SR)],.3,1.2),.1,-6),(L('booms_and_bass_bass_rumble_short'),.1,-5)),1.6,.35),ein=.05,aus_=.8)
raus('portal_zu',hall(mix((aus(L('magic_portal_2')[:int(1.0*SR)][::-1],.05,.1),0,0),(tempo(L('magic_teleport_1'),.7),.8,-3)),1.2,.3),ein=.05,aus_=.6)
raus('seele',hall(mix((tempo(L('magic_dispel_1'),.7),0,-2),(aus(ge[int(1.0*SR):int(2.3*SR)],.1,.8),0,-3)),1.4,.35),ein=.02,aus_=.7)
raus('feder_wurf',mix((tempo(L('Micro_Pack_Organic_Wooshes_Classic_Swish_3'),.8),0,0),(L('80_CC0_RPG_SFX_spell_fire_06')[:int(.6*SR)],0,-6)))
# --- E: Schwert ziehen, grosses Schwert, geschwungene Fackel, echte Explosion. Kaum Hall, nichts Kuenstliches
raus('e_laden',mix((S('s_ziehen',3.86,4.62,.02,.2),0,0),(aus(fil(L('x_fackel',9.45,10.25),60,None),.5,.15),.0,-5)),aus_=.15)
raus('e_stoss',hall(mix((S('s_gross',17.76,18.04,.04,.2),0,2),(aus(fil(L('x_fackel',9.75,11.2),60,None),.02,.5),0,0),(aus(fil(L('x_schwer',.09,1.9),35,2500),.001,1.2),.05,-3)),.7,.06),ein=.002,aus_=.5)
raus('e_dreh',hall(mix((S('s_gross',11.90,12.12,.04,.2),0,0),(S('s_gross',5.92,6.18,.04,.2),.17,1),(aus(fil(L('x_fackel',5.86,7.3),60,None),.04,.5),0,0),(S('s_klang',26.94,27.72,.01,.5),.12,-10)),.7,.06),ein=.01,aus_=.5)
raus('e_aufprall',hall(mix((aus(fil(L('x_schwer',.09,4.0),35,None),.001,2.0),0,0),(S('x_stein',6.66,7.42,.01,.4),0,-1),(aus(fil(L('x_donner',1.12,3.9),35,None),.01,1.5),.1,-6)),.8,.06),ein=.001,aus_=1.2)
# --- Q
raus('q_laden',hall(mix((L('risers_and_fallers_riser_1s_strong'),0,0),(L('magic_lightning_1')[:int(1.0*SR)],.15,-3),(L('magic_lightning_2')[:int(.7*SR)],.45,-4),(L('booms_and_bass_bass_rumble_short'),0,-3),(L('hit_sword_draw_1'),0,-6)),1.0,.25),aus_=.6)
gl='75_cc0_breaking_falling_hit_sfx_bfh1_glass_breaking_0'
raus('q_bersten',hall(mix((L('cinematic_hits_cinematic_slam_big'),0,1),(L(gl+'1'),0,-1),(L(gl+'4'),.05,-3),(tempo(L(gl+'2'),.7),.02,-3),(L('explosion_shockwave_2'),0,-2),(L('100_cc0_sfx_2_sfx100v2_thunder_01')[:int(3*SR)],.05,-5),(L('shimmers_shimmer_long_bright'),.1,-8)),2.4,.4),aus_=1.6)
raus('q_schweben',hall(mix((aus(L('booms_and_bass_bass_rumble_long'),.4,.8),0,0),(aus(L('shimmers_shimmer_long_soft'),.3,.8),.1,-4),(aus(L('shimmers_shimmer_long_sparkle'),.3,.8),1.2,-7)),1.6,.4),ein=.4,aus_=1.2)
for i in (1,2,3):
    raus('q_pfeil%d'%i,hall(mix((tempo(L('80_CC0_RPG_SFX_spell_0%d'%(1+i%2)),(.8,.95,1.1)[i-1]),0,-1),(L('Audio_impactPunch_heavy_00%d'%i),0,-2),(tempo(L('75_cc0_breaking_falling_hit_sfx_bfh1_metal_hit_0%d'%i),1.2),0,-8)),.8,.25),aus_=.4)
fa=L('risers_and_fallers_faller_1s_strong'); raus('q_grosser_pfeil',hall(mix((tempo(fa,len(fa)/SR/.72),0,0),(L('reverse_whooshes_reverse_whoosh_short_strong'),.05,-1)),.5,.15),aus_=.1)
raus('q_finale',hall(mix((L('cinematic_hits_cinematic_slam_massive'),0,1),(L('explosion_explosion_big_2'),0,0),(L('cinematic_hits_cinematic_thunder_massive'),.03,-2),(L('booms_and_bass_bass_sub_drop_medium'),0,-1),(L('75_cc0_breaking_falling_hit_sfx_bfh1_rock_breaking_01'),.05,-4)),2.8,.42),aus_=1.8)
raus('q_ruestung',hall(mix((L('risers_and_fallers_riser_1s_soft')[:int(.95*SR)],0,-3),(L('shimmers_shimmer_medium_sparkle'),0,-1),(L('magic_enchant_1'),.2,-3),(L('Audio_impactPlate_heavy_003'),.90,0),(L('hit_sword_draw_1'),.90,-4),(L('shimmers_shimmer_short_bright'),.92,-3)),1.4,.35),aus_=.9)
# --- Zustaende: nur echte Aufnahmen (Gong, Herzschlag, Ruestung faellt), keine Spiel-Melodien
g1=L('g_gong_01'); g2=L('g_gong_02')
raus('q_bereit',hall(mix((S('s_klang',26.94,27.72,.01,.6),0,0),(tempo(g1,.8),0,-9)),1.2,.15),ein=.001,aus_=.7)
# --- Sonstiges
for i in range(5): raus('schritt%d'%(i+1),mix((L('Audio_footstep_concrete_00%d'%i),0,0),(fil(L('Audio_impactMetal_heavy_00%d'%i),2500,None)[:int(.10*SR)],0,-20)))
raus('landung',mix((L('Audio_footstep_concrete_002'),0,0),(fil(L('Audio_impactPunch_heavy_000'),None,900),0,-2),(L('Audio_impactPlate_heavy_004')[:int(.25*SR)],.01,-14)))
hz=fil(tempo(L('h_herz',21.60,22.95),1.15),45,1800); hz=np.tanh(hz/abs(hz).max()*3.5)
raus('herz',mix((aus(hz,.02,.2),0,0),(aus(fil(tempo(g1,.75),None,1500),.05,.9),.02,-13)),aus_=.3)
raus('welle',hall(mix((L('cinematic_hits_cinematic_drum_massive'),0,0),(tempo(L('cinematic_hits_cinematic_drum_big'),1.0),.45,-3)),2.0,.35),aus_=1.2)
raus('geschafft',hall(mix((tempo(g2,.62),0,0),(tempo(g1,.55),0,-4),(L('cinematic_hits_cinematic_drum_big'),0,-5)),2.2,.22,3500),ein=.001,aus_=1.6)
raus('klick',L('click_002')); raus('wahl',L('select_002'))