# HermesVision

Exact spatial change observation for AI agents.

**Version 0.1.0 — initial open-source release.**

HermesVision compares two explicitly selected RGB PNG images without model inference. It reports which addressed regions changed, their bounding rectangles, the overall change bounding box and source SHA-256 hashes. Its result is suitable for consumption by a text model, a multimodal model, or ordinary software.

## FENIRVA and the HermesAGI ecosystem

HermesVision is an independent open-source project within the broader HermesAGI research ecosystem. [FENIRVA — Intelligence Reborn](https://fenirva.top/) is our AI platform for conversational and creative workflows. The public HermesVision module is independently installable and does not require FENIRVA or any private Hermes components.

### Spatial observation for text-only AI models

An external mathematical visual sensor can give even a small text-only language model access to structured information about changes in images, without requiring a vision encoder or image tokens. In preliminary CPU-only synthetic tests with Nanbeige 4.3 3B Chiseled, a lightweight text adapter enabled the model to interpret change locations and identify a target interface panel or observation status. It answered 7 of 9 cases correctly in one test and 8 of 13 on an expanded set with new images; both sets included negative controls. This is evidence of partial tool-assisted spatial perception, not native vision or a general image-recognition benchmark. The model can still misinterpret positions, and the current module does not identify objects or colors.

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

HermesVision is licensed under Apache License 2.0. See [LICENSE](LICENSE). Copyright 2026 Nikolai Vins (Николай Винс). HermesAGI is the project brand.

**Developer and stated copyright holder:** Nikolai Vins. **Planned commercial representative and publisher:** Mailim-Kazakhstan LLP, subject to formal written authorization. Commercial services are separate from the free Apache 2.0 software license. See [NOTICE](NOTICE). No payment is required to use the software.

## Support HermesVision

Voluntary support helps maintain HermesVision and independent AI research. Support is optional, does not confer additional software rights, and is separate from paid corporate services.

[Support via PayPal](https://www.paypal.me/HermesAGI)

## Русский

HermesVision — независимый математический модуль для ИИ и обычных программ. Он точно определяет, какие из 768 адресных областей двух кадров изменились, и выдаёт координаты с проверкой хешей. Это не нейросетевое распознавание и не непрерывный видеопоток. Установка и тесты описаны выше.

HermesVision входит в экосистему разработок HermesAGI и связан с исследованиями [FENIRVA](https://fenirva.top/). Даже небольшая текстовая модель без встроенного зрения может получать информацию об изменениях изображений через внешний математический сенсор; предварительные испытания подтверждают частичное, но пока не полностью надёжное пространственное восприятие.
