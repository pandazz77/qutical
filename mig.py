import re

def reorder_gpkg_datasource(datasource):
    """
    Меняет местами layername и geometrytype в строке datasource для .gpkg
    Пример: ../data/s57.gpkg|layername=OBSTRN|geometrytype=Point
    На: ../data/s57.gpkg|geometrytype=Point|layername=OBSTRN
    """
    # Регулярное выражение для поиска части после .gpkg|
    pattern = r'(\.\./data/s57\.gpkg\|)(.*)'
    
    def replace_func(match):
        prefix = match.group(1)
        params_part = match.group(2)
        
        # Разбиваем параметры
        params = params_part.split('|')
        
        layername_part = None
        geometrytype_part = None
        other_parts = []
        
        for param in params:
            if param.lower().startswith('layername='):
                layername_part = param
            elif param.lower().startswith('geometrytype='):
                geometrytype_part = param
            else:
                other_parts.append(param)
        
        # Собираем в нужном порядке: сначала geometrytype, потом layername, затем остальные
        reordered_parts = []
        if geometrytype_part:
            reordered_parts.append(geometrytype_part)
        if layername_part:
            reordered_parts.append(layername_part)
        reordered_parts.extend(other_parts)
        
        return prefix + '|'.join(reordered_parts)
    
    # Заменяем все вхождения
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
        reordered_content = reorder_gpkg_datasource(datasource_content)
        return opening_tag + reordered_content + closing_tag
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
        reordered_content = reorder_gpkg_datasource(source_content)
        return opening + reordered_content + '"'
    else:
        return full_match

# Заменяем source атрибуты
content = re.sub(source_attr_pattern, replace_source_attr, content, flags=re.IGNORECASE)

# Записываем измененный файл обратно
with open('projects/S57v1.qgs', 'w', encoding='utf-8') as file:
    file.write(content)

print("Файл projects/S57v1.qgs успешно обновлен.")