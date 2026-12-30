"""Check build evidence in a fresh directory without network access."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT/"skills/u9-game-dev/scripts/game_progress.py"


class TestNewBuild(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.marker = self.root/".u9-build.json"

    def command(self, mode, status=0):
        r = subprocess.run([sys.executable,"-X","utf8",str(CLI),"--project",str(self.root),mode],
                           capture_output=True,encoding="utf8")
        self.assertEqual(r.returncode,status,r.stdout+r.stderr)
        return r.stdout

    def test_omitted_plan_keeps_game_and_lookup_checks(self):
        self.command("--init")
        self.assertTrue(self.marker.exists())
        jobs = json.loads((self.root/"progress.json").read_bytes())["drawing"]
        self.assertTrue({"payoff","failure","controls"} <= {j["id"] for j in jobs})
        self.command("--check",1)
        self.assertIn("list_assets",(self.root/"PROGRESS.html").read_text("utf8"))
        data = json.loads(self.marker.read_bytes())
        data.update(access="offline",reason="用户未授权外部访问")
        self.marker.write_text(json.dumps(data),"utf8")
        self.assertIn("明确离线",self.command("--verify-lookups"))

    def test_partial_mixed_and_repeated_receipts(self):
        self.command("--verify-lookups",1)
        self.command("--preflight")
        data = json.loads(self.marker.read_bytes())
        self.assertIn(data["build_id"],self.command("--preflight"))
        data.update(access="free",reason="未授权积分",decisions=dict(assets="无匹配",skills="目录",screens="仅参考布局"))
        for step, tool in zip(["genre","project","screens","skills","assets"],
                              ["get_catalog","get_catalog","search_archived_screens","list_skills","list_assets"]):
            data["receipts"].append(dict(build_id=data["build_id"],step=step,tool=tool,result_sha256="a"*64,count=0))
        for i in range(4):
            self.marker.write_text(json.dumps(data),"utf8")
            self.command("--verify-lookups",0 if i==0 else 1)
            if i==0:
                data["receipts"][-1]["build_id"]="b"*32
            elif i==1:
                data["receipts"][-1]=data["receipts"][0]
            else:
                data["access"]="unavailable"
