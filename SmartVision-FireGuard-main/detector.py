"""Lightweight YOLO inference with ONNX Runtime (no PyTorch needed)."""
import ast

import cv2
import numpy as np
import onnxruntime as ort


class Detector:
    def __init__(self, model_path: str):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        options.enable_cpu_mem_arena = False  # keeps memory low on small hosts
        self.session = ort.InferenceSession(
            model_path, sess_options=options, providers=['CPUExecutionProvider'])
        model_input = self.session.get_inputs()[0]
        self.input_name = model_input.name
        self.size = model_input.shape[2]
        metadata = self.session.get_modelmeta().custom_metadata_map
        self.names = ast.literal_eval(metadata['names'])

    def predict(self, frame: np.ndarray, conf: float = 0.35, iou: float = 0.45) -> list:
        """Return detections as [x1, y1, x2, y2, confidence, class_id] in frame pixels."""
        height, width = frame.shape[:2]
        scale = min(self.size / height, self.size / width)
        new_w, new_h = round(width * scale), round(height * scale)
        left, top = (self.size - new_w) // 2, (self.size - new_h) // 2

        canvas = np.full((self.size, self.size, 3), 114, dtype=np.uint8)
        canvas[top:top + new_h, left:left + new_w] = cv2.resize(frame, (new_w, new_h))
        blob = canvas[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255.0

        output = self.session.run(None, {self.input_name: blob})[0][0].T
        scores = output[:, 4:]
        class_ids = scores.argmax(axis=1)
        confidences = scores.max(axis=1)
        keep = confidences >= conf
        output, class_ids, confidences = output[keep], class_ids[keep], confidences[keep]

        detections = []
        for class_id in np.unique(class_ids):
            mask = class_ids == class_id
            cx, cy, w, h = output[mask, :4].T
            x1 = np.clip((cx - w / 2 - left) / scale, 0, width)
            y1 = np.clip((cy - h / 2 - top) / scale, 0, height)
            x2 = np.clip((cx + w / 2 - left) / scale, 0, width)
            y2 = np.clip((cy + h / 2 - top) / scale, 0, height)
            boxes = np.stack([x1, y1, x2 - x1, y2 - y1], axis=1).tolist()
            class_conf = confidences[mask].tolist()
            for i in np.array(cv2.dnn.NMSBoxes(boxes, class_conf, conf, iou)).flatten():
                detections.append([float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i]),
                                   float(class_conf[i]), int(class_id)])
        return detections

    def draw(self, frame: np.ndarray, detections: list) -> np.ndarray:
        output = frame.copy()
        thickness = max(2, round(output.shape[1] / 400))
        for x1, y1, x2, y2, confidence, class_id in detections:
            name = self.names.get(class_id, str(class_id))
            color = (0, 0, 255) if name.lower() == 'fire' else (255, 160, 0)
            cv2.rectangle(output, (int(x1), int(y1)), (int(x2), int(y2)), color, thickness)
            cv2.putText(output, f'{name} {confidence:.2f}', (int(x1), max(18, int(y1) - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2, cv2.LINE_AA)
        return output
