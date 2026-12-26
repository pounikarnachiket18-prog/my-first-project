"""writes ../timeline.json from the shot table so assembly needs no Blender"""
import json, film; json.dump({'fps': film.OF, 'rain': film.RAIN, 'shots': [[k, v[0]] for k, v in film.SH.items()]}, open(film.HERE + '/../timeline.json', 'w')); print(film.DUR)
