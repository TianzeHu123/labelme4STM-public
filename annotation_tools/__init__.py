"""Standalone Labelme annotation utilities."""

from .label_file import LabelFile, LabelFileError
from .shape import masks_to_bboxes, shape_to_mask, shapes_to_label

__all__ = ["LabelFile", "LabelFileError", "masks_to_bboxes", "shape_to_mask", "shapes_to_label"]
