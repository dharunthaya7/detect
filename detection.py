import cv2
import torch

# Load YOLOv5 custom fire model
model = torch.hub.load(
    'ultralytics/yolov5',
    'custom',
    path='model/yolov5s_best.pt',  # change if needed
    force_reload=True
)

model.conf = 0.3   # confidence threshold
model.iou = 0.45

# Open camera
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Run detection on the frame
    results = model(frame, size=640)
    detections = results.xyxy[0]

    # Make writable copy
    output = frame.copy()

    if len(detections) > 0:
        status_text = "FIRE DETECTED"
        status_color = (0, 0, 255)  # Red
    else:
        status_text = "NO FIRE"
        status_color = (0, 255, 0)  # Green

    # Draw bounding boxes
    for *xyxy, conf, cls in detections:
        x1, y1, x2, y2 = map(int, xyxy)
        cv2.rectangle(output, (x1, y1), (x2, y2), (0, 0, 255), 2)
        cv2.putText(
            output,
            f"Fire {conf:.2f}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2
        )

    # Show fire / no fire text
    cv2.putText(
        output,
        status_text,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        status_color,
        3
    )

    cv2.imshow("YOLOv5 Fire Detection", output)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC key
        break

cap.release()
cv2.destroyAllWindows()