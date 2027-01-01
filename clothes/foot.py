"""Where the standard left foot is, which shoes are built round and On the foot fits them from. Places are L along the foot from the heel, W outwards, Z up from the ground the bare foot stands on. Metres."""
import numpy as np
AX=np.array([-.113,-.9936]); AX/=np.linalg.norm(AX); PX=np.array([-AX[1],AX[0]]); C0=np.array([.178,-.046])-AX*.165; Z0=-1.4861   # the foot's own directions, in the standard body's places
def home(p): return np.c_[C0+p[:,:1]*AX+(p[:,1:2])*PX,p[:,2]+Z0]
