# HermesVision

Exact spatial change observation for AI agents.

**Release candidate v0.1.0 — not yet published.**

HermesVision compares two explicitly selected RGB PNG images without model inference. It reports which addressed regions changed, their bounding rectangles, the overall change bounding box and source SHA-256 hashes. Its result is suitable for consumption by a text model, a multimodal model, or ordinary software.

## Quick start

Python 3.10+ and Pillow 12.x are required. From the repository directory:

```sh
python -m pip install .
python -m unittest discover -s tests -v
python -m hermesvision --self-test
python -m examples.demo
```

Python API:

```python
from hermesvision import compare
from PIL import Image, ImageDraw

before = Image.new("RGB", (320, 240), "white")
after = before.copy()
ImageDraw.Draw(after).rectangle((40, 50, 79, 89), fill="red")
result = compare(before, after)
print(result["changed_bbox_xyxy"])  # [40, 50, 80, 90]
print(result["changed_leaf_count"]) # 16
```

CLI: provide the expected SHA-256 for each file (e.g. `sha256sum` or PowerShell `Get-FileHash`):

```sh
hermesvision --before first.png --after second.png --before-sha256 SHA256_FIRST --after-sha256 SHA256_SECOND
```

## Contract

An 8 × 6 base grid is subdivided twice into 2 × 2 child grids: 768 non-overlapping leaves. Addresses are row:column at every level. Rectangles use half-open pixel coordinates [x0,y0,x1,y1]. All RGB channel differences are exact, including one-bit changes. Image dimensions must match; geometry mismatch returns HOLD. Only single-frame RGB PNG files are accepted by the file API. Each image is bounded to 64 MiB encoded bytes, 8,847,360 decoded pixels and at least 32 pixels per side. Expected hashes verify the actual bytes decoded, not provenance or permission.

The result contains changed addresses, not the changed pixel payload. It does not reconstruct the next frame or understand object identity, meaning, color labels, motion direction or user intent. It does not capture screens, perform OCR, make network requests, start background monitoring or control computers. No model weights or private Hermes dependencies are included.

## License and support

Apache License 2.0 has been selected for the public release. See [LICENSE](LICENSE). Copyright 2026 Nikolai Vins (Николай Винс). HermesAGI is the project brand.

**Developer and stated copyright holder:** Nikolai Vins. **Planned commercial representative and publisher:** Mailim-Kazakhstan LLP, subject to formal written authorization. Commercial services are separate from the free Apache 2.0 software license. See [NOTICE](NOTICE). No payment is required to use the software.

## Support HermesVision

Voluntary support helps maintain HermesVision and independent AI research. Support is optional, does not confer additional software rights, and is separate from paid corporate services.

[Support via PayPal](https://www.paypal.me/HermesAGI)

## Русский

HermesVision — независимый математический модуль для ИИ и обычных программ. Он точно определяет, какие из 768 адресных областей двух кадров изменились, и выдаёт координаты с проверкой хешей. Это не нейросетевое распознавание и не непрерывный видеопоток. Установка и тесты описаны выше.
