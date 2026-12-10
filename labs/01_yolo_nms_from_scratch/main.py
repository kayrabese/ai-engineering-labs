import math
import sqlite3
from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class BoundingBox:
    x: float
    y: float
    width: float
    height: float
    score: float
    class_id: int

    def area(self) -> float:
        return self.width * self.height

    def iou(self, other: 'BoundingBox') -> float:
        x1 = max(self.x, other.x)
        y1 = max(self.y, other.y)
        x2 = min(self.x + self.width, other.x + other.width)
        y2 = min(self.y + self.height, other.y + other.height)

        inter_area = max(0, x2 - x1) * max(0, y2 - y1)
        union_area = self.area() + other.area() - inter_area
        return inter_area / union_area if union_area > 0 else 0


def non_maximum_suppression(boxes: List[BoundingBox], iou_threshold: float) -> List[BoundingBox]:
    boxes = sorted(boxes, key=lambda box: box.score, reverse=True)
    selected_boxes = []

    while boxes:
        current_box = boxes.pop(0)
        selected_boxes.append(current_box)
        boxes = [box for box in boxes if current_box.iou(box) < iou_threshold]

    return selected_boxes

# Örnek kullanım
if __name__ == '__main__':
    boxes = [
        BoundingBox(0, 0, 10, 10, 0.9, 1),
        BoundingBox(1, 1, 10, 10, 0.8, 1),
        BoundingBox(15, 15, 10, 10, 0.7, 2),
    ]
    selected = non_maximum_suppression(boxes, 0.5)
    for box in selected:
        print(f'Box: {box}')
