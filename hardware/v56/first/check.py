import cadquery as cq
import tempfile, zipfile,hashlib
from pathlib import Path
with zipfile.ZipFile(Path(__file__).with_name('WL056-C-FAI.zip')) as z, tempfile.TemporaryDirectory() as tmp:
    for row in z.read('CHECKSUMS.sha256').decode().splitlines():
        h,name=row.split('  ')
        assert hashlib.sha256(z.read(name)).hexdigest()==h
    for name,expected in [
        ('20_mech/parts/03C_controls.step',[(65,26,16.1),(131.9,26,2.39),(138,26,6.35),(211,26,7.2)]),
        ('20_mech/trial/coupon.step',[(18,18,16.1),(48.9,18,2.39),(55,18,6.35),(92,18,7.2)])]:
        shape=cq.importers.importStep(z.extract(name,tmp)).val()
        assert shape.isValid() and abs(shape.BoundingBox().zlen-2)<1e-5
        measured=[]
        for edge in shape.Edges():
            if edge.geomType()=='CIRCLE' and edge.Center().z>1.99:
                c=edge.arcCenter()
                measured.append(tuple(round(x,3) for x in (c.x,c.y,edge.radius()*2)))
        print(name,sorted(measured))
        assert all(a in measured for a in expected)
        assert len(measured)==(9 if '03C' in name else 4)
