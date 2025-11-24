import os
os.environ['OGR_SQLITE_JOURNAL'] = 'OFF' # speedup for append mode

from osgeo import gdal, ogr


DATADIR = "data"
POSTGIS_DSN = "PG:host=127.0.0.1 port=5432 dbname=qutical user=qutical password=12345678"

def _init():
    # Connect to PostgreSQL to initialize schema
    conn = gdal.OpenEx(POSTGIS_DSN, gdal.OF_VECTOR | gdal.OF_UPDATE)
    if conn is None:
        raise Exception("Could not connect to database")
    
    # Enable PostGIS extension if not already enabled
    conn.ExecuteSQL("CREATE EXTENSION IF NOT EXISTS postgis;")
    
    # Check if encs table exists
    layer = conn.GetLayer('encs')
    if layer is None:
        # Create encs table
        layer = conn.CreateLayer('encs', geom_type=ogr.wkbNone)
        name_field = ogr.FieldDefn('name', ogr.OFTString)
        name_field.SetWidth(64)
        layer.CreateField(name_field)
    
    conn = None

def convert(s57path: str):
    # Connect to PostGIS
    pg_ds = gdal.OpenEx(POSTGIS_DSN, gdal.OF_VECTOR | gdal.OF_UPDATE)
    
    # Insert ENC record and get ID
    enc_layer = pg_ds.GetLayerByName('encs')
    feature = ogr.Feature(enc_layer.GetLayerDefn())
    feature.SetField('name', os.path.basename(s57path))
    enc_layer.CreateFeature(feature)
    enc_id = feature.GetFID()  # fid is ENC ID
    pg_ds = None
    
    # Get source layers
    src_ds: gdal.Dataset = gdal.OpenEx(s57path)
    layer_names: list[str] = [layer.GetName() for layer in src_ds]
    
    # Create VRT with enc_id
    vrt_content = '<OGRVRTDataSource>\n'
    for layer_name in layer_names:
        vrt_content += f'''    <OGRVRTLayer name="{layer_name}">
            <SrcDataSource>{s57path}</SrcDataSource>
            <SrcSQL>SELECT *, {enc_id} AS enc_id FROM {layer_name}</SrcSQL>
        </OGRVRTLayer>\n'''
    vrt_content += '</OGRVRTDataSource>\n'

    vrt_path = '/vsimem/temp_s57_with_enc_id.vrt'
    gdal.FileFromMemBuffer(vrt_path, vrt_content.encode('utf-8'))
    
    # Convert to PostGIS
    gdal.VectorTranslate(
        POSTGIS_DSN,
        vrt_path,
        format="PostgreSQL",
        accessMode='append',
    )

def convert_folder(s57folder: str):
    basecells = list(filter(lambda s: s.endswith(".000"), os.listdir(s57folder)))
    count = len(basecells) - 1
    for i, basecell in enumerate(basecells):
        fullpath = os.path.join(s57folder, basecell)
        convert(fullpath)
        print(f"Processed {i} / {count}")

if __name__ == "__main__":
    import sys

    _init()

    path = sys.argv[1]
    if os.path.isdir(path):
        print("converting entire folder")
        convert_folder(path)
    else:
        print("converting file")
        convert(path)