"""Image quality gate; deliberately does not classify gemstones."""
import argparse,json
import cv2
import numpy as np
def measure(im):
    if im is None or im.size == 0: raise ValueError("Unreadable image")
    gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    return {"clipped_fraction":float(np.mean(np.max(im,axis=2)>=250)),
            "dark_fraction":float(np.mean(gray<=5)),
            "focus_proxy":float(cv2.Laplacian(gray,cv2.CV_64F).var()),
            "classification":"inconclusive"}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("images",nargs="+");a=p.parse_args()
    print(json.dumps([{"file":f,**measure(cv2.imread(f))} for f in a.images],indent=2))
