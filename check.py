"""Validate coordinates, flag duplicate locations and select nearby business records."""
import argparse,csv,os,sys,json,re
from pathlib import Path
import math

def point(lat,lon):
 x,y=float(lat),float(lon)
 if not (-90<=x<=90 and -180<=y<=180): raise ValueError
 return x,0 if abs(x)==90 else (-180 if y==180 else y)

def distance(a,b):
 x,y=map(math.radians,a)
 u,v=map(math.radians,b)
 h=math.sin((x-u)/2)**2+math.cos(x)*math.cos(u)*math.sin((y-v)/2)**2
 return 12742*math.asin(math.sqrt(min(1,h)))

def check(path):
 center=point(args.lat,args.lon)
 radius=float(args.radius_km)
 if not math.isfinite(radius) or radius<0: raise ValueError
 seen={}
 selected=[]
 with path.open(encoding="utf-8-sig",newline="") as f:
  rows=csv.DictReader(f,strict=True)
  fields=rows.fieldnames or []
  if len(set(fields))!=len(fields) or not {"lat","lon"}<=set(fields): raise ValueError
  i=1
  for i,row in enumerate(rows,2):
   try:
    if None in row or None in row.values(): raise ValueError
    p=point(row["lat"],row["lon"])
   except ValueError:
    yield f"Record {i}: invalid coordinates or row length"
    continue
   if p in seen:
    yield f"Record {i}: duplicates record {seen[p]}"
    continue
   seen[p]=i
   if distance(p,center)<=radius: selected.append(i)
 if i==1: yield "No records"
 print("Selected records:",json.dumps(selected))
if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("path",type=Path)
 parser.add_argument('--lat',default='0')
 parser.add_argument('--lon',default='0')
 parser.add_argument('--radius-km',default='10')

 args=parser.parse_args()
 errors=0
 try:
  for issue in check(args.path):
   errors+=1
   print("Error:",issue)
 except (OSError,ValueError,csv.Error,KeyError,RecursionError,OverflowError) as error:
  print("Cannot process input:",type(error).__name__)
  errors+=1
 print(f"Findings: {errors}")
 if os.getenv("GITHUB_OUTPUT"):
  with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as output:print(f"errors={errors}",file=output)
 sys.exit(int(bool(errors)))
