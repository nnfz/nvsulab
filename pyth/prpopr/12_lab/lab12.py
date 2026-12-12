import os
import webbrowser
import folium


class GeoTourismObject:
    def __init__(self, name: str, obj_type: str, elevation: int,
                 lat: float, lon: float, snow_months: int = 6):
        self.name = name
        self.obj_type = obj_type
        self.elevation = elevation
        self.lat = lat
        self.lon = lon
        self.__base_accessibility = 1.0 if obj_type == 'Вершина' else 1.5
        self.__average_snow_months = snow_months

    def __repr__(self):
        return f'[{self.obj_type}] "{self.name}" ({self.elevation} м)'

    def calculate_slope_index(self):
        return round((self.elevation * self.__base_accessibility) / 100
                     * self.__average_snow_months, 2)


print('[1/4] Запуск ГИС-препроцессора. Валидация входных данных рельефа ХМАО...')

raw_field_data = [
    {'name': 'г. Народная (Приполярный Урал)', 'type': 'Вершина',
     'elevation': 1895, 'lat': 65.0347, 'lon': 60.1133, 'snow_months': 7},
    {'name': 'г. Неройка (Приполярный Урал)', 'type': 'Вершина',
     'elevation': 1645, 'lat': 64.5667, 'lon': 59.5492, 'snow_months': 7},
    {'name': 'ГЛК "Хвойный урман" (Ханты-Мансийск)', 'type': 'ГЛК',
     'elevation': 110, 'lat': 60.9922, 'lon': 69.0011, 'snow_months': 5},
    {'name': 'ГЛК "Каменный мыс" (Сургут)', 'type': 'ГЛК',
     'elevation': 60, 'lat': 61.1689, 'lon': 73.4772, 'snow_months': 6},
    {'name': 'База отдыха "Сказка" (Нефтеюганск)', 'type': 'База отдыха',
     'elevation': 45, 'lat': 61.1214, 'lon': 72.5812, 'snow_months': 6},
    {'name': 'Этно-стойбище (Нягань)', 'type': 'Этно-туризм',
     'elevation': 50, 'lat': 62.1400, 'lon': 65.4122, 'snow_months': 6},
    {'name': 'Гора Люлин-Вор (Северный Сосьвинский край)', 'type': 'Вершина',
     'elevation': 310, 'lat': 61.9841, 'lon': 61.2215, 'snow_months': 6},

    {'name': 'Эко-парк "Самаровский чугас" (тест)', 'type': 'Эко-туризм',
     'elevation': 95, 'lat': 'шестьдесят один градус', 'lon': 69.0300},
    {'name': 'Смотровая площадка "Обь-Иртыш" (тест)', 'type': 'Смотровая площадка',
     'elevation': None, 'lat': 61.0300, 'lon': 69.0900},

    {'name': 'База отдыха "Окуневские зори" (г.о. Урай)', 'type': 'База отдыха',
     'elevation': 60, 'lat': 60.1211, 'lon': 64.6310, 'snow_months': 6},
]

validated_database = []
for index, raw_obj in enumerate(raw_field_data, 1):
    try:
        if raw_obj['lat'] is None or raw_obj['lon'] is None:
            raise ValueError('Пропущены географические координаты GPS.')
        for coord in ('lat', 'lon'):
            if not isinstance(raw_obj[coord], (int, float)):
                raise TypeError(f'Координата {coord} должна быть числом, '
                                f'получен тип: "{type(raw_obj[coord]).__name__}".')
        if not isinstance(raw_obj['elevation'], (int, float)):
            raise TypeError(f'Высота должна быть числом, получен тип: '
                            f'"{type(raw_obj["elevation"]).__name__}".')
        clean_object = GeoTourismObject(
            name=raw_obj['name'], obj_type=raw_obj['type'],
            elevation=raw_obj['elevation'], lat=raw_obj['lat'],
            lon=raw_obj['lon'], snow_months=raw_obj.get('snow_months', 6)
        )
    except TypeError as type_err:
        print(f'  ❌ Запись №{index} "{raw_obj["name"]}" ОТКЛОНЕНА. Ошибка типа: {type_err}')
    except ValueError as val_err:
        print(f'  ❌ Запись №{index} "{raw_obj["name"]}" ОТКЛОНЕНА. Логическая ошибка: {val_err}')
    else:
        validated_database.append(clean_object)

