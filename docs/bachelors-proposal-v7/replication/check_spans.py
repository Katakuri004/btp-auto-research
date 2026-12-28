"""Inspect match spans for the two cross-platform differences; requires full clone."""
import sys
from pathlib import Path
import cv2 as cv

repo = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(repo / "v3/experiments/e04_registration"))
import common as c

c.setup_determinism()
edge = "CT018_1"
c.verify_sha256(c.DATA_ROOT/(edge+".tar"), c.EXPECTED_SHA256[edge])
photos = c.load_frames_from_tar(edge, times=(0,90,180))

def points(time, tag):
    gray = c.to_gray(photos[time,tag], crop=True)
    p,d,s = c.extract_features(gray,"sift")
    return c.filter_interior_keypoints(p,d,s,gray)

for time,tag in [(90,'FF'),(180,'FFL')]:
    fit = c.fit_from_features(points(0,tag),points(time,tag),model="similarity",
                              norm=cv.NORM_L2,ratio=.8,seed=17)
    print(edge,time,tag,fit["inliers"],fit["span_xy_px"],fit["supported"])
