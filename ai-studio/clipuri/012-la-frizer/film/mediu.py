"""mediu.py: harta de lumină a frizeriei (ce se vede în metal, piele și geam): geamuri moi în față, becuri calde în spate"""
import numpy as np,OpenEXR,sys
def harta(w=1024,h=512):
    u=(np.arange(w)+.5)/w; v=1-(np.arange(h)+.5)/h; a=-(u-.5)*2*np.pi; e=(v-.5)*np.pi; X=np.cos(e)[:,None]*np.cos(a)[None]; Y=np.cos(e)[:,None]*np.sin(a)[None]; Z=np.repeat(np.sin(e)[:,None],w,1); D=np.stack([X,Y,Z],2); I=np.full((h,w,3),.012); I[...,2]*=1.25
    def lob(d,k,c): d=np.array(d,float); d/=np.linalg.norm(d); return np.exp(k*(D@d-1))[...,None]*np.array(c)
    I+=lob((0,-1,.45),2.6,(.30,.285,.265))+lob((-.9,-1,.55),16,(1.7,1.62,1.5))+lob((1.0,-1,.25),26,(.80,.90,1.0))+lob((0,.1,1),3,(.16,.155,.15))
    # panouri lungi (reflexe drepte pe metal)
    az=np.arctan2(D[...,0],-D[...,1]); el=np.arcsin(np.clip(D[...,2],-1,1)); b=lambda x,m,s:1/(1+np.exp((np.abs(x-m)-s)*40)); I+=(b(az,-.62,.10)*b(el,.25,.62))[...,None]*np.array([2.2,2.1,1.95])+(b(az,.78,.06)*b(el,.15,.55))[...,None]*np.array([1.1,1.2,1.3])
    # oglinda cu becuri, în spate
    for i in range(7):
        for x,z in ((-.55,-.25+i*.17),(.55,-.25+i*.17)): I+=lob((x,1,z),900,(26,17,8.5))
    for i in range(1,5): I+=lob((-.55+i*.22,1,.77),900,(26,17,8.5))
    return I.astype(np.float32)
if __name__=="__main__":
    I=harta(); OpenEXR.File({"compression":OpenEXR.ZIP_COMPRESSION,"type":OpenEXR.scanlineimage},{"RGB":I}).write(sys.argv[1]); print(I.max(),I.mean())
