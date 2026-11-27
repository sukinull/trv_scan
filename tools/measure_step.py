import sys, math
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Sphere, GeomAbs_Torus, GeomAbs_Cone

path = sys.argv[1]
shape = cq.importers.importStep(path)
solids = shape.solids().vals()
allbb = shape.val().BoundingBox() if len(solids) == 1 else cq.Compound.makeCompound(solids).BoundingBox()
print("N solids", len(solids))
print("TOTAL bbox x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f] size %.3f x %.3f x %.3f" % (
    allbb.xmin, allbb.xmax, allbb.ymin, allbb.ymax, allbb.zmin, allbb.zmax, allbb.xlen, allbb.ylen, allbb.zlen))
for i, s in enumerate(solids):
    bb = s.BoundingBox()
    print("solid %d vol %.1f bbox x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f] size %.2f x %.2f x %.2f faces %d" % (
        i, s.Volume(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax, bb.xlen, bb.ylen, bb.zlen, len(s.Faces())))

print("\n-- cylinders / spheres / tori / cones --")
for i, s in enumerate(solids):
    for f in s.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        t = ad.GetType()
        bb = f.BoundingBox()
        if t == GeomAbs_Cylinder:
            c = ad.Cylinder(); ax = c.Axis(); p = ax.Location(); d = ax.Direction()
            print("s%d CYL r=%.3f loc(%.2f,%.2f,%.2f) dir(%.2f,%.2f,%.2f) area %.1f bbox x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]" % (
                i, c.Radius(), p.X(), p.Y(), p.Z(), d.X(), d.Y(), d.Z(), f.Area(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
        elif t == GeomAbs_Sphere:
            c = ad.Sphere(); p = c.Location()
            print("s%d SPH r=%.3f ctr(%.2f,%.2f,%.2f) area %.1f bbox x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]" % (
                i, c.Radius(), p.X(), p.Y(), p.Z(), f.Area(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
        elif t == GeomAbs_Torus:
            c = ad.Torus(); p = c.Location()
            print("s%d TOR R=%.3f r=%.3f ctr(%.2f,%.2f,%.2f) area %.1f" % (i, c.MajorRadius(), c.MinorRadius(), p.X(), p.Y(), p.Z(), f.Area()))
        elif t == GeomAbs_Cone:
            c = ad.Cone(); p = c.Location()
            print("s%d CONE refR=%.3f semi=%.3f loc(%.2f,%.2f,%.2f) area %.1f" % (i, c.RefRadius(), c.SemiAngle(), p.X(), p.Y(), p.Z(), f.Area()))

print("\n-- planar faces (area > 20) --")
for i, s in enumerate(solids):
    for f in s.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() == GeomAbs_Plane and f.Area() > 20:
            n = f.normalAt(); bb = f.BoundingBox()
            print("s%d PLANE n(%.2f,%.2f,%.2f) area %.1f bbox x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]" % (
                i, n.x, n.y, n.z, f.Area(), bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
