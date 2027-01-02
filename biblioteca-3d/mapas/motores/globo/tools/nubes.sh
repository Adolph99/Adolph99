#!/bin/bash
# nubes de three-globe (MIT) -> cache/nubes/nubes8.png
cd "$(dirname "$0")/.."; mkdir -p cache/nubes; curl -sS -m 120 https://registry.npmjs.org/three-globe/-/three-globe-2.45.7.tgz | tar xzO package/example/clouds/clouds.png > cache/nubes/nubes_rgba.png
python3 -c "
import cv2, numpy as np; a = cv2.imread('cache/nubes/nubes_rgba.png', -1).astype(np.float32); g = a[..., :3].mean(2) * (a[..., 3] / 255 if a.ndim == 3 and a.shape[2] == 4 else 1)
cv2.imwrite('cache/nubes/nubes8.png', g.astype(np.uint8)); print('nubes', g.shape, g.mean())"
