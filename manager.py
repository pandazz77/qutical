from osgeo import gdal
import os

DATADIR = "data"

def convert(s57path:str):
    driver: gdal.Driver = gdal.GetDriverByName("S57")
    if driver is None:
        print("S57 driver not available!")
        return
    gdal.VectorTranslate(
        f"{DATADIR}/s57.gpkg",
        s57path,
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

    path = sys.argv[1]
    if os.path.isdir(path):
        print("converting entire folder")
        convert_folder(path)
    else:
        print("converting file")
        convert(path)