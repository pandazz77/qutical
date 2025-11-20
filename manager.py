import os
from enum import Enum

DATADIR = "data"

class Type(Enum):
    POINT:str = "points"
    LINE:str = "lines"
    POLYGON:str = "polygons"

WHERE_CONDS = {
    "points":"OGR_GEOMETRY='POINT' or OGR_GEOMETRY='MULTIPOINT'",
    "lines":"OGR_GEOMETRY=’LINESTRING’ or OGR_GEOMETRY=’MULTILINESTRING'",
    "polygons":"OGR_GEOMETRY=’POLYGON’ or OGR_GEOMETRY=’MULTIPOLYGON'"
}

def convert_type(s57path:str,type:Type):
    cond = WHERE_CONDS[type.value]
    dest = f"{DATADIR}/{type.value}"
    cmd = f"ogr2ogr -skipfailures -where \"{cond}\" {dest} {s57path}"
    os.system(cmd)

def convert(s57path:str):
    for type in (Type.POINT,Type.LINE,Type.POLYGON):
        convert_type(s57path,type)

def convert_folder(s57folder:str):
    basecells = list(filter(lambda s: s.endswith(".000"),os.listdir(s57folder)))
    count = len(basecells)-1
    for i, basecell in enumerate(basecells):
        fullpath = os .path.join(s57folder,basecell)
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