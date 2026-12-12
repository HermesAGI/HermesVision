import hashlib
import pathlib
import random
import tempfile
import unittest
from PIL import Image, ImageDraw
from hermesvision import compare, compare_files

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

class DeltaTest(unittest.TestCase):
    def test_reference_random_odd_dimensions(self):
        rng = random.Random(412)
        for w,h in [(32,32),(641,347),(127,93)]:
            a=Image.new("RGB",(w,h),"white")
            b=a.copy()
            for _ in range(50):
                b.putpixel((rng.randrange(w),rng.randrange(h)),(255,255,254))
            d=compare(a,b)
            actual={(x,y) for y in range(h) for x in range(w) if a.getpixel((x,y))!=b.getpixel((x,y))}
            covered=set()
            for leaf in d["changed_leaves"]:
                x,y,X,Y=leaf["bounds_xyxy"]
                region={(i,j) for j in range(y,Y) for i in range(x,X)}
                self.assertTrue(actual & region)
                self.assertFalse(covered & region)
                covered.update(region)
            self.assertTrue(actual <= covered)
            self.assertEqual(d["grid"]["leaf_count"],768)
            self.assertEqual(len({l["address"] for l in d["changed_leaves"]}),d["changed_leaf_count"])
    def test_full_grid_partition(self):
        w,h=127,93
        a=Image.new("RGB",(w,h),(255,0,0))
        b=Image.new("RGB",(w,h),(0,130,0))
        d=compare(a,b);self.assertEqual(d["changed_leaf_count"],768)
        pts=[]
        for l in d["changed_leaves"]:
            x,y,X,Y=l["bounds_xyxy"];pts.extend((i,j) for j in range(y,Y) for i in range(x,X))
        self.assertEqual(len(pts),w*h);self.assertEqual(len(set(pts)),w*h)
    def test_unchanged(self):
        a=Image.new("RGB",(64,64))
        d=compare(a,a.copy());self.assertEqual(d["state"],"UNCHANGED");self.assertEqual(d["changed_leaves"],[])
    def test_single_pixel_all_channels(self):
        a=Image.new("RGB",(64,64))
        for color in [(1,0,0),(0,1,0),(0,0,1)]:
            b=a.copy();b.putpixel((63,63),color)
            d=compare(a,b);self.assertEqual(d["changed_leaf_count"],1);self.assertEqual(d["changed_bbox_xyxy"],[63,63,64,64])
    def test_geometry_mismatch(self):
        self.assertEqual(compare(Image.new("RGB",(64,64)),Image.new("RGB",(65,64)))["state"],"HOLD_GEOMETRY_MISMATCH")
    def test_small_and_wrong_mode(self):
        with self.assertRaises(ValueError):compare(Image.new("RGB",(31,64)),Image.new("RGB",(31,64)))
        with self.assertRaises(ValueError):compare(Image.new("RGBA",(64,64)),Image.new("RGBA",(64,64)))
    def test_files_and_hash(self):
        with tempfile.TemporaryDirectory() as t:
            a,b=(pathlib.Path(t)/n for n in ("a.png","b.png"))
            im=Image.new("RGB",(320,240),"white");im.save(a)
            ImageDraw.Draw(im).rectangle((40,50,79,89),fill="red");im.save(b)
            d=compare_files(a,b,digest(a),digest(b))
            self.assertEqual(d["changed_bbox_xyxy"],[40,50,80,90]);self.assertEqual(d["changed_leaf_count"],16)
            self.assertEqual(d["source_hashes"],[digest(a),digest(b)])
            with self.assertRaises(ValueError):compare_files(a,b,"0"*64,digest(b))
    def test_file_format_and_animation(self):
        with tempfile.TemporaryDirectory() as t:
            a,b=(pathlib.Path(t)/n for n in ("a.png","b.png"))
            im=Image.new("RGB",(64,64));im.save(a)
            im.save(b,format="JPEG")
            with self.assertRaises(ValueError):compare_files(a,b,digest(a),digest(b))
            im.save(b,save_all=True,append_images=[Image.new("RGB",(64,64),"red")],duration=100,loop=0)
            with self.assertRaises(ValueError):compare_files(a,b,digest(a),digest(b))
    def test_cli(self):
        import subprocess, sys, json
        with tempfile.TemporaryDirectory() as t:
            a,b=(pathlib.Path(t)/n for n in ("a.png","b.png"))
            Image.new("RGB",(64,64),"red").save(a)
            Image.new("RGB",(64,64),"blue").save(b)
            cmd=[sys.executable,"-B","-m","hermesvision","--before",str(a),"--after",str(b),"--before-sha256",digest(a),"--after-sha256",digest(b)]
            r=subprocess.run(cmd,capture_output=True,text=True,timeout=15)
            self.assertEqual(r.returncode,0,r.stderr)
            self.assertEqual(json.loads(r.stdout)["changed_leaf_count"],768)
            cmd[-1]="0"*64
            r=subprocess.run(cmd,capture_output=True,text=True,timeout=15)
            self.assertEqual(r.returncode,2)
            self.assertEqual(json.loads(r.stderr)["state"],"HOLD")
if __name__=="__main__":unittest.main()
