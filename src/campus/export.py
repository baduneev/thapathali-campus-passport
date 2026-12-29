"""Write the model as a portable glTF file, build/model/campus.glb, for Blender and other 3D programs."""
import json, struct
import numpy as np
from campus.paths import MODEL

def export():
    d=np.load(MODEL/'display.npz')
    groups=json.loads((MODEL/'groups.json').read_text())
    blob=bytearray();parts=[];acc=[];nodes=[];meshes=[]
    def put(a,element,component,kind):
        start=len(blob)
        blob.extend(a.tobytes());length=len(blob)-start
        blob.extend(bytes(-len(blob)%4))
        parts.append(dict(buffer=0,byteOffset=start,byteLength=length,target=element))
        attr=dict(bufferView=len(parts)-1,componentType=component,count=len(a),type=kind)
        if kind=='VEC3':
            attr.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if component==5121:attr['normalized']=True
        acc.append(attr)
        return len(acc)-1
    cursor=0
    V,C,F=d['vertices'],d['colors'],d['faces']
    for name,start,n,nt in groups:
        idx=F[cursor:cursor+nt]-start;cursor+=nt
        assert idx.min()>=0 and idx.max()<n
        verts=V[start:start+n]
        rgb=C[start:start+n].astype('f')/255.
        rgb=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        rgba=np.column_stack([np.rint(255*rgb),np.full(n,255)]).astype('uint8')
        vi=put(verts.astype('<f4'),34962,5126,'VEC3')
        ci=put(rgba,34962,5121,'VEC4')
        ii=put(idx.astype('<u4' if n>65535 else '<u2').ravel(),34963,5125 if n>65535 else 5123,'SCALAR')
        nodes.append(dict(name=name,mesh=len(meshes)))
        meshes.append(dict(name=name,primitives=[dict(attributes={'POSITION':vi,'COLOR_0':ci},material=0,indices=ii)]))
    assert cursor==len(F)
    doc=dict(asset=dict(version='2.0',generator='Thapathali Campus Passport'),scene=0,
             scenes=[dict(name='Estimated campus layout',nodes=list(range(len(nodes))))],
             nodes=nodes,meshes=meshes,materials=[dict(doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.91))],
             buffers=[dict(byteLength=len(blob))],bufferViews=parts,accessors=acc)
    meta=json.dumps(doc,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    path=MODEL/'campus.glb'
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(blob),len(meta),b'JSON')+
                     meta+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
    print(path.name,len(nodes),path.stat().st_size)
if __name__=='__main__':
    export()
