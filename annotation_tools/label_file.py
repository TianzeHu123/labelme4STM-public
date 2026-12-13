# Adapted from Labelme 5.0.5 for standalone use on 2026-12-13.
# SPDX-License-Identifier: GPL-3.0-or-later
import base64
import json
from pathlib import Path

from PIL import Image

from .image import apply_exif_orientation, img_data_to_pil, img_pil_to_data


class LabelFileError(ValueError):
    """Invalid annotation or image reference."""


class LabelFile:
    """Read or write one Labelme JSON file and its embedded or local image."""

    def __init__(self, filename=None):
        self.shapes = []
        self.flags = {}
        self.imagePath = None
        self.imageData = None
        if filename is not None:
            self.load(filename)

    @staticmethod
    def _local_image(filename, name):
        if not isinstance(name, str) or not name or Path(name).anchor or ".." in Path(name).parts:
            raise LabelFileError("Use a relative image path within the annotation directory")
        root = Path(filename).resolve().parent
        image = (root / name).resolve()
        if root not in image.parents:
            raise LabelFileError("Image is outside the annotation directory")
        with Image.open(image) as source:
            return img_pil_to_data(apply_exif_orientation(source))

    def load(self, filename):
        data = json.loads(Path(filename).read_text(encoding="utf-8"))
        path = data["imagePath"]
        encoded = data.get("imageData")
        if encoded is None:
            image = self._local_image(filename, path)
        else:
            image = base64.b64decode("".join(encoded.split()), validate=True)
        with img_data_to_pil(image) as source:
            self.imageWidth, self.imageHeight = source.size
        self.shapes = data["shapes"]
        self.flags = data.get("flags") or {}
        self.imagePath, self.imageData = path, image

    def save(self, filename, shapes, imagePath, imageData=None, flags=None):
        image = imageData if imageData is not None else self._local_image(filename, imagePath)
        with img_data_to_pil(image) as source:
            width, height = source.size
        data = {
            "version": "5.0.5",
            "flags": flags or {},
            "shapes": shapes,
            "imagePath": imagePath,
            "imageData": base64.b64encode(image).decode("ascii") if imageData is not None else None,
            "imageHeight": height,
            "imageWidth": width,
        }
        Path(filename).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
