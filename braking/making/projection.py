"""Small scan converter for the bench film. All geometry stays in three dimensions.

Orthographic depth maps for the studio lights share the exact moving cut plane
with the perspective lens. Normals, depth and visibility are perspective correct.
"""
import math
import numpy as np
from numba import njit, prange

@njit(cache=True,nogil=True,fastmath=True)
def families(joint,tri,by_face,count):
    p=np.zeros(count,dtype=np.int8)
    for i in range(len(tri)):
        p[joint[tri[i,0]]]=by_face[i]
    return p

@njit(cache=True,nogil=True,fastmath=True,parallel=True)
def pose(pos,normal,joint,T,groups,ribs,rails,sheet):
    n=len(pos)
    world=np.empty((n,7),np.float32)
    for i in prange(n):
        k=joint[i]
        for j in range(3):
            world[i,j]=(T[k,j,0]*pos[i,0]+T[k,j,1]*pos[i,1]+T[k,j,2]*pos[i,2]+T[k,j,3])
            world[i,j+3]=(T[k,j,0]*normal[i,0]+T[k,j,1]*normal[i,1]+T[k,j,2]*normal[i,2])
        # Two distinct slopes. The ribs are struck from below, the panel is
        # dressed over the crown first and rolled down towards the sills.
        x,y,z=world[i,0],world[i,1],world[i,2]
        sheet_cut=x+.32*(z-.45)-.11*y-sheet
        form_cut=x-.70*(z-.48)+.18*y
        family=groups[k]
        if family==0:gap=10.
        elif family==1:gap=sheet_cut
        elif family==2:gap=sheet_cut+.26
        elif family==3:gap=min(form_cut-ribs,-sheet_cut+.003)
        else:gap=min(form_cut-rails,-sheet_cut+.003)
        world[i,6]=gap
    return world

@njit(cache=True,nogil=True,fastmath=True,parallel=True)
def place(world,eye,view,focal,w,h,perspective):
    pp=np.empty((len(world),4),np.float32)
    for i in prange(len(world)):
        x,y,z=world[i,0]-eye[0],world[i,1]-eye[1],world[i,2]-eye[2]
        d=x*view[2,0]+y*view[2,1]+z*view[2,2]
        if perspective:
            dep=1./max(d,.001)
            factor=dep*focal
            pp[i,3]=world[i,6]*dep
        else:
            dep=d+3.
            factor=focal
            pp[i,3]=world[i,6]
        pp[i,0]=.5*(w-1.)+factor*(x*view[0,0]+y*view[0,1]+z*view[0,2])
        pp[i,1]=.5*(h-1.)+factor*(x*view[1,0]+y*view[1,1]+z*view[1,2])
        pp[i,2]=dep
    return pp

@njit(cache=True,nogil=True,fastmath=True)
def raster(p,tri,family,w,h,depth_only):
    dep=np.zeros((h,w),np.float32)
    if depth_only:
        face=np.empty((1,1),np.int32)
        uv=np.empty((1,1,2),np.float32)
    else:
        face=np.empty((h,w),np.int32)
        uv=np.empty((h,w,2),np.float32)
    for t in range(len(tri)):
        if depth_only and family[t]>=3:continue
        a,b,c=tri[t,0],tri[t,1],tri[t,2]
        va,vb,vc=p[a,3],p[b,3],p[c,3]
        if max(va,vb,vc)<0.:continue
        x0,x1,x2=p[a,0],p[b,0],p[c,0]
        l=max(0,math.ceil(min(x0,x1,x2)))
        r=min(w-1,math.floor(max(x0,x1,x2)))
        if r<l:continue
        y0,y1,y2=p[a,1],p[b,1],p[c,1]
        u=max(0,math.ceil(min(y0,y1,y2)))
        d=min(h-1,math.floor(max(y0,y1,y2)))
        if d<u:continue
        det=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(det)<1e-8:continue
        inv=1./det
        dbx=(y2-y0)*inv
        dby=(x0-x2)*inv
        dcx=(y0-y1)*inv
        dcy=(x1-x0)*inv
        za,zb,zc=p[a,2],p[b,2],p[c,2]
        zhi=max(za,zb,zc)
        for j in range(u,d+1):
            B=(j-y0)*dby-x0*dbx
            C=(j-y0)*dcy-x0*dcx
            for i in range(l,r+1):
                if dep[j,i]>=zhi:continue
                wb=B+i*dbx
                wc=C+i*dcx
                wa=1.-wb-wc
                if min(wa,wb,wc)<-0.000001:continue
                if wa*va+wb*vb+wc*vc<0.:continue
                z=wa*za+wb*zb+wc*zc
                if z<=dep[j,i]:continue
                dep[j,i]=z
                if not depth_only:
                    face[j,i]=t
                    uv[j,i,0]=wb*zb/z
                    uv[j,i,1]=wc*zc/z
    return dep,face,uv

def light(direction):
    z=np.array(direction,np.float64)
    z/=np.linalg.norm(z)
    x=np.cross([0,1,0],z)
    x/=np.linalg.norm(x)
    y=np.cross(z,x)
    return np.stack((x,y,z))

CENTRE=np.array([-.19,.0,.47])
KEY=light((.291,-.512,.809))
EDGE=light((-.562,.692,.578))

def shadow(world,tri,family,matrix,width):
    h=round(width*.5625)
    p=place(world,CENTRE,matrix,width/5.16,width,h,False)
    return raster(p,tri,family,width,h,True)[0]