print(f'\n[2/4] Очистка завершена. Допущено объектов: '
      f'{len(validated_database)} из {len(raw_field_data)}.')
print('      Ранжирование объектов ХМАО по крутизне склонов (List Comprehension + Lambda)...')

expressed_relief = [obj for obj in validated_database if obj.elevation >= 50]
sorted_by_slope = sorted(expressed_relief, key=lambda x: x.calculate_slope_index(), reverse=True)

print('-' * 85)
print(f'{"№":<3} | {"Наименование туристического объекта":<45} | {"Высота":<8} | Индекс уклона')
print('-' * 85)
for pos, item in enumerate(sorted_by_slope, 1):
    print(f'{pos:<3} | {item.name:<45} | {item.elevation:<6} м | {item.calculate_slope_index():<12}')
print('-' * 85)

print('\n[3/4] Математическое моделирование потенциала и генерация ГИС-слоев...')

mountain_center = {'lat': 64.8000, 'lon': 59.8333}
INFRASTRUCTURE_TYPES = ('ГЛК', 'База отдыха')


def calculate_potential(obj, height_max, distance_max, use_bonus):
    distance = ((obj.lat - mountain_center['lat']) ** 2 +
                (obj.lon - mountain_center['lon']) ** 2) ** 0.5
    height_score = min((obj.elevation / 1500) * height_max, height_max)
    distance_score = max(distance_max - (distance * 5), 0)
    score = height_score + distance_score
    if use_bonus and obj.obj_type in INFRASTRUCTURE_TYPES:
        score += 20
    else:
        score += 0
    return round(min(score, 100), 1)


def marker_color(score):
    return 'purple' if score > 70 else ('blue' if score > 30 else 'green')


old_scores = {o.name: calculate_potential(o, 60, 40, False) for o in sorted_by_slope}
new_scores = {o.name: calculate_potential(o, 30, 70, False) for o in sorted_by_slope}
final_scores = {o.name: calculate_potential(o, 30, 70, True) for o in sorted_by_slope}

old_rank = sorted(sorted_by_slope, key=lambda x: old_scores[x.name], reverse=True)
new_rank = sorted(sorted_by_slope, key=lambda x: new_scores[x.name], reverse=True)
final_rank = sorted(sorted_by_slope, key=lambda x: final_scores[x.name], reverse=True)

print('-' * 110)
print(f'{"Объект":<45} | {"60/40":>12} | {"30/70":>12} | {"30/70 + бонус":>18}')
print('-' * 110)
for o in final_rank:
    def cell(scores, rank):
        s = scores[o.name]
        return f'{s:>5} ({rank.index(o) + 1}) {marker_color(s)[0].upper()}'
    print(f'{o.name:<45} | {cell(old_scores, old_rank):>12} | '
          f'{cell(new_scores, new_rank):>12} | {cell(final_scores, final_rank):>18}')
print('-' * 110)
print('  В скобках — место в рейтинге; P/B/G — цвет маркера (purple/blue/green).')

map_khmao = folium.Map(location=[62.0, 66.0], zoom_start=5, tiles=None)
folium.TileLayer('CartoDB positron', name='CartoDB Positron').add_to(map_khmao)
folium.TileLayer('OpenStreetMap', name='OpenStreetMap').add_to(map_khmao)

for obj in final_rank:
    score = final_scores[obj.name]
    bonus_note = '<br>+20 за инфраструктуру' if obj.obj_type in INFRASTRUCTURE_TYPES else ''
    html_popup = (f'<b>{obj.name}</b><br>Тип: {obj.obj_type}<br>Высота: {obj.elevation} м'
                  f'<br>Индекс уклона: {obj.calculate_slope_index()}'
                  f'<br>Потенциал: {score} / 100{bonus_note}')
    folium.Marker(
        location=[obj.lat, obj.lon],
        popup=folium.Popup(html_popup, max_width=260),
        icon=folium.Icon(color=marker_color(score)),
        tooltip=obj.name
    ).add_to(map_khmao)

folium.LayerControl().add_to(map_khmao)

print('\n[4/4] Экспорт геоинформационной модели в веб-формат...')
output_file = 'khmao_relief_potential.html'
map_khmao.save(output_file)

if os.path.exists(output_file):
    print('🌍 Интерактивная карта ХМАО-Югры сохранена:', os.path.abspath(output_file))
    if hasattr(os, 'startfile'):
        os.startfile(output_file)
    else:
        webbrowser.open('file://' + os.path.abspath(output_file))
