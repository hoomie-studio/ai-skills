"""Synthetic, calibrated four-light Lambertian normal-estimation test.
Not a real hardware result. Run with NumPy; no images/assets needed.
"""
import numpy as np
theta=np.pi/4
L=np.array([[np.sin(theta),0,np.cos(theta)],[-np.sin(theta),0,np.cos(theta)],[0,np.sin(theta),np.cos(theta)],[0,-np.sin(theta),np.cos(theta)]])
normal=np.array([.2,-.3,1.]); normal/=np.linalg.norm(normal)
albedo=.65
I=L@(normal*albedo) # linear intensity, no shadows/clipping
g=np.linalg.lstsq(L,I,rcond=None)[0]
recovered=g/np.linalg.norm(g)
deg=np.degrees(np.arccos(np.clip(normal@recovered,-1,1)))
print("rank:", np.linalg.matrix_rank(L), "normal:", np.round(recovered,6),"albedo:",round(np.linalg.norm(g),6),"error_deg:",deg)
assert np.linalg.matrix_rank(L)==3 and deg<1e-5 and abs(np.linalg.norm(g)-albedo)<1e-9
