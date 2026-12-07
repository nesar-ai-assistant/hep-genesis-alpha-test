"""Joint SN+BAO+CMB Fisher for DES-SN5YR baseline vs zmin=0.10.

Computes 5x5 Fisher (Om,h,w0,wa,ombh2) at Om=0.307 h=0.688 w0=-0.827
wa=-0.501 ombh2=0.02237 with steps [0.002,0.002,0.02,0.1,0.00005].

Cosmology: flat w0waCDM c=299792.458 H0=100*h
 E(z)=sqrt(Om*(1+z)^3+(1-Om)*(1+z)^{3(1+w0+wa)}*exp(-3*wa*z/(1+z)))
 DC trapz 3000 0..3 DL=(1+z)DC mu=5log10(DL)+25 DM=DC DH=c/(H0E)
 rd=147.05*(ombh2/0.02236)**-0.13*(Omh2/0.1432)**-0.23
 DV=(DM^2 DH z)^{1/3} rs=144.4*(ombh2/0.02237)**-0.13*(Omh2/0.1432)**-0.23*(1+0.079*log(ombh2/0.02237))
 DM* to z*=1090 trapz 5000 0..1100 theta*=rs/DM* theory=[100theta*,ombh2,Omh2]
 SN offset-marg: r=mu_obs-mu_th chi2=rTCinv r-(uTCinv r)^2/(uTCinv u)
 BAO resTCinv res CMB Gaussian mean [1.041099,0.022373,0.142367] cov as given.
 F_ij=0.5*d2chi2/dpidpj invert Cov extract sigma_w0 sigma_wa rho FoM area68.

Inputs: des5yr_hd.csv des5yr_cov.npy bao_desi_dr2.csv/cov.csv in out/
Outputs: joint_fisher_*.json/.csv/.npz fisher_validation.txt joint_fisher_ellipses.png
No hep_tools calls; pure numpy/pandas/scipy/matplotlib.
"""
import argparse,json,pathlib,os,csv,subprocess
import numpy as np,pandas as pd
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
c=299792.458;zstar=1090.;PN=["Om","h","w0","wa","ombh2"];ST=np.array([0.002,0.002,0.02,0.1,0.00005]);FID=np.array([0.307,0.688,-0.827,-0.501,0.02237])
CMBM=np.array([1.041099,0.022373,0.142367]);CMBC=np.array([[9.41e-08,1.56e-08,-1.03e-07],[1.56e-08,2.12e-08,-6.91e-08],[-1.03e-07,-6.91e-08,1.23e-06]]);CMBI=np.linalg.inv(CMBC)
def Ez(z,Om,w0,wa):return np.sqrt(Om*(1+z)**3+(1-Om)*(1+z)**(3*(1+w0+wa))*np.exp(-3*wa*z/(1+z)))
def DCa(zarr,Om,h,w0,wa):
 zg=np.linspace(0,3,3000);Eg=Ez(zg,Om,w0,wa);fg=c/(100*h*Eg);dz=zg[1]-zg[0];I=np.zeros_like(zg);I[1:]=np.cumsum(0.5*(fg[1:]+fg[:-1])*dz);return np.interp(np.asarray(zarr,float),zg,I)
def DMstar(Om,h,w0,wa):
 zg=np.linspace(0,1100,5000);Eg=Ez(zg,Om,w0,wa);fg=c/(100*h*Eg);dz=zg[1]-zg[0];I=np.zeros_like(zg);I[1:]=np.cumsum(0.5*(fg[1:]+fg[:-1])*dz);return float(np.interp(zstar,zg,I))
