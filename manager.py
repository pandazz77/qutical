import os
import csv

OGR_S57_OPTIONS = (
    "LNAM_REFS=OFF"
)
os.environ['OGR_SQLITE_JOURNAL'] = 'OFF' # speedup for append mode
os.environ['OGR_S57_OPTIONS'] = ",".join(OGR_S57_OPTIONS)

from osgeo import gdal, ogr
from dataclasses import dataclass


S57_ALL_ATTRS = (
    "GRUP",
    "OBJL",
    "RVER",
    "AGEN",
    "FIDN",
    "FIDS"
)

S57_LNAM_ATTRS = (
    "LNAM",
    "LNAM_REFS",
    "FFPT_RIND"
)


@dataclass
class S57obj:
    Code: str
    ObjectClass: str
    Acronym: str
    Attribute_A: str
    Attribute_B: str
    Attribute_C: str
    Class: str
    Primitives: str

    @staticmethod
    def _attrs(raw_attrs:str) -> list[str]:
        if not raw_attrs: return []
        raw_attrs = raw_attrs.removesuffix(";")
        return raw_attrs.split(";")

    @property
    def a_attrs(self) -> list[str]:
        return self._attrs(self.Attribute_A)

    @property
    def b_attrs(self) -> list[str]:
        return self._attrs(self.Attribute_B)

    @property
    def c_attrs(self) -> list[str]:
        return self._attrs(self.Attribute_C)
    

def getS57Objs() -> list[S57obj]:
    with open("s57objectclasses.csv","r") as csvfile:
        reader = csv.DictReader(csvfile)
        S57objs:list[S57obj] = []

        for row in reader:
            S57objs.append(S57obj(**row))

        return S57objs

DATADIR = "data"

def _init():
    gpkg_path = f"{DATADIR}/s57.gpkg"
    if os.path.exists(gpkg_path):
        return
    driver: gdal.Driver = ogr.GetDriverByName('GPKG')
    ds: gdal.Dataset = driver.CreateDataSource(gpkg_path)
    layer: ogr.Layer = ds.CreateLayer('encs', geom_type=ogr.wkbNone)

    name_field = ogr.FieldDefn('name', ogr.OFTString)
    name_field.SetWidth(64)
    layer.CreateField(name_field)

    S57objs = getS57Objs()
    for obj in S57objs:
        if obj.Acronym.startswith("$"):
            continue
        print("Creating",obj.Acronym)
        layer: ogr.Layer = ds.CreateLayer(obj.Acronym)
        
        for attr in (*S57_ALL_ATTRS,*obj.a_attrs,*obj.b_attrs,*obj.c_attrs):
            field = ogr.FieldDefn(attr,ogr.OFTString)
            layer.CreateField(field)
        

    ds = None

def convert(s57path:str):
    gpkg_path = f"{DATADIR}/s57.gpkg"
    gpkg_ds: gdal.Dataset = gdal.OpenEx(gpkg_path,gdal.OF_UPDATE)
   
    layer: ogr.Layer = gpkg_ds.GetLayerByName('encs')
    feature = ogr.Feature(layer.GetLayerDefn())
    feature.SetField('name', os.path.basename(s57path))
    layer.CreateFeature(feature)
    enc_id = feature.GetFID()  # fid is ENC ID
    ds = None

    src_ds: gdal.Dataset = gdal.OpenEx(s57path)
    layer_names: list[str] = [layer.GetName() for layer in src_ds]

    # create vrt
    vrt_content = '<OGRVRTDataSource>\n'
    for layer_name in layer_names:
        vrt_content += f'''    <OGRVRTLayer name="{layer_name}">
            <SrcDataSource>{s57path}</SrcDataSource>
            <SrcSQL>SELECT *, {enc_id} AS enc_id FROM {layer_name}</SrcSQL>
        </OGRVRTLayer>\n'''
    vrt_content += '</OGRVRTDataSource>\n'

    vrt_path = '/vsimem/temp_s57_with_enc_id.vrt'
    gdal.FileFromMemBuffer(vrt_path, vrt_content.encode('utf-8'))

    gdal.VectorTranslate(
        f"{DATADIR}/s57.gpkg",
        vrt_path,
        format="GPKG",
        accessMode='append',
    )

def convert_folder(s57folder:str):
    basecells = list(filter(lambda s: s.endswith(".000"),os.listdir(s57folder)))
    count = len(basecells)-1
    for i, basecell in enumerate(basecells):
        fullpath = os.path.join(s57folder,basecell)
        convert(fullpath)
        print(f"Processed {i} / {count}")

if __name__ == "__main__":
    import sys

    _init()

    if len(sys.argv) == 1:
        exit(0)
    path = sys.argv[1]
    if os.path.isdir(path):
        print("converting entire folder")
        convert_folder(path)
    else:
        print("converting file")
        convert(path)