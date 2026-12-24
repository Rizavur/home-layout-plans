"""A cut-out screen of twelve-pointed stars for a ceiling light box: own design, drawn with the classic 'polygons in contact'
construction (straps leave the middle of every edge of a 3.12.12 tiling at a fixed angle and stop where they meet)."""
import math
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, box
from shapely.ops import unary_union


def ngon(cx,cy,r,n,ph=0): return [(cx+r*math.cos(ph+2*math.pi*k/n),cy+r*math.sin(ph+2*math.pi*k/n)) for k in range(n)]
def isect(p,d,q,e):
    det=d[0]*-e[1]+e[0]*d[1]
    if abs(det)<1e-9: return None
    rx,ry=q[0]-p[0],q[1]-p[1]; t=(rx*-e[1]+e[0]*ry)/det; return t
def hankin(poly,ang,ext=1.0):
    """lines from every edge midpoint at angle ang to the edge, inwards, trimmed where they meet the neighbour's"""
    n=len(poly); cx=sum(p[0] for p in poly)/n; cy=sum(p[1] for p in poly)/n; M=[]
    for k in range(n):
        a,b=poly[k],poly[(k+1)%n]; m=((a[0]+b[0])/2,(a[1]+b[1])/2); u=(b[0]-a[0],b[1]-a[1]); L=math.hypot(*u); u=(u[0]/L,u[1]/L); nrm=(-u[1],u[0])
        if (cx-m[0])*nrm[0]+(cy-m[1])*nrm[1]<0: nrm=(-nrm[0],-nrm[1])
        c,s=math.cos(ang),math.sin(ang); M.append((m,(u[0]*c+nrm[0]*s,u[1]*c+nrm[1]*s),(-u[0]*c+nrm[0]*s,-u[1]*c+nrm[1]*s)))
    out=[]
    for k in range(n):
        m,r,l=M[k]; m2,r2,l2=M[(k+1)%n]; t=isect(m,r,m2,l2)
        if t is None or t<0: continue
        x=(m[0]+r[0]*t,m[1]+r[1]*t); out.append([m,x,m2])
    return out
def pattern(W,H,a=228.0, ang=math.radians(66), w=8.0):
    """3.12.12 tiling (dodecagons on a triangular lattice): star-and-rosette lines, thickened into straps"""
    R12=a/2/math.cos(math.pi/12); L=[]; PH=0.0
    ry=a*math.sqrt(3)/2
    for j in range(-1,int(H/ry)+3):
        for i in range(-2,int(W/a)+3):
            cx=i*a+(a/2 if j%2 else 0)+W/2; cy=j*ry
            d=ngon(cx,cy,R12,12,math.pi/12); L+=hankin(d,ang)
            st=hankin(d,ang); rho=math.hypot(st[0][1][0]-cx,st[0][1][1]-cy); P=lambda r,q:(cx+r*math.cos(q),cy+r*math.sin(q)); h=math.pi/12
            for k in range(12):                                      # petals: two spokes, a pointed outer end; a twelve-point star at the heart
                t=2*math.pi*k/12+PH
                L.append([P(rho,t+h),P(.50*rho,t+h)]); L.append([P(rho,t-h),P(rho*1.17,t),P(rho,t+h)])
                L.append([P(.50*rho,t-h),P(.36*rho,t),P(.50*rho,t+h)])
            for k in range(6):                                       # the triangles between three neighbours
                q=math.pi/3*k+math.pi/6; tc=(cx+a/math.sqrt(3)*math.cos(q),cy+a/math.sqrt(3)*math.sin(q)); s3=2*R12*math.sin(math.pi/12)
                tri=ngon(tc[0],tc[1],s3/math.sqrt(3),3,q); L+=hankin(tri,ang)
    s=unary_union([LineString(l).buffer(w/2,cap_style=2,join_style=2) for l in L])
    return s.intersection(box(0,0,W,H))

def corridor(c):
    """Bedroom corridor (8500-10150 x 3900-5000): a dropped ceiling at 2520 with a 1370 x 570 light box; the screen sits 14 mm up in
    the opening and an even, bright panel shines through it from 54 mm above."""
    M = c.MATS; M['jali'] = ('Ceiling_Star_Screen_Warm_Grey', 172, 161, 146, 255); M['lpanel'] = ('Light_Panel_Bright', 255, 246, 230, 255)
    B = c.B; z = 2520; X0, X1, Y0, Y1 = 8500, 10150, 3900, 5000; x0, x1, y0, y1 = 8640, 10010, 4165, 4735; it = c.item('Corridor_Ceiling_with_Star_Screen_Light_Box', 'Corridor_Star_Panel')
    for (a, b, d, e) in ((X0, X1, Y0, y0), (X0, X1, y1, Y1), (X0, x0, y0, y1), (x1, X1, y0, y1)): B(it, a, b, d, e, z, z + 12, 'fceil')
    for (a, b, d, e) in ((x0 - 9, x1 + 9, y0 - 9, y0), (x0 - 9, x1 + 9, y1, y1 + 9), (x0 - 9, x0, y0, y1), (x1, x1 + 9, y0, y1)): B(it, a, b, d, e, z + 2, 2602, 'white')
    B(it, x0, x1, y0, y1, 2596, 2600, 'lpanel')
    s = pattern(y1 - y0, x1 - x0); s = unary_union([s, box(0, 0, y1 - y0, x1 - x0).difference(box(8, 8, y1 - y0 - 8, x1 - x0 - 8))]).simplify(.25)
    za, zb = z + 14, z + 22; T = []; Q = lambda p, h: (x0 + p[1], y0 + p[0], h)
    for g in (s.geoms if hasattr(s, 'geoms') else [s]):
        for t in constrained_delaunay_triangles(g).geoms:
            q = list(t.exterior.coords)[:3]; T.append(([Q(p, za) for p in q], (0, 0, -1)))
        for ring in [g.exterior] + list(g.interiors):
            r = list(ring.coords); left = ring.is_ccw == (ring is g.exterior); k = -1 if left else 1         # is the strap on the left of the way round?
            for (p, q) in zip(r, r[1:]):
                u, v = k * (p[1] - q[1]), k * (q[0] - p[0]); d = (v, u, 0)                                   # away from the strap
                T.append(([Q(p, za), Q(q, za), Q(q, zb)], d)); T.append(([Q(p, za), Q(q, zb), Q(p, zb)], d))
    it['prisms'].append((5, T, 0, 0, 'jali'))
