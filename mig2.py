import re

def gpkg_to_postgis(datasource):
    """
    Заменяет gpkg-источник на PostGIS-источник
    """
    # Паттерн для поиска gpkg источника
    pattern = r'\.\./data/s57\.gpkg\|geometrytype=(?P<geom_type>[^|]+)\|layername=(?P<layer_name>[^|&]+)'
    
    def replace_func(match):
        geom_type = match.group('geom_type')
        layer_name = match.group('layer_name')
        
        # Преобразуем имя слоя в нижний регистр для таблицы
        table_name = layer_name.lower()
        
        # Формируем PostGIS строку с &quot;
        postgis_source = f"dbname='qutical' host=127.0.0.1 port=5432 authcfg=5262s07 key='ogc_fid' srid=4326 type={geom_type} checkPrimaryKeyUnicity='1' table=&quot;public&quot;.&quot;{table_name}&quot; (_ogr_geometry_)"
        
        return postgis_source
    
    result = re.sub(pattern, replace_func, datasource, flags=re.IGNORECASE)
    return result

# Читаем файл
with open('projects/S57v1.qgs', 'r', encoding='utf-8') as file:
    content = file.read()

# Находим и заменяем все вхождения datasource с .gpkg
datasource_pattern = r'(<datasource>)(.*?\.gpkg\|.*?)(</datasource>)'
def replace_datasource(match):
    full_match = match.group(0)
    opening_tag = match.group(1)
    datasource_content = match.group(2)
    closing_tag = match.group(3)
    
    # Обрабатываем только если в строке есть .gpkg
    if '.gpkg|' in datasource_content.lower():
        new_content = gpkg_to_postgis(datasource_content)
        return opening_tag + new_content + closing_tag
    else:
        return full_match

# Заменяем datasource
content = re.sub(datasource_pattern, replace_datasource, content, flags=re.DOTALL | re.IGNORECASE)

# Также обрабатываем атрибут source в layer-tree-layer
source_attr_pattern = r'(source=")(.*?\.gpkg\|.*?)"'
def replace_source_attr(match):
    full_match = match.group(0)
    opening = match.group(1)
    source_content = match.group(2)
    
    if '.gpkg|' in source_content.lower():
        new_content = gpkg_to_postgis(source_content)
        return opening + new_content + '"'
    else:
        return full_match

# Заменяем source атрибуты
content = re.sub(source_attr_pattern, replace_source_attr, content, flags=re.IGNORECASE)

# Записываем измененный файл обратно
with open('projects/S57v1.qgs', 'w', encoding='utf-8') as file:
    file.write(content)

print("Файл projects/S57v1.qgs успешно обновлен.")