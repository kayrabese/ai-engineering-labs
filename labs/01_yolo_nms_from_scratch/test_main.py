import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from main import BoundingBox, non_maximum_suppression
import pytest
import math


def test_iou():
    box1 = BoundingBox(0, 0, 10, 10, 0.9, 1)
    box2 = BoundingBox(5, 5, 10, 10, 0.8, 1)
    assert math.isclose(box1.iou(box2), 0.14285714285714285, rel_tol=1e-9)


def test_non_maximum_suppression():
    boxes = [
        BoundingBox(0, 0, 10, 10, 0.9, 1),
        BoundingBox(1, 1, 10, 10, 0.8, 1),
        BoundingBox(15, 15, 10, 10, 0.7, 2),
    ]
    selected = non_maximum_suppression(boxes, 0.5)
    assert len(selected) == 2
    assert selected[0].score == 0.9
    assert selected[1].score == 0.7


def test_non_maximum_suppression_no_overlap():
    boxes = [
        BoundingBox(0, 0, 10, 10, 0.9, 1),
        BoundingBox(15, 15, 10, 10, 0.8, 2),
    ]
    selected = non_maximum_suppression(boxes, 0.5)
    assert len(selected) == 2
    assert selected[0].score == 0.9
    assert selected[1].score == 0.8
