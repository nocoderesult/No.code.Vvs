"""par_fin.py SCENA OUT MOSTRE [MĂRIME]: încă o trecere, doar peste păr, cu multe mostre și fără netezire, ca firele să rămână fire. Cadrele cerute vin prin LISTA.
Fiecare fișier: imaginea curată, imaginea brută și harta părului (cât din pixel e fir), decupate la zona părului."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
def principal(ce,out,sp,q=1.):
    import bpy
    if ce in("br","fr","st","dr"): import film as _; import atelier as M; fa=lambda: M.cadre_atelier(ce,0,999,1,0,1,q,sp,out)
    elif ce in("og","dp"): import final3d as M; fa=lambda: M.cadre(ce,0,999,1,0,1,q,sp,out)
    elif ce=="s1": import film as M; fa=lambda: M.cadre_s1(0,999,1,0,1,q,sp,out)
    elif ce=="tu": import tunde as M; fa=lambda: M.cadre(0,999,1,0,1,q,sp,out)
    else: import net as M; fa=lambda: M.cadre(ce,0,999,1,0,1,q,sp,out)
    v_c,v_m,v_s,v_r=M.cicluri,M.mat_par,M.straturi,M.randeaza
    def cicluri(rx,ry,sp_=32,film=True):
        v_c(rx,ry,sp,film); c=bpy.context.scene.cycles; c.adaptive_threshold=.012; c.adaptive_min_samples=24; c.denoising_prefilter="ACCURATE"; c.pixel_filter_type="BLACKMAN_HARRIS"; c.filter_width=1.25
    def mat_par(**k):
        m=v_m(**k); N=m.node_tree.nodes; a=N.new("ShaderNodeOutputAOV"); a.aov_name="fir"; a.inputs["Value"].default_value=1.; return m
    def straturi(s,ecran=True):
        v_s(s,ecran); v=s.view_layers[0]; a=v.aovs.add(); a.name="fir"; a.type="VALUE"; v.cycles.denoising_store_passes=True
    def zona(s):
        """unde e părul în cadru, după punctele lui"""
        o=s.camera; I=np.array(o.matrix_world.inverted()); fr=np.array([list(p) for p in o.data.view_frame(scene=s)]); z0=-fr[0,2]; a,b=fr.min(0),fr.max(0); X=[]
        for ob in bpy.data.objects:
            if ob.type!="CURVES" or ob.hide_render: continue
            n=len(ob.data.points); p=np.empty(n*3,np.float32); ob.data.attributes["position"].data.foreach_get("vector",p); p=p.reshape(-1,3); r=np.empty(n,np.float32); ob.data.attributes["radius"].data.foreach_get("value",r); p=p[r>0]; M_=I@np.array(ob.matrix_world); c=p@M_[:3,:3].T+M_[:3,3]; c=c[c[:,2]<-.05]; e=1. if o.data.type=="ORTHO" else z0/-c[:,2]; X.append(np.stack([(c[:,0]*e-a[0])/(b[0]-a[0]),(c[:,1]*e-a[1])/(b[1]-a[1])],1))
        X=np.concatenate(X); X=X[(X>-.02).all(1)&(X<1.02).all(1)]
        if len(X)<50: return np.zeros(2),np.ones(2)
        lo,hi=X.min(0),X.max(0); m=np.array([.022,.012]); return np.clip(lo-m,0,1),np.clip(hi+m,0,1)
    def randeaza(s,f):
        lo,hi=zona(s); r=s.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_min_y,r.border_max_x,r.border_max_y=[float(v) for v in (*lo,*hi)]; return v_r(s,f)
    M.cicluri,M.mat_par,M.straturi,M.randeaza=cicluri,mat_par,straturi,randeaza; fa()
if __name__=="__main__": principal(sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]) if len(sys.argv)>4 else 1.)
