import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from annotation_tools import LabelFile, LabelFileError, masks_to_bboxes, shape_to_mask, shapes_to_label
from annotation_tools.image import img_arr_to_b64, img_b64_to_arr, img_pil_to_data


class ToolsTest(unittest.TestCase):
    def test_round_trip(self):
        image = Image.new("RGB", (9, 6), "blue")
        shapes = [{"label": "区域", "shape_type": "rectangle", "points": [[1, 1], [3, 2]]}]
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "sample.json"
            image.save(target.with_suffix(".png"))
            for payload in (None, img_pil_to_data(image)):
                LabelFile().save(target, shapes, "sample.png", payload, {"checked": True})
                if payload is not None:
                    target.with_suffix(".png").unlink()
                result = LabelFile(target)
                self.assertEqual(result.shapes, shapes)
                self.assertTrue(result.flags["checked"])
                self.assertEqual((result.imageWidth, result.imageHeight), image.size)

    def test_path_escape(self):
        with self.assertRaises(LabelFileError):
            LabelFile().save("sample.json", [], "../outside.png")

    def test_pixels(self):
        pixels = np.arange(48, dtype=np.uint8).reshape((6, 8))
        np.testing.assert_array_equal(img_b64_to_arr(img_arr_to_b64(pixels)), pixels)

    def test_masks(self):
        shapes = [{"label": "a", "shape_type": "rectangle", "points": [[1, 2], [4, 3]]}]
        labels, instances = shapes_to_label((6, 8), shapes, {"a": 2})
        self.assertEqual(labels.sum(), 16)
        np.testing.assert_array_equal(masks_to_bboxes(instances[None] == 1), [[2, 1, 4, 5]])
        self.assertTrue(shape_to_mask((6, 8), [[2, 2], [4, 2]], "circle")[2, 2])
