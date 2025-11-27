import os
os.environ['OGR_SQLITE_JOURNAL'] = 'OFF' # speedup for append mode

from osgeo import gdal, ogr
from pathlib import Path


DATADIR = "data"

class ENCManager:
    def __init__(self,datadir="data"):
        self.datadir: Path = Path(datadir)
        self.gpkg_path: Path = self.datadir / "s57.gpkg"
        self._init_db()

    def _init_db(self):
        if os.path.exists(self.gpkg_path):
            return
        driver = ogr.GetDriverByName('GPKG')
        ds = driver.CreateDataSource(str(self.gpkg_path))
        layer = ds.CreateLayer('encs', geom_type=ogr.wkbNone)

        name_field = ogr.FieldDefn('name', ogr.OFTString)
        name_field.SetWidth(64)
        layer.CreateField(name_field)
        ds = None

    def add(self,s57path:str):
        gpkg_ds: gdal.Dataset = gdal.OpenEx(str(self.gpkg_path),gdal.OF_UPDATE)
    
        layer: ogr.Layer = gpkg_ds.GetLayerByName('encs')
        feature = ogr.Feature(layer.GetLayerDefn())
        feature.SetField('name', os.path.basename(s57path))
        layer.CreateFeature(feature)
        enc_id = feature.GetFID()  # fid is ENC ID
        ds = None

        src_ds: ogr.DataSource = ogr.Open(s57path)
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
            str(self.gpkg_path),
            vrt_path,
            format="GPKG",
            accessMode='append',
        )


if __name__ == "__main__":
    import sys

    encm = ENCManager()

    def add_folder(s57folder:str):
        basecells = list(filter(lambda s: s.endswith(".000"),os.listdir(s57folder)))
        count = len(basecells)-1
        for i, basecell in enumerate(basecells):
            fullpath = os.path.join(s57folder,basecell)
            encm.add(fullpath)
            print(f"Processed {i} / {count}")

    path = sys.argv[1]
    if os.path.isdir(path):
        print("converting entire folder")
        add_folder(path)
    else:
        print("converting file")
        encm.add(path)