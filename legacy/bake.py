"""Python 3 and Shapely 2. See README.md for sources."""
import json,gzip,os,urllib.request
from shapely.geometry import Polygon,LineString,box,shape
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient
def get(name,url):
 if not os.path.exists(name):urllib.request.urlretrieve(url,name)
get('east.json','https://api.openstreetmap.org/api/0.6/map.json?bbox=-99.476,27.585,-99.461,27.598')
get('ms.gz','https://minedbuildings.z5.web.core.windows.net/global-buildings/2026-02-03/global-buildings.geojsonl/RegionName=UnitedStates/quadkey=023130232/part-00192-4feead82-d499-422b-94cb-c036c212127a.c000.csv.gz')
e=json.load(open('east.json'))['elements']
nodes={i['id']:(i['lon'],i['lat']) for i in e if i['type']=='node'}
ways=[i for i in e if i['type']=='way' and 'tags' in i]
def points(w):return [nodes[j] for j in w['nodes']]
base=Polygon(points(next(w for w in ways if w['id']==739703075)))
x,y=base.centroid.coords[0]
print(x,y,base.area*1.09e10,len(base.exterior.coords))
def local(p):return affine_transform(p,[98730,0,0,110810,-x*98730,-y*110810])
area=box(-550,-550,550,550)
def coords(c):return [[round(a,2),round(b,2)] for a,b in c]
buildings=[]; roads=[]
def add(p,id,h):
 if not p.is_valid or p.area<9 or not area.covers(p):return
 buildings.append(dict(id=id,ring=coords(orient(p).exterior.coords[:-1]),height=round(h,2) if h>0 else 4.5,estimatedBy='Microsoft' if h>0 else 'default'))
for l in gzip.open('ms.gz'):
 a=json.loads(l);u,v=a['geometry']['coordinates'][0][0]
 if abs(u-x)>.007 or abs(v-y)>.006:continue
 p=shape(a['geometry'])
 if p.intersects(base):churchHeight=a['properties']['height'];continue
 add(local(p),'ms-'+str(len(buildings)),a['properties']['height'])
add(local(base),'crossroads',churchHeight)
for w in ways:
 t=w['tags'];k=t.get('highway')
 if not k or k in ['proposed','construction','steps','path','cycleway','footway']:continue
 line=local(LineString(points(w))).intersection(area)
 for segment in getattr(line,'geoms',[line]):
  if segment.is_empty or segment.geom_type!='LineString':continue
  roads.append(dict(id=w['id'],name=t.get('name',''),width=dict(primary=14,secondary=12,tertiary=10,service=5).get(k,7),points=coords(segment.coords)))
print(len(buildings),len(roads),sum(b['estimatedBy']=='Microsoft' for b in buildings),buildings[-1])
json.dump(dict(origin=[x,y],buildings=buildings,roads=roads),open('district.json','w'),separators=(',',':'))
