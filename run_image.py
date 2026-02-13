import os
import argparse
import cv2
import torch


def main():
    parser = argparse.ArgumentParser(description='Run YOLOv5 fire detection on a single image')
    parser.add_argument('--image', '-i', required=True, help='Path to input image')
    parser.add_argument('--weights', '-w', default='model/yolov5s_best.pt', help='Path to model weights')
    parser.add_argument('--out', '-o', default='results/output.jpg', help='Output image path')
    parser.add_argument('--conf', type=float, default=0.2, help='Confidence threshold')
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out) or '.', exist_ok=True)

    # load model
    model = torch.hub.load('ultralytics/yolov5', 'custom', path=args.weights, force_reload=False)
    model.conf = args.conf

    # read image (BGR)
    img_bgr = cv2.imread(args.image)
    if img_bgr is None:
        print(f'ERROR: cannot read image {args.image}')
        return

    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)

    results = model(img_rgb, size=640)
    detections = results.xyxy[0]

    if len(detections) > 0:
        print('🔥 FIRE DETECTED!')
        for *xyxy, conf, cls in detections.tolist():
            print(f'  bbox={xyxy} conf={conf:.2f} class={int(cls)}')
    else:
        print('No detections')

    # render returns RGB image
    rendered = results.render()[0]
    out_bgr = cv2.cvtColor(rendered, cv2.COLOR_RGB2BGR)
    cv2.imwrite(args.out, out_bgr)
    print(f'Saved annotated output to {args.out}')


if __name__ == '__main__':
    main()
