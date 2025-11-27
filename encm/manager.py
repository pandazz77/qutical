import os
os.environ['OGR_SQLITE_JOURNAL'] = 'OFF' # speedup for append mode

from osgeo import gdal, ogr
import sqlite3
from pathlib import Path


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
        gpkg_ds = None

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

    def remove(self,enc:int|str):
        if type(enc) is int:
            enc_id = enc
        else:
            enc_id =  self.charts[enc]["id"]
            

        driver: ogr.Driver = ogr.GetDriverByName("GPKG")
        ds: ogr.DataSource = driver.Open(str(self.gpkg_path),gdal.OF_UPDATE)

        layers_to_update = []
        for i in range(ds.GetLayerCount()):
            lyr: ogr.Layer = ds.GetLayerByIndex(i)
            lyr_name = lyr.GetName()
            lyr_defn: ogr.FeatureDefn = lyr.GetLayerDefn()
            if lyr_defn.GetFieldIndex('enc_id') != -1:
                layers_to_update.append(lyr_name)

        for layer_name in layers_to_update:
            sql = f"DELETE FROM \"{layer_name}\" WHERE enc_id = {enc_id}"
            try:
                ds.ExecuteSQL(sql)
                print(f"Deleted from layer: {layer_name}")
            except Exception as e:
                print(layer_name,enc_id,e)

        ds.ExecuteSQL(f"DELETE FROM 'encs' WHERE fid = {enc_id}")
        
        ds = None

    @property
    def charts(self):
        conn = sqlite3.connect(str(self.gpkg_path))
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM 'encs'")
        rows = cursor.fetchall()
        conn.close()

        result = {}
        for row in rows:
            enc_id = row[0]
            name = row[1]
            result[name] = {
                "id":enc_id
            }

        return result

if __name__ == "__main__":
    import sys

    current_dir = Path(os.path.dirname(os.path.abspath(__file__)))

    encm = ENCManager(current_dir / ".." / "data")

    def add_folder(s57folder:str):
        basecells = list(filter(lambda s: s.endswith(".000"),os.listdir(s57folder)))
        count = len(basecells)-1
        for i, basecell in enumerate(basecells):
            fullpath = os.path.join(s57folder,basecell)
            encm.add(fullpath)
            print(f"Processed {i} / {count}")

    if len(sys.argv) == 1:
        print(encm.charts)
        exit()

    arg = sys.argv[1]
    
    try:
        enc_id = int(arg)
        encm.remove(enc_id)
        exit()
    except ValueError:
        pass

    if os.path.isdir(arg):
        print("converting entire folder")
        add_folder(arg)
    else:
        print("converting file")
        encm.add(arg)