import cv2
import torch
import time
import requests

# ================== TELEGRAM CONFIG ==================
TOKEN = "8291145861:AAFlLfBh9hI0jSxE1Q65N9Sr3Xnu-yhLO_g"
CHAT_ID = "6174111475"

def send_telegram_alert(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    try:
        requests.post(url, data=payload, timeout=10)
        print("✅ Telegram alert sent")
    except Exception as e:
        print("❌ Telegram error:", e)

# ================== LOAD MODEL ==================
print("Loading Fire Detection Model...")

model = torch.hub.load(
    './yolov5',
    'custom',
    path='model/yolov5s_best.pt',
    source='local'
)

model.conf = 0.15
model.iou = 0.45

print("Model Loaded Successfully!")
print("Classes:", model.names)

# ================== CAMERA ==================
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not detected")
    exit()

print("🔥 Fire Detection Running...")

# ================== TIMERS ==================
last_fire_time = 0
FIRE_HOLD_TIME = 3

ALERT_COOLDOWN = 10
last_alert_time = 0

# ================== MAIN LOOP ==================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    fire_detected = False

    results = model(frame, size=640)
    detections = results.xyxy[0]

    for *box, conf, cls in detections:
        label = model.names[int(cls)].lower()

        if label not in ["fire", "flame", "smoke"]:
            continue

        fire_detected = True
        last_fire_time = time.time()

        x1, y1, x2, y2 = map(int, box)

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
        cv2.putText(frame, f"{label.upper()} {conf:.2f}",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

    # ================== STATUS & ALERT ==================
    if time.time() - last_fire_time < FIRE_HOLD_TIME:
        cv2.putText(frame, "🔥 FIRE DETECTED!",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

        if time.time() - last_alert_time > ALERT_COOLDOWN:
            send_telegram_alert("🔥 FIRE DETECTED! Check camera immediately!")
            last_alert_time = time.time()

    else:
        cv2.putText(frame, "SAFE",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

    cv2.imshow("Fire Detection System", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()