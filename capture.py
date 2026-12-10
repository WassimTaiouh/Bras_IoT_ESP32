import cv2
import numpy as np
import json
import time

# --- Config ---
MOG_HISTORY = 50
MOG_THRESHOLD = 25
MIN_AREA = 500
PX_PER_DEG = 80
DIRECTION_CHANGE = 40
ROI = (100, 50, 400, 350)
OUTPUT_FILE = "segments.json"

bg_subtractor = cv2.createBackgroundSubtractorMOG2(
    history=MOG_HISTORY, varThreshold=MOG_THRESHOLD, detectShadows=True
)

segments = []
current = None
last_dir = None
prev_cx, prev_cy = None, None

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

def direction(dx, dy):
    return np.degrees(np.arctan2(dy, dx)) % 360

def dir_changed(d1, d2):
    diff = abs(d1 - d2)
    return min(diff, 360 - diff) > DIRECTION_CHANGE

def dir_to_servo(d):
    return int((d + 22.5) / 45.0) % 6

def save_live():
    """Écrit uniquement le dernier segment."""
    seg = {'servo': current['servo'], 'deg': round(current['deg'], 2), 'dir': round(current['dir'], 1), 't': current['t']}
    with open(OUTPUT_FILE, "w") as f:
        json.dump(seg, f, indent=2)

def close_segment():
    global current, last_dir
    if current is not None:
        segments.append(current)
        save_live()
        print(f"  Segment {len(segments)}: S{current['servo']} → {current['deg']:.1f}° (dir={current['dir']:.0f}°)")
        print(json.dumps({'servo': current['servo'], 'deg': round(current['deg'], 2), 'dir': round(current['dir'], 1), 't': current['t']}))
        current = None
        last_dir = None 

print("Capture LIVE… (q = stop)")

for _ in range(30):
    cap.read()

while cap.isOpened():
    ok, frame = cap.read()
    if not ok:
        break

    mask = bg_subtractor.apply(frame)
    mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)[1]
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))

    m = np.zeros_like(mask)
    m[ROI[1]:ROI[1]+ROI[3], ROI[0]:ROI[0]+ROI[2]] = mask[ROI[1]:ROI[1]+ROI[3], ROI[0]:ROI[0]+ROI[2]]
    mask = m

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    arm_cx, arm_cy = None, None

    if contours:
        largest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest) > MIN_AREA:
            M = cv2.moments(largest)
            arm_cx = int(M['m10'] / M['m00'])
            arm_cy = int(M['m01'] / M['m00'])
            cv2.drawContours(frame, [largest], -1, (0, 255, 0), 2)
            cv2.circle(frame, (arm_cx, arm_cy), 5, (0, 0, 255), -1)

    if arm_cx is not None and prev_cx is not None:
        dx = arm_cx - prev_cx
        dy = arm_cy - prev_cy
        mag = np.sqrt(dx**2 + dy**2)

        if mag > 3:
            d = direction(dx, dy)
            servo_idx = dir_to_servo(d)

            if last_dir is None or dir_changed(last_dir, d):
                close_segment()
                current = {
                    'servo': servo_idx,
                    'deg': mag / PX_PER_DEG,
                    'dir': d,
                    'dx': dx,
                    'dy': dy,
                    't': time.time()
                }
                last_dir = d
            else:
                current['dx'] += dx
                current['dy'] += dy
                current['deg'] = np.sqrt(current['dx']**2 + current['dy']**2) / PX_PER_DEG

            cv2.putText(frame, f"S{servo_idx} : {current['deg']:.0f}°", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        else:
            close_segment()
            cv2.putText(frame, "Stable", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 0), 2)
    elif arm_cx is None:
        close_segment()
        cv2.putText(frame, "Bras non détecté", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    prev_cx, prev_cy = arm_cx, arm_cy
    cv2.imshow("Capture", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

close_segment()
cap.release()
cv2.destroyAllWindows()
print(f"\n{len(segments)} segments → {OUTPUT_FILE}")   