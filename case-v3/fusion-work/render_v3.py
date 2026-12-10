"""Orthographic illustrations of the actual V3 CAD meshes, with per-pixel depth."""
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
OUT=Path(__file__).resolve().parents[1]/'output'
VIS=OUT/'visual'
FONT=Path('C:/Windows/Fonts')

def font(size,bold=False):
    return ImageFont.truetype(str(FONT/('arialbd.ttf' if bold else 'arial.ttf')),size)


def draw_view(items, eye, size=(1080,690)):
    mesh_items=[]
    for name,color,translation in items:
        mesh=trimesh.load_mesh(VIS/(name+'.stl'))
        if not len(mesh.faces):
            continue
        vertices=mesh.vertices+np.asarray(translation)
        mesh_items.append((vertices,mesh.faces,color))
    eye=np.asarray(eye,dtype=float);eye/=np.linalg.norm(eye)
    right=np.cross([0,1,0],eye);right/=np.linalg.norm(right)
    up=np.cross(eye,right)
    matrix=np.column_stack((right,up,eye))
    projected=[(v@matrix,f,c) for v,f,c in mesh_items]
    bounds=np.vstack([v[:,:2] for v,f,c in projected])
    lo,hi=bounds.min(axis=0),bounds.max(axis=0)
    scale=min((size[0]-100)/(hi[0]-lo[0]),(size[1]-65)/(hi[1]-lo[1]))
    middle=(lo+hi)/2
    light=eye*.75+np.array([-.15,.65,.1]);light/=np.linalg.norm(light)
    faces=[]
    for (vertices,indices,color),(proj,_,_) in zip(mesh_items,projected):
        triangles=vertices[indices]
        normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        lengths=np.linalg.norm(normals,axis=1)
        normals/=np.maximum(lengths[:,None],1e-12)
        visible=(normals@eye)>-1e-5
        lighting=.62+.38*np.maximum(normals@light,0)
        screen=proj[:,:2]-middle
        screen[:,0]=screen[:,0]*scale+size[0]/2
        screen[:,1]=-screen[:,1]*scale+size[1]/2
        for i in np.flatnonzero(visible):
            points=screen[indices[i]]
            shade=tuple(np.clip(np.array(color)*lighting[i],0,255).astype(int))
            faces.append((proj[indices[i],2],points,shade))
    pixels=np.full((size[1],size[0],3),(248,248,244),dtype=np.uint8)
    depth=np.full((size[1],size[0]),-np.inf)
    # Per-pixel depth is required: the large planar interior triangles must
    # not paint over curved exterior faces based only on centroid ordering.
    for depths,points,color in faces:
        x0=max(0,int(np.floor(points[:,0].min())));x1=min(size[0]-1,int(np.ceil(points[:,0].max())))
        y0=max(0,int(np.floor(points[:,1].min())));y1=min(size[1]-1,int(np.ceil(points[:,1].max())))
        if x1<x0 or y1<y0:
            continue
        a,b,c=points
        den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-9:
            continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
        wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
        wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den
        wc=1-wa-wb
        z=wa*depths[0]+wb*depths[1]+wc*depths[2]
        local=depth[y0:y1+1,x0:x1+1]
        mask=(wa>=-1e-8)&(wb>=-1e-8)&(wc>=-1e-8)&(z>local)
        local[mask]=z[mask]
        pixels[y0:y1+1,x0:x1+1][mask]=color
    return Image.fromarray(pixels)


def main():
    colors = {'shell': (150,174,172), 'lid': (225,223,213), 'switch': (65,130,119),
              'key': (83,94,98), 'closure': (155,131,98), 'keeper': (73,145,135),
              'WeAct': (209,206,190)}
    parts = [(p.stem,colors[p.stem.split('-')[0]],(0,0,0)) for p in VIS.glob('*.stl')]
    renders = OUT.parent / 'renders'
    renders.mkdir(exist_ok=True)
    for name,eye in [('front-left',(-.9,.55,1.4)),('front-right',(.9,.55,1.4)),
                     ('rear',(.4,.5,-1.6)),('top',(0,2,.01)),('side',(1.7,.25,.25))]:
        draw_view(parts,eye).save(renders/(name+'.png'))
    lower = [part for part in parts if part[0]=='shell']
    draw_view(lower,(-.35,1.8,-.7)).save(renders/'switch-plate-supports.png')


if __name__=='__main__':
    main()
