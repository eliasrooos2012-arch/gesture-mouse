import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
import pyautogui
import numpy as np
import time
import urllib.request
import os

CAM        = 0
SPEED      = 8.0
SMOOTH     = 0.4
DEAD       = 0.004
PINCH_IN   = 0.07
PINCH_OUT  = 0.10
DOUBLE_GAP = 0.4

def fetch(url, dest):
    if not os.path.exists(dest):
        print("downloading model...")
        urllib.request.urlretrieve(url, dest)

root  = os.path.dirname(os.path.abspath(__file__))
model = os.path.join(root, "hand_landmarker.task")
fetch(
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task",
    model
)

det = vision.HandLandmarker.create_from_options(
    vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=model),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=1,
        min_hand_detection_confidence=0.5,
        min_hand_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )
)

pyautogui.FAILSAFE = False
SW, SH = pyautogui.size()

cx, cy   = float(SW//2), float(SH//2)
vx, vy   = 0.0, 0.0
prx, pry = None, None

pinching      = False
last_tap_time = 0.0
tap_count     = 0

cap = cv2.VideoCapture(CAM)
cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

print("ready — Q to quit")

while True:
    now = time.time()
    ok, frame = cap.read()
    if not ok:
        continue

    frame = cv2.flip(frame, 1)
    fh, fw = frame.shape[:2]

    img = mp.Image(image_format=mp.ImageFormat.SRGB,
                   data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    res = det.detect(img)

    st = "no hand"

    if res.hand_landmarks:
        lm = res.hand_landmarks[0]

        for a, b in [(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
                     (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),
                     (15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]:
            pa = (int(lm[a].x*fw), int(lm[a].y*fh))
            pb = (int(lm[b].x*fw), int(lm[b].y*fh))
            cv2.line(frame, pa, pb, (0,200,0), 2)
        for l in lm:
            cv2.circle(frame, (int(l.x*fw), int(l.y*fh)), 4, (0,255,0), -1)

        rx, ry = lm[0].x, lm[0].y
        if prx is not None:
            dx = rx - prx
            dy = ry - pry
            if abs(dx) < DEAD: dx = 0.0
            if abs(dy) < DEAD: dy = 0.0
            vx = vx + (dx-vx)*SMOOTH
            vy = vy + (dy-vy)*SMOOTH
            cx = max(0.0, min(float(SW-1), cx + vx*SW*SPEED))
            cy = max(0.0, min(float(SH-1), cy + vy*SH*SPEED))
            pyautogui.moveTo(int(cx), int(cy), _pause=False)
        prx, pry = rx, ry

        tx, ty = lm[4].x, lm[4].y
        ix, iy = lm[8].x, lm[8].y
        dist   = ((tx-ix)**2 + (ty-iy)**2) ** 0.5

        if dist < PINCH_IN and not pinching:
            pinching = True
            gap      = now - last_tap_time

            if gap < DOUBLE_GAP and tap_count == 1:
                pyautogui.rightClick(_pause=False)
                tap_count     = 0
                last_tap_time = 0.0
                st = "right click"
            else:
                pyautogui.click(_pause=False)
                tap_count     = 1
                last_tap_time = now
                st = "left click"

        elif dist > PINCH_OUT:
            pinching = False

        if now - last_tap_time > DOUBLE_GAP:
            tap_count = 0

        st = f"pinch {dist:.3f}"

    else:
        prx, pry = None, None
        vx, vy   = 0.0, 0.0

    cv2.rectangle(frame, (0,0), (fw,26), (0,0,0), -1)
    cv2.putText(frame, st, (6,18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0,255,100), 2)
    tips = ["tap once = left click", "tap twice = right click", "Q = quit"]
    for i, t in enumerate(tips):
        y = fh - 6 - i*18
        cv2.rectangle(frame,(0,y-13),(210,y+3),(0,0,0),-1)
        cv2.putText(frame, t,(4,y),cv2.FONT_HERSHEY_SIMPLEX,0.42,(180,200,255),1)

    cv2.imshow("gesture_mouse", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
