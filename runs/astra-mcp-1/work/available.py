from via_check import *
from shapely import contains_xy
from shapely.ops import nearest_points
actions.update(json.load(open('tmp/actions.json')))
actions2=dict(list(actions.items())[:155])
actions.clear();actions.update(actions2)
obs=keep([], .203)
def near(x,y):
 p=Point(x,y)
 if obs.intersects(p):p=nearest_points(p,obs.boundary)[1]
 if obs.distance(p)<.012 and obs.buffer(.012).intersects(p):p=nearest_points(p,obs.buffer(.012).boundary)[1]
 return (round(p.x,3),round(p.y,3))
for x,y in [(25.1,16.2),(30.29,11.0),(30.3,16.2),(26,16.3),(14.4,26.48),(12.95,26.675),(14.9,24.675),(15.4,26.45),(13.9,27.88),(18.48,28.32),(17.5,26.22),(18.6,26.22),(16.4,19.6),(14.9,24.675),(15.99,23.75),(18.6,26.75),(15.16,25.9),(12.5,27.6),(14,27.2),(16.4,27.1),(12.95,27.6)]:
 print(x,y,*near(x,y))
