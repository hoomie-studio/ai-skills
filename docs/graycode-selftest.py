#!/usr/bin/env python3
"""Self-contained idealized structured-light test. Requires numpy.
Renders simulated sphere shots at camera pixels, encodes and decodes projected
Gray codes, triangulates from known calibrated parallel-camera geometry,
writes PLY for Blender. No actual camera/projector is being tested.
"""
import argparse
from pathlib import Path
import numpy as np

def decode_gray(g):
    b = g.copy()
    for shift in (1, 2, 4, 8, 16):
        b ^= b >> shift
    return b

def test(out):
    pw, ph = 1280, 720
    cw, ch = 1920, 1080
    f_p = .9 * pw
    f_c = cw / (2*np.tan(np.deg2rad(67)/2))
    b = .20  # m
    # Camera at origin; projector shifted right 20 cm, both look parallel.
    # Model: sphere 150 mm diameter centered at x=0.05m, z=0.7m.
    r, center = .075, np.array([.05,0,.70])
    u,v=np.meshgrid(np.arange(0,cw,3), np.arange(0,ch,3))
    ray=np.stack([(u-(cw-1)/2)/f_c,(v-(ch-1)/2)/f_c,np.ones_like(u)],axis=-1)
    a=np.sum(ray*ray,axis=-1); dot=ray@center
    d=dot**2-a*(center@center-r**2)
    ok=d>0
    ray=ray[ok]; u=u[ok]; v=v[ok]
    z=(dot[ok]-np.sqrt(d[ok]))/a[ok]
    xyz=ray*z[:,None]
    # Project true points into discrete projector coordinates.
    pu=np.rint(f_p*(xyz[:,0]-b)/z+(pw-1)/2).astype(np.int32)
    pv=np.rint(f_p*xyz[:,1]/z+(ph-1)/2).astype(np.int32)
    in_frame=(pu>=0)&(pu<pw)&(pv>=0)&(pv<ph)
    xyz,ray,pu,pv=xyz[in_frame],ray[in_frame],pu[in_frame],pv[in_frame]
    rng=np.random.default_rng(52)
    mask=np.ones(len(xyz),dtype=bool)
    # 2 black/white reference frames + 2 x (11+10) pattern frames.
    codes=[]
    for pix,levels in [(pu,11),(pv,10)]:
        gray=pix^(pix>>1); accum=np.zeros_like(pix)
        for bit in reversed(range(levels)):
            bright=(gray>>bit)&1
            pos=30+170*bright+rng.normal(0,2,len(pix))
            neg=30+170*(1-bright)+rng.normal(0,2,len(pix))
            mask &= np.abs(pos-neg)>12
            accum=(accum<<1)|(pos>neg)
        codes.append(decode_gray(accum))
    du,dv=codes
    code_correct=np.mean((du==pu)&(dv==pv))
    assert code_correct==1
    xn=(du-(pw-1)/2)/f_p
    yn=(dv-(ph-1)/2)/f_p
    denominator=ray[:,0]-xn
    valid=mask & (denominator>0) & (np.abs(ray[:,1]-yn)<1/f_p)
    zhat=b/denominator[valid]
    recovered=ray[valid]*zhat[:,None]
    truth=xyz[valid]
    err=np.linalg.norm(recovered-truth,axis=1)*1000
    radius_error=np.abs(np.linalg.norm(recovered-center,axis=1)-r)*1000
    print("Simulated frames: 44; code accuracy:",code_correct)
    print("Points:",len(recovered),"mean 3D error mm:",round(err.mean(),4),"p95:",round(np.percentile(err,95),4),"max:",round(err.max(),4))
    print("Radius residual mean mm:",round(radius_error.mean(),4))
    assert len(recovered)>1000 and np.percentile(err,95)<2
    out.mkdir(parents=True,exist_ok=True)
    with open(out/'simulated-sphere.ply','w') as f:
        f.write(f"ply\nformat ascii 1.0\nelement vertex {len(recovered)}\nproperty float x\nproperty float y\nproperty float z\nend_header\n")
        np.savetxt(f,recovered,fmt='%.7f')
    np.savez(out/'sphere-result.npz',reconstructed=recovered,truth=truth,error_mm=err)
    return recovered, truth, err
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',default='scan-test-output',type=Path)
    test(p.parse_args().out)
