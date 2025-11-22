import os
os.environ['OGR_SQLITE_JOURNAL'] = 'OFF' # speedup for append mode

from osgeo import gdal, ogr


DATADIR = "data"

def _init():
    gpkg_path = f"{DATADIR}/s57.gpkg"
    if os.path.exists(gpkg_path):
        return
    driver = ogr.GetDriverByName('GPKG')
    ds = driver.CreateDataSource(gpkg_path)
    layer = ds.CreateLayer('encs', geom_type=ogr.wkbNone)

    name_field = ogr.FieldDefn('name', ogr.OFTString)
    name_field.SetWidth(64)
    layer.CreateField(name_field)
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

    path = sys.argv[1]
    if os.path.isdir(path):
        print("converting entire folder")
        convert_folder(path)
    else:
        print("converting file")
        convert(path)