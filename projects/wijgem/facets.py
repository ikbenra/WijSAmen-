"""Candidate parallel-edge pairs, not a material classifier."""
import argparse,json,math
import cv2
import numpy as np

def pairs(lines):
    out=[]
    for i,(x,y,X,Y) in enumerate(lines):
        a=np.array([x,y],float); b=np.array([X,Y],float)
        L=np.linalg.norm(b-a)
        if L<15: continue
        u=(b-a)/L; n=np.array([-u[1],u[0]])
        for c0,d0,C,D in lines[i+1:]:
            c=np.array([c0,d0],float); d=np.array([C,D],float)
            M=np.linalg.norm(d-c)
            if M<15 or abs(np.dot(u,(d-c)/M))<math.cos(math.radians(5)): continue
            s,t=sorted([np.dot(c-a,u),np.dot(d-a,u)])
            overlap=max(0,min(L,t)-max(0,s))
            gap=abs(np.dot((c+d)/2-a,n))
            if 2<=gap<=20 and overlap>=0.65*min(L,M):
                out.append({"lines":[[int(v) for v in (x,y,X,Y)],[int(v) for v in (c0,d0,C,D)]],"gap_px":float(gap),"overlap_px":float(overlap)})
    return out

def analyze(im):
    if im is None: raise ValueError("Unreadable image")
    gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    detected=cv2.createLineSegmentDetector().detect(gray)[0]
    lines=[] if detected is None else detected.reshape(-1,4).tolist()
    candidates=pairs(sorted(lines,key=lambda l:math.hypot(l[2]-l[0],l[3]-l[1]),reverse=True)[:300])
    overlay=im.copy()
    for p in candidates:
        for x,y,X,Y in p["lines"]: cv2.line(overlay,(x,y),(X,Y),(0,255,255),1)
    return {"candidate_count":len(candidates),"candidates":candidates,"classification":"inconclusive"},overlay

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("image");p.add_argument("--overlay",default="overlay.png");a=p.parse_args()
    report,overlay=analyze(cv2.imread(a.image))
    if not cv2.imwrite(a.overlay,overlay): raise OSError("Cannot save overlay")
    print(json.dumps(report,indent=2))
