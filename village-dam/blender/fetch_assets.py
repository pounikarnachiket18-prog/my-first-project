import json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as T
A=sys.argv[1]
def get(u,p):
    os.makedirs(os.path.dirname(p),exist_ok=True)
    if not os.path.exists(p): subprocess.run(['curl','-sf','--retry','3','-o',p,u])
def files(i): return json.loads(subprocess.check_output(['curl','-s','https://api.polyhaven.com/files/'+i]))
def tex(i):
    f=files(i)
    for k,s in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
        if k in f: get(f[k]['2k']['jpg']['url'],f'{A}/tex/{i}_{s}.jpg')
        else: print('missing',i,k,list(f))
def mod(i):
    g=files(i)['gltf']['1k']['gltf']; d=f'{A}/mod/{i}'
    get(g['url'],f'{d}/{i}.gltf')
    for k,v in g['include'].items():
        assert '..' not in k; get(v['url'],f'{d}/{k}')
def hdr(i): get(files(i)['hdri']['4k']['exr']['url'],f'{A}/hdr/{i}.exr')
J=[(tex,x) for x in '''ganges_river_pebbles mossy_rock cliff_side leafy_grass grass_ground forest_ground_04 red_laterite_soil_stones clay_roof_tiles_02 clay_roof_tiles_03 worn_rock_natural_01 concrete_wall_003 concrete_wall_006 brown_mud_rocks_01 bark_brown_02 palm_bark white_plaster_rough_01 yellow_plaster brown_planks_05 aerial_grass_rock aerial_rocks_02 lichen_rock coral_stone_wall brown_mud_dry stone_block_wall'''.split()]
J+=[(mod,x) for x in '''boulder_01 namaqualand_boulder_02 namaqualand_boulder_03 namaqualand_boulder_04 namaqualand_boulder_05 namaqualand_boulder_06 rock_07 rock_09 rock_moss_set_01 rock_moss_set_02 shrub_01 shrub_02 shrub_03 shrub_04 fern_02 grass_medium_01 grass_medium_02 weed_plant_02 stone_01 rock_face_01 rock_face_02 moon_rock_01 coast_land_rocks_02 brass_pot_01'''.split()]
J+=[(hdr,x) for x in 'kloofendal_48d_partly_cloudy_puresky qwantani_dusk_1_puresky qwantani_sunset_puresky'.split()]
def run(j):
    try: j[0](j[1])
    except Exception as e: print(j[1],repr(e)[:100])
with T(12) as p: list(p.map(run,J))
