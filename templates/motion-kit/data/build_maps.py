"""Build the motion kit's map data from real boundaries.

india_states.json: datameet/maps States/Admin2 (official Indian state boundaries), simplified.
world.json: Natural Earth 1:50m countries, with India's outline replaced by the union of the datameet states
(so the world map also shows India's official boundary). Coordinates are [lon, lat], 3 decimals.

Usage: python build_maps.py <folder with Admin2.shp/.shx/.dbf and world50.geojson>
"""
import json
import sys
from pathlib import Path

import shapefile
from shapely.geometry import MultiPolygon, Polygon, mapping, shape
from shapely.ops import unary_union

src = Path(sys.argv[1])
here = Path(__file__).parent


def rings(geom, min_area):
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    out = []
    for p in polys:
        if p.area < min_area:
            continue
        out.append([[[round(x, 3), round(y, 3)] for x, y in p.exterior.coords]] +
                   [[[round(x, 3), round(y, 3)] for x, y in hole.coords] for hole in p.interiors if Polygon(hole).area > min_area])
    return out


reader = shapefile.Reader(str(src / 'Admin2'))
states, raw = [], []
for rec, shp in zip(reader.records(), reader.shapes()):
    geom = shape(shp.__geo_interface__).buffer(0)
    raw.append(geom)
    simple = geom.simplify(0.02, preserve_topology=True)
    c = geom.representative_point()
    states.append({'name': rec[0], 'center': [round(c.x, 3), round(c.y, 3)], 'polys': rings(simple, 0.01)})
india = unary_union(raw)
minx, miny, maxx, maxy = india.bounds
(here / 'india_states.json').write_text(json.dumps({'bbox': [minx, miny, maxx, maxy], 'states': states}, separators=(',', ':')))

world = json.loads((src / 'world50.geojson').read_text(encoding='utf-8'))
countries = []
for f in world['features']:
    name = f['properties']['ADMIN']
    if name == 'Antarctica':
        continue
    geom = india.simplify(0.05, preserve_topology=True) if name == 'India' else shape(f['geometry']).buffer(0).simplify(0.08, preserve_topology=True)
    if name in ('Pakistan', 'China'):  # India's official boundary is drawn on top; trim the overlap there
        geom = geom.difference(india.buffer(0.01))
    polys = rings(geom, 0.05)
    if polys:
        countries.append({'name': name, 'iso': f['properties']['ISO_A3'], 'polys': polys})
(here / 'world.json').write_text(json.dumps({'countries': countries}, separators=(',', ':')))
assert len(states) == 36 and any(c['name'] == 'India' for c in countries)
print(len(states), 'states', len(countries), 'countries',
      (here / 'india_states.json').stat().st_size // 1024, 'KB', (here / 'world.json').stat().st_size // 1024, 'KB')
for name in ('india_states', 'world'):  # ES modules: compositions import data, never fetch it
    (here / f'{name}.js').write_text('export default ' + (here / f'{name}.json').read_text() + ';\n')
