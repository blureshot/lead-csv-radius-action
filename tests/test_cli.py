import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
 def run_file(self,data,expected,ext='csv',options=(),contains=""):
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/("sample input."+ext)
   path.write_text(data,encoding="utf8")
   out=Path(tmp)/"outputs"
   result=subprocess.run([sys.executable,str(ROOT/"check.py"),*options,str(path)],capture_output=True,text=True,env={**os.environ,"GITHUB_OUTPUT":str(out)})
   self.assertEqual(result.returncode,int(bool(expected)),result.stdout+result.stderr)
   self.assertEqual(out.read_text().strip(),f"errors={expected}")
   self.assertIn(contains,result.stdout)
 def test_valid(self):
  self.run_file((ROOT/'tests/sample.csv').read_text(),0)
 def test_empty(self):
  self.run_file("",1)
 def test_range(self):
  self.run_file('lat,lon\n91,0\n0,181',2)
 def test_duplicate(self):
  self.run_file('lat,lon\n0,180\n0.0,-180',1)
 def test_nan(self):
  self.run_file('lat,lon\nnan,0',1)
 def test_filter(self):
  self.run_file('name,lat,lon\nNorth,0,0.01\nSouth,0,-1\n',0,'csv',[],'Selected records: [2]')
 def test_zero(self):
  self.run_file('name,lat,lon\nNorth,0,0.01\nSouth,0,-1\n',0,'csv',['--radius-km=0'],'Selected records: []')
 def test_date_line(self):
  self.run_file('lat,lon\n0,-179.99',0,'csv',['--lon=179.99'],'[2]')
