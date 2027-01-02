from pathlib import Path
import base64
from tempfile import TemporaryDirectory
import sys
import unittest
from types import SimpleNamespace

from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/u9-game-dev/scripts"))
import visual_trace as vt


class TraceTests(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name).resolve()
        def picture(name,x,color="red",w=320):
            im=Image.new("RGB",(w,180),"navy")
            ImageDraw.Draw(im).ellipse((x,20,x+60,88),fill=color)
            im.save(self.root/name)
        picture("original.png",25)
        picture("guide.png",35,"green")
        picture("art.png",45,"orange")
        picture("play.png",55,"orange")
        picture("phone.png",5,w=140)
        picture("hidden.png",600)
        (self.root/"game.js").write_text("drawHero()",encoding="utf8")
        src=(self.root/"original.png").read_bytes()
        job=dict(id="action",state="hud",source_ids=["a"],improve="redraw",level=None)
        ref=dict(source_id="a",image_number=1,sha256=vt.digest(src),layout_only=True,partial=False)
        self.spec=dict(version=1,references=[ref],jobs=[job],palette={"surface":"#335599","primary":"#ff8833"})
        self.raw=dict(content=[dict(type="image",data=base64.b64encode(src).decode())],
                      structuredContent=dict(design_plan=dict(tasks=[],scene_art=dict(drawing=self.spec))))
        self.batch=dict(id="one",jobs=["action"],guides=["guide.png"],keep="negative space",improve="enlarge player",
                        search=[dict(role="actor",query="player",ids=[],decision="no match")],prompt="make layer")
        row=dict(id="action",mode="generated",code="game.js",binding="drawHero",file="art.png",batch="one",
                 hidden="hidden.png",frame="17",test="running",assessment="hero at left")
        self.report=SimpleNamespace(root=self.root,gaps=[],progress={"drawing":[row]},references=set(),pairs={},
                         records={"tests":[dict(id="running",_done=True,_sha="hash",screenshot="play.png",state="hud",
                                                frame="17",viewport="320x180")]})

    def test_real_arguments_and_layer_probe(self):
        def sender(**request):
            self.assertEqual(len(request["referenced_image_paths"]),2)
            self.assertEqual(Path(request["referenced_image_paths"][0]),self.root/"guide.png")
            return dict(file="art.png",call_id="local-fixture")
        vt.dispatch(self.root,self.raw,self.batch,sender)
        self.assertEqual(len(vt.verify(self.report,self.spec)),1,self.report.gaps)
        source = self.spec["references"][0]
        self.assertEqual(self.report.pairs, {("a",source["sha256"]):("hash","action","hero at left")})
        for changed in [dict(binding="fake"),dict(hidden="play.png"),dict(hidden="phone.png"),dict(file="guide.png"),
                        dict(frame="771"),dict(test="none"),dict(mode="text_only")]:
            old=self.report.progress["drawing"][0]
            self.report.progress["drawing"]=[dict(old,**changed)]
            self.report.pairs.clear()
            self.assertFalse(vt.verify(self.report,self.spec),changed)
            self.assertEqual(self.report.pairs,{})
            self.report.progress["drawing"]=[old]
        (self.root/"guide.png").write_bytes((self.root/"hidden.png").read_bytes())
        self.assertFalse(vt.verify(self.report,self.spec))

    def test_no_false_attachment_claim(self):
        with self.assertRaises(ValueError):
            vt.prepare(self.root,self.raw,dict(self.batch,guides=["original.png"]))
        request=vt.prepare(self.root,self.raw,self.batch)
        self.assertFalse(vt.verify(self.report,self.spec))
        with self.assertRaises(ValueError):
            vt.record(self.root,"one",dict(request,referenced_image_paths=[]),"art.png")
        with self.assertRaises(ValueError):
            vt.record(self.root,"one",dict(request,prompt="changed"),"art.png")

    def test_same_frame_comparison(self):
        self.assertRaises(ValueError,vt.size_and_difference,self.root,"play.png","phone.png")
        self.assertRaises(ValueError,vt.size_and_difference,self.root,"play.png","play.png")


if __name__=="__main__":
    unittest.main()