def rd(Om,h,ombh2):return 147.05*(ombh2/0.02236)**-0.13*(Om*h**2/0.1432)**-0.23
def rs(Om,h,ombh2):return 144.4*(ombh2/0.02237)**-0.13*(Om*h**2/0.1432)**-0.23*(1+0.079*np.log(ombh2/0.02237))
def thstar(Om,h,w0,wa,ombh2):return 100*rs(Om,h,ombh2)/DMstar(Om,h,w0,wa)
def main(out="outputs",**kw):
 out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
 print("=== Step1: List files ===");files=sorted(os.listdir(out));print(files[:60])
 for req in ["des5yr_hd.csv","des5yr_cov.npy","bao_desi_dr2.csv"]:
  p=out/req;print(("Found " if p.exists() else "ERROR missing ")+req+f" {p.stat().st_size if p.exists() else 0}B")
 print("\n=== Step2: Load SN ===");df=pd.read_csv(out/"des5yr_hd.csv");print(f"Columns: {list(df.columns)}");print(df.head(3).to_string());print(f"Shape: {df.shape}")
 cov=np.load(out/"des5yr_cov.npy");print(f"cov shape {cov.shape}")
 zcol=next((cc for cc in ["z","zHD","zcmb"] if cc in df.columns),df.columns[2]);print(f"zcol {zcol}")
 zarr=df[zcol].values.astype(float);mu_obs=df["mu"].values.astype(float) if "mu" in df.columns else df.iloc[:,4].values.astype(float)
 print("\n=== Step3: zmin0.10 ===");mask=df[zcol].values>0.10;n_base=len(df);n_zmin=int(mask.sum());print(f"Baseline {n_base} expect 1829");print(f"zmin {n_zmin} expect 1632");cov_zmin=cov[np.ix_(np.where(mask)[0],np.where(mask)[0])];print(f"cov_zmin {cov_zmin.shape}")
 print("\n=== Step4: BAO ===");bao=pd.read_csv(out/"bao_desi_dr2.csv");print(f"Header {list(bao.columns)}");print(bao.head(5).to_string());print(f"shape {bao.shape}")
 bao_cov=None
 for cand in ["bao_desi_dr2_cov.csv","bao_desi_dr2_cov.npy"]:
  pp=out/cand
  if pp.exists():
   bao_cov=pd.read_csv(pp,header=None).values.astype(float) if pp.suffix==".csv" else np.load(pp);print(f"BAO cov {cand} {bao_cov.shape}");break
 if bao_cov is not None:bao_cinv=np.linalg.inv(bao_cov)
 else:
  print("No BAO cov, using diag");errs=bao["error"].values**2 if "error" in bao.columns else np.ones(len(bao));bao_cov=np.diag(errs);bao_cinv=np.diag(1/errs)
 bao_z=bao["z"].values.astype(float) if "z" in bao.columns else bao.iloc[:,0].values.astype(float);bao_val=bao["value"].values.astype(float) if "value" in bao.columns else bao.iloc[:,1].values.astype(float);bao_obs=bao["observable"].values if "observable" in bao.columns else bao.iloc[:,3].values if bao.shape[1]>3 else np.array(["DM_over_rs"]*len(bao))
 print("\n=== Step5-6: cosmology & chi2 defined (see docstring) ===")
 L_base=np.linalg.cholesky(cov);L_zmin=np.linalg.cholesky(cov_zmin)
 def solve(L,b):y=np.linalg.solve(L,b);return np.linalg.solve(L.T,y)
 u_base=np.ones(n_base);u_zmin=np.ones(n_zmin);CiU_b=solve(L_base,u_base);den_b=float(u_base@CiU_b);CiU_z=solve(L_zmin,u_zmin);den_z=float(u_zmin@CiU_z);print(f"den base {den_b:.2f} zmin {den_z:.2f}")
 def sn_chi2(par,var="baseline"):
  Om,h,w0,wa,ombh2=par
  if var=="baseline":zv=zarr;muv=mu_obs;L=L_base;den=den_b;u=u_base
  else:zv=zarr[mask];muv=mu_obs[mask];L=L_zmin;den=den_z;u=u_zmin
  DC=DCa(zv,Om,h,w0,wa);DL=np.maximum((1+zv)*DC,1e-6);mu_th=5*np.log10(DL)+25;r=muv-mu_th;CiR=solve(L,r);return float(r@CiR-(u@CiR)**2/den)
 def bao_chi2(par):
  Om,h,w0,wa,ombh2=par;R=rd(Om,h,ombh2);uniq=np.unique(bao_z);DMc={};DHc={}
  for z in uniq:DMc[z]=DCa(np.array([z]),Om,h,w0,wa)[0];DHc[z]=c/(100*h*Ez(z,Om,w0,wa))
  th=np.zeros(len(bao_z))
  for i,(z,ob) in enumerate(zip(bao_z,bao_obs)):
   DM=DMc[z];DH=DHc[z];DV=(DM**2*DH*z)**(1/3) if z>0 else 0;o=str(ob).lower()
   th[i]=DV/R if "dv" in o else DM/R if "dm" in o else DH/R if "dh" in o else DM/R
  res=bao_val-th;return float(res@(bao_cinv@res))
 def cmb_chi2(par):
  Om,h,w0,wa,ombh2=par;th=thstar(Om,h,w0,wa,ombh2);d=np.array([th,ombh2,Om*h**2])-CMBM;return float(d@(CMBI@d))
 def joint(par,var="baseline"):return sn_chi2(par,var)+bao_chi2(par)+cmb_chi2(par)
 print("\n=== Step7: Evaluate ===");fid=np.array([0.307,0.688,-0.827,-0.501,0.02237]);lcdm=np.array([0.307,0.688,-1,0,0.02237])
 for label,par in [("w0wa fiducial",fid),("LCDM",lcdm)]:
  for var in ["baseline","zmin"]:
   s=sn_chi2(par,var);b=bao_chi2(par);cc=cmb_chi2(par);print(f"{label} {var}: SN={s:.2f} BAO={b:.2f} CMB={cc:.2f} TOT={s+b+cc:.2f}")
 print("\n=== Step8: Fisher ===")
 def fisher(var):
  p0=fid.copy();c0=joint(p0,var);F=np.zeros((5,5))
  for i in range(5):
   dp=ST[i];p1=p0.copy();p1[i]+=dp;p2=p0.copy();p2[i]-=dp;F[i,i]=0.5*(joint(p1,var)-2*c0+joint(p2,var))/dp**2
  for i in range(5):
   for j in range(i+1,5):
    dpi=ST[i];dpj=ST[j];pp=p0.copy();pp[i]+=dpi;pp[j]+=dpj;pm=p0.copy();pm[i]+=dpi;pm[j]-=dpj;mp=p0.copy();mp[i]-=dpi;mp[j]+=dpj;mm=p0.copy();mm[i]-=dpi;mm[j]-=dpj;F[i,j]=F[j,i]=0.5*(joint(pp,var)-joint(pm,var)-joint(mp,var)+joint(mm,var))/(4*dpi*dpj)
  return F
 Fb=fisher("baseline");Fz=fisher("zmin");print("Fisher base\n",np.round(Fb,2));print("Fisher zmin\n",np.round(Fz,2))
 Cb=np.linalg.inv(Fb);Cz=np.linalg.inv(Fz)
 def met(C):sw=np.sqrt(C[2,2]);sa=np.sqrt(C[3,3]);rho=C[2,3]/sw/sa;det=C[2,2]*C[3,3]-C[2,3]**2;FoM=1/np.sqrt(det);area=np.pi*np.sqrt(det)*2.30;return sw,sa,rho,FoM,area,det
 swb,sab,rhb,Fob,arb,detb=met(Cb);swz,saz,rhz,Foz,arz,detz=met(Cz)
 print(f"Base sigma_w0={swb:.4f} sigma_wa={sab:.4f} rho={rhb:.3f} FoM={Fob:.2f} area={arb:.4f}")
 print(f"zmin sigma_w0={swz:.4f} sigma_wa={saz:.4f} rho={rhz:.3f} FoM={Foz:.2f} area={arz:.4f}")
 print(f"FoM ratio base/zmin {Fob/Foz:.3f}")
 print("\n=== Step9: Save ===")
 def save(F,C,sw,sa,rho,FoM,area,det,path,var):
  d={"variant":var,"fiducial":dict(zip(PN,FID.tolist())),"steps":dict(zip(PN,ST.tolist())),"param_names":PN,"Fisher":F.tolist(),"Covariance":C.tolist(),"sigma_w0":float(sw),"sigma_wa":float(sa),"rho_w0wa":float(rho),"FoM":float(FoM),"area68":float(area),"det_w0wa":float(det),"CMB_mean":CMBM.tolist(),"CMB_cov":CMBC.tolist(),"rs_formula":"144.4*(ombh2/0.02237)**-0.13*(Om*h**2/0.1432)**-0.23*(1+0.079*log(ombh2/0.02237))","rd_formula":"147.05*(ombh2/0.02236)**-0.13*(Om*h**2/0.1432)**-0.23","zstar":zstar,"cosmology":"flat w0waCDM E(z)=sqrt(Om*(1+z)^3+(1-Om)*(1+z)^{3*(1+w0+wa)}*exp(-3*wa*z/(1+z))) DC trapz 3000 0..3 DL=(1+z)DC mu=5log10(DL)+25 DM=DC DH=c/(H0E) DV=(DM^2 DH z)^{1/3}"}
  open(path,"w").write(json.dumps(d,indent=2));print(f"Wrote {path}")
 save(Fb,Cb,swb,sab,rhb,Fob,arb,detb,out/"joint_fisher_baseline.json","baseline");save(Fz,Cz,swz,saz,rhz,Foz,arz,detz,out/"joint_fisher_zmin010.json","zmin010")
 with open(out/"joint_fisher_comparison.csv","w",newline="") as f:
  w=csv.writer(f);w.writerow(["metric","baseline","zmin010","ratio"]);w.writerow(["sigma_w0",f"{swb:.5f}",f"{swz:.5f}",f"{swz/swb:.4f}"]);w.writerow(["sigma_wa",f"{sab:.5f}",f"{saz:.5f}",f"{saz/sab:.4f}"]);w.writerow(["rho",f"{rhb:.5f}",f"{rhz:.5f}",f"{rhz/rhb:.4f}" if rhb else ""]);w.writerow(["FoM",f"{Fob:.4f}",f"{Foz:.4f}",f"{Foz/Fob:.4f}"]);w.writerow(["area68",f"{arb:.5f}",f"{arz:.5f}",f"{arz/arb:.4f}"]);w.writerow(["det",f"{detb:.6f}",f"{detz:.6f}",f"{detz/detb:.4f}"]);w.writerow(["N_SN",n_base,n_zmin,f"{n_zmin/n_base:.4f}"])
 print(f"Wrote {out/'joint_fisher_comparison.csv'}");np.savez(out/"joint_fisher_matrices.npz",Fisher_baseline=Fb,Fisher_zmin=Fz,Cov_baseline=Cb,Cov_zmin=Cz,param_names=np.array(PN),steps=ST,fiducial=FID);print(f"Wrote npz")
 with open(out/"fisher_validation.txt","w") as f:
  f.write(f"Validation Nbase {n_base} Nzmin {n_zmin}\nSteps {dict(zip(PN,ST))}\nFid {dict(zip(PN,FID))}\nFb diag {np.diag(Fb)}\nFz diag {np.diag(Fz)}\nCb diag {np.diag(Cb)}\nCz diag {np.diag(Cz)}\nBase sigw0 {swb:.5f} sigwa {sab:.5f} rho {rhb:.4f} FoM {Fob:.3f} area {arb:.4f}\nZmin sigw0 {swz:.5f} sigwa {saz:.5f} rho {rhz:.4f} FoM {Foz:.3f} area {arz:.4f}\n")
  for lab,par in [("w0wa",fid),("LCDM",lcdm)]:
   for var in ["baseline","zmin"]:f.write(f"{lab} {var} SN {sn_chi2(par,var):.2f} BAO {bao_chi2(par):.2f} CMB {cmb_chi2(par):.2f} TOT {joint(par,var):.2f}\n")
  f.write("rs 144.4*(ombh2/0.02237)**-0.13*(Omh2/0.1432)**-0.23*(1+0.079*log) rd 147.05*... zstar 1090\n")
 print(f"Wrote validation")
 fig,ax=plt.subplots(figsize=(6,6))
 def ell(C,ctr,col,ls="-"):
  v,w=np.linalg.eigh(C);o=v.argsort()[::-1];v=v[o];w=w[:,o];th=np.linspace(0,2*np.pi,400)
  for dl,al,lw in [(2.30,0.25,1.5),(6.17,0.12,1.2)]:
   a=np.sqrt(v[0]*dl);b=np.sqrt(v[1]*dl);e=np.array([a*np.cos(th),b*np.sin(th)]);r=w@e;ax.plot(r[0]+ctr[0],r[1]+ctr[1],color=col,ls=ls,lw=lw);ax.fill(r[0]+ctr[0],r[1]+ctr[1],color=col,alpha=al)
  ax.plot(ctr[0],ctr[1],marker="o",color=col,ms=5)
 Cb2=Cb[np.ix_([2,3],[2,3])];Cz2=Cz[np.ix_([2,3],[2,3])];ctr=np.array([FID[2],FID[3]]);ell(Cb2,ctr,"#0173B2","-");ell(Cz2,ctr,"#DE8F05","--")
 ax.axhline(0,color="k",lw=0.6,alpha=0.5);ax.axvline(-1,color="k",lw=0.6,alpha=0.5);ax.set_xlabel("w0");ax.set_ylabel("wa");ax.set_title("Joint Fisher w0-wa 68/95%")
 from matplotlib.lines import Line2D;ax.legend(handles=[Line2D([0],[0],color="#0173B2",lw=1.5,label=f"base N={n_base} FoM={Fob:.1f}"),Line2D([0],[0],color="#DE8F05",lw=1.5,ls="--",label=f"zmin N={n_zmin} FoM={Foz:.1f}")],fontsize=8)
 ax.grid(alpha=0.25);fig.tight_layout();fig.savefig(out/"joint_fisher_ellipses.png",dpi=150);plt.close(fig);print(f"Wrote png")
 print(subprocess.check_output(f"ls -lh {out} | cat",shell=True,text=True))
 return {"out":str(out.resolve()),"baseline":{"sigma_w0":float(swb),"sigma_wa":float(sab),"FoM":float(Fob)},"zmin":{"sigma_w0":float(swz),"sigma_wa":float(saz),"FoM":float(Foz)}}
def _p():
 p=argparse.ArgumentParser();p.add_argument("--out",default="outputs");return p
if __name__=="__main__":main(**vars(_p().parse_args()))
