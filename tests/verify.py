"""Check the shipped place, independent of the builder's in-memory scene."""
import math
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

p = Path(__file__).resolve().parents[1]
src = p / 'src'
path = Path(sys.argv[1]) if len(sys.argv)>1 else p / '4WeeksOnARaft_0.1.0.rbxlx'
root = ET.parse(path).getroot()
assert root.get('version') == '4'
items = list(root.iter('Item'))
refs = {obj.get('referent'):obj for obj in items}
assert len(refs)==len(items)
for ref in root.iter('Ref'):
    assert ref.text in refs
def data(obj,key):
    return obj[0].find(f"*[@name='{key}']")
def value(obj,key):
    return data(obj,key).text
def vec(obj,key):
    return [float(x.text) for x in data(obj,key)]
def find(name):
    found=[obj for obj in items if value(obj,'Name')==name]
    assert len(found)==1, name
    return found[0]
assert value(find('StarterPlayer'),'GameSettingsAvatar')=='0'
assert refs[value(find('Hull'),'PrimaryPart')] is find('Waterline')
deck = find('Deck')
spawn = find('Spawn')
assert spawn.get('class')=='SpawnLocation'
assert value(spawn,'Enabled')=='true' and value(spawn,'Neutral')=='true'
def top(obj):
    return vec(obj,'CFrame')[1]+vec(obj,'size')[1]/2
assert math.isclose(top(deck),top(spawn))
assert vec(deck,'size')[::2]==[16,16]
assert len([o for o in items if value(o,'Name').startswith('Plank_')])==16
for obj in items:
    if obj.get('class') not in ('SpawnLocation','Part'): continue
    assert value(obj,'Anchored')=='true'
    assert min(vec(obj,'size'))>0
    assert (value(obj,'CanCollide')=='true') == (obj is deck)
    mat=vec(obj,'CFrame')[3:]
    for a in (0,3,6):
        for b in (0,3,6):
            assert abs(sum(mat[a+k]*mat[b+k] for k in range(3)) - (a==b))<1e-5
embedded = {value(o,'Source') for o in items if o.get('class').endswith('Script')}
assert len(embedded)==4
assert embedded=={f.read_text(encoding='utf8') for f in src.glob('*.luau')}
print('OK:',len(items),'instances, 4 scripts, 1 solid floor, R6, spawn, transforms and references')
