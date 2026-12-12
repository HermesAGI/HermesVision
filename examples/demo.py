"""Synthetic example; no real screenshots or files."""
from PIL import Image, ImageDraw
from hermesvision import compare
import json

before = Image.new("RGB", (320, 240), "white")
after = before.copy()
ImageDraw.Draw(after).rectangle((40, 50, 79, 89), fill="red")
print(json.dumps(compare(before, after), indent=2))
