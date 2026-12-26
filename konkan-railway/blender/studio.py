"""Render settings and camera shared by every shot."""
import bpy, math, os
from mathutils import Vector
def setup(sc, w=720, spp=4, threads=0):
    c = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.clip_end = 12000; c.clip_start = .15
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = w * 16 // 9; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 20
    if threads: r.threads_mode = 'FIXED'; r.threads = threads
    y = sc.cycles; y.samples = spp; y.use_adaptive_sampling = False; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = 'FAST'; y.denoising_quality = 'BALANCED'
    y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transmission_bounces = 2; y.transparent_max_bounces = 12; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 3; y.sample_clamp_direct = 12; y.pixel_filter_type = 'BLACKMAN_HARRIS'; y.filter_width = 1.5
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .54; return co
def aim(co, P, T, F): co.location = P; co.rotation_euler = (Vector(T) - Vector(P)).to_track_quat('-Z', 'Y').to_euler(); co.data.angle = math.radians(F)
