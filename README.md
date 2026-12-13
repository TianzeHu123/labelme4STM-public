# labelme4STM-public

> **Internal beta — please do not download, install, or run this software.**
> The following example is for authorized internal testers.

This standalone Python library reads and writes Labelme annotation files, converts images between Pillow, NumPy and Base64, and turns annotated shapes into pixel masks and bounding boxes. It contains no desktop application or bundled datasets.

## Example

Run from the repository root with Python 3.10 or later and the dependencies in `requirements.txt`. This example creates a synthetic image in memory.

```python
import numpy as np
from annotation_tools import LabelFile, shapes_to_label
from annotation_tools.image import img_pil_to_data
from PIL import Image

image = img_pil_to_data(Image.new("L", (32, 24)))
shapes = [{"label": "region", "points": [[4, 3], [9, 7]], "shape_type": "rectangle"}]
LabelFile().save("demo.json", shapes, "demo.png", imageData=image)
doc = LabelFile("demo.json")
classes, instances = shapes_to_label(
    (doc.imageHeight, doc.imageWidth), doc.shapes, {"region": 1}
)
assert np.count_nonzero(classes) == 30
```

Omit `imageData` to reference an existing image in the annotation directory or a subdirectory. Coordinates use (x, y). Mask arrays use (row, column). Bounding boxes use (top, left, bottom, right) with exclusive bottom and right edges.

The writer stores standard fields only. Custom top-level metadata is not copied. Embedded images and shape attributes can contain sensitive information. Review your own annotations before sharing them.

## Tests

Run `python -m unittest discover -s tests`. The tests use synthetic images only.

## Attribution and license

Adapted from [Labelme 5.0.5](https://github.com/wkentaro/labelme/tree/v5.0.5) on 2026-12-13. This edition separates the image and mask helpers from the GUI, simplifies the JSON interface and restricts external image references to local files within the annotation directory.

Distributed under GPL-3.0-or-later. See [original copyright notices](LICENSE) and [full license](COPYING). The beta notice is a request and imposes no additional license restrictions.
