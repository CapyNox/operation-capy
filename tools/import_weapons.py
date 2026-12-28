"""Import all weapons into Unreal: textures, materials, skeletal and static meshes, animations.

Run in the editor: Tools > Execute Python Script. Each weapon has a folder with FBX files,
BC/N/ORM textures and a JSON file that lists its animations and their lengths.
Set ARSENAL_ONLY="AKM,M4" to import only some weapons.
"""
import unreal
import os
import json
SRC = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
DST = '/Game/Arsenal_v2'
only = os.environ.get('ARSENAL_ONLY', '').split(',') if os.environ.get('ARSENAL_ONLY') else None
tools = unreal.AssetToolsHelpers.get_asset_tools()
lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')
P = unreal.MaterialProperty
S = unreal.MaterialSamplerType


def run(files, dest, options=None):
    ts = []
    for f in files:
        t = unreal.AssetImportTask()
        t.filename = SRC + '/' + f
        t.destination_path = dest
        t.automated = True
        t.replace_existing = True
        t.save = False
        if options:
            t.options = options
        ts.append(t)
    tools.import_asset_tasks(ts)


def ui(kind):
    o = unreal.FbxImportUI()
    o.automated_import_should_detect_type = False
    o.import_materials = False
    o.import_textures = False
    o.create_physics_asset = kind == 'SK'
    o.import_as_skeletal = kind != 'SM'
    o.import_mesh = kind != 'A'
    o.import_animations = kind == 'A'
    o.mesh_type_to_import = {
        'SK': unreal.FBXImportType.FBXIT_SKELETAL_MESH,
        'SM': unreal.FBXImportType.FBXIT_STATIC_MESH,
        'A': unreal.FBXImportType.FBXIT_ANIMATION}[kind]
    return o


def new_mat(name):
    path = DST + '/Materials/' + name
    if lib.does_asset_exist(path):
        m = lib.load_asset(path)
        mel.delete_all_material_expressions(m)
        return m
    return tools.create_asset(name, DST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())


def usage(m): getattr(
    mel,
    'set_base_material_usage',
    mel.set_material_usage)(
        m,
    unreal.MaterialUsage.MATUSAGE_SKELETAL_MESH)


def master(tex):
    m = new_mat('M_Weapon_Master')
    usage(m)

    def par(name, st, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -900, y)
        e.set_editor_property('parameter_name', name)
        e.set_editor_property('texture', tex[name])
        e.set_editor_property('sampler_type', st)
        return e

    def sc(name, v, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -900, y)
        e.set_editor_property('parameter_name', name)
        e.set_editor_property('default_value', v)
        return e

    def mul(a, ao, b, y):
        e = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, y)
        mel.connect_material_expressions(a, ao, e, 'A')
        mel.connect_material_expressions(b, '', e, 'B')
        return e
    bc = par('BaseColor', S.SAMPLERTYPE_COLOR, 0)
    n = par('Normal', S.SAMPLERTYPE_NORMAL, 300)
    orm = par('ORM', S.SAMPLERTYPE_MASKS, 600)
    ok = [
        mel.connect_material_property(
            mul(
                bc, 'RGB', sc(
                    'Brightness', 1.0, -150), 0), '', P.MP_BASE_COLOR), mel.connect_material_property(
            n, 'RGB', P.MP_NORMAL), mel.connect_material_property(
                        mul(
                            orm, 'G', sc(
                                'RoughnessScale', 1.0, 900), 600), '', P.MP_ROUGHNESS), mel.connect_material_property(
                                    orm, 'R', P.MP_AMBIENT_OCCLUSION), mel.connect_material_property(
                                        orm, 'B', P.MP_METALLIC)]
    if not all(ok):
        unreal.log_error('ARSENAL master material not connected %s' % ok)
    mel.recompile_material(m)
    lib.save_loaded_asset(m, False)
    return m


def glass():
    m = new_mat('M_WeaponGlass')
    usage(m)
    m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('translucency_lighting_mode',
                          unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    for cls, v, prop, y in ((unreal.MaterialExpressionConstant3Vector, unreal.LinearColor(.02, .015, .05, 1), P.MP_BASE_COLOR, 0), (unreal.MaterialExpressionConstant, .22,
                            P.MP_OPACITY, 150), (unreal.MaterialExpressionConstant, .04, P.MP_ROUGHNESS, 250), (unreal.MaterialExpressionConstant, 1.0, P.MP_SPECULAR, 350)):
        e = mel.create_material_expression(m, cls, -400, y)
        e.set_editor_property('constant' if cls is unreal.MaterialExpressionConstant3Vector else 'r', v)
        mel.connect_material_property(e, '', prop)
    mel.recompile_material(m)
    lib.save_loaded_asset(m, False)
    return m


names = sorted(
    d for d in os.listdir(SRC) if os.path.isfile(
        '%s/%s/%s.json' %
        (SRC, d, d)) and (
            not only or d in only))
M = None
G = glass()
for n in names:
    D = DST + '/' + n
    J = json.load(open('%s/%s/%s.json' % (SRC, n, n)))
    tex = {}
    run(['%s/T_%s_%s.png' % (n, n, k) for k in ('BC', 'N', 'ORM')], D + '/Textures')
    for k, par in (('BC', 'BaseColor'), ('N', 'Normal'), ('ORM', 'ORM')):
        a = lib.load_asset('%s/Textures/T_%s_%s' % (D, n, k))
        if k != 'BC':
            a.set_editor_property('srgb', False)
            a.set_editor_property(
                'compression_settings',
                unreal.TextureCompressionSettings.TC_NORMALMAP if k == 'N' else unreal.TextureCompressionSettings.TC_MASKS)
        a.set_editor_property('lod_group',
                              {'BC': unreal.TextureGroup.TEXTUREGROUP_WEAPON,
                               'N': unreal.TextureGroup.TEXTUREGROUP_WEAPON_NORMAL_MAP,
                               'ORM': unreal.TextureGroup.TEXTUREGROUP_WEAPON_SPECULAR}[k])
        lib.save_loaded_asset(a, False)
        tex[par] = a
    if M is None:
        M = lib.load_asset(DST +
                           '/Materials/M_Weapon_Master') if lib.does_asset_exist(DST +
                                                                                 '/Materials/M_Weapon_Master') else master(tex)
    mp = D + '/MI_' + n
    mi = lib.load_asset(mp) if lib.does_asset_exist(mp) else tools.create_asset(
        'MI_' + n, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi, M)
    for k, a in tex.items():
        mel.set_material_instance_texture_parameter_value(mi, k, a)
    mel.update_material_instance(mi)
    lib.save_loaded_asset(mi, False)
    def pick(slot): return G if 'Glass' in str(slot) else mi
    o = ui('SK')
    d = o.skeletal_mesh_import_data
    d.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    d.set_editor_property('use_t0_as_ref_pose', False)
    run(['%s/SK_%s.fbx' % (n, n)], D, o)
    sk = lib.load_asset('%s/SK_%s' % (D, n))
    arr = sk.get_editor_property('materials')
    for i in range(len(arr)):   # array elements are returned as copies, so write the element back
        s = arr[i]
        s.set_editor_property('material_interface', pick(s.get_editor_property('material_slot_name')))
        arr[i] = s
    sk.set_editor_property('materials', arr)
    unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).regenerate_lod(sk, 4)
    lib.save_loaded_asset(sk, False)
    o = ui('SM')
    o.static_mesh_import_data.set_editor_property('combine_meshes', True)
    o.static_mesh_import_data.set_editor_property(
        'normal_import_method',
        unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    run(['%s/SM_%s.fbx' % (n, n)], D, o)
    sm = lib.load_asset('%s/SM_%s' % (D, n))
    for i, s in enumerate(sm.get_editor_property('static_materials')):
        sm.set_material(i, pick(s.get_editor_property('material_slot_name')))
    try:
        ns = sm.get_editor_property('nanite_settings')
        ns.enabled = len(sm.get_editor_property('static_materials')) == 1
        ns.set_editor_property('fallback_target', unreal.NaniteFallbackTarget.PERCENT_TRIANGLES)
        ns.set_editor_property('fallback_percent_triangles', 1.0)
        sm.set_editor_property('nanite_settings', ns)
    except Exception as e:
        unreal.log_warning('Nanite: %s' % e)
    lib.save_loaded_asset(sm, False)
    o = ui('A')
    o.skeleton = sk.get_editor_property('skeleton')
    o.anim_sequence_import_data.set_editor_property('import_bone_tracks', True)
    o.anim_sequence_import_data.set_editor_property(
        'animation_length', unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    run(['%s/A_%s_%s.fbx' % (n, n, k) for k in J['anims']], D + '/Anims', o)
    bad = [('material', str(s.get_editor_property('material_slot_name')), None)
           for s in sk.get_editor_property('materials') if not s.get_editor_property('material_interface')]
    for k, L in J['anims'].items():
        a = lib.load_asset('%s/Anims/A_%s_%s' % (D, n, k))
        if not a or abs(a.get_play_length() - L) > .02:
            bad.append((k, a.get_play_length() if a else None, L))
    lib.save_directory(D)
    b = sk.get_bounds()
    tri = unreal.EditorStaticMeshLibrary.get_number_verts(
        sm, 0) if hasattr(unreal, 'EditorStaticMeshLibrary') else -1
    unreal.log_warning(
        'ARSENAL %s: %d animations, errors=%s, SM_vertices=%d, materials=%d, center=(%.1f %.1f %.1f) extent=(%.1f %.1f %.1f)' %
        (n, len(
            J['anims']), bad, tri, len(arr), b.origin.x, b.origin.y, b.origin.z, b.box_extent.x, b.box_extent.y, b.box_extent.z))
lib.save_directory(DST)
unreal.log_warning('ARSENAL done: %d weapons' % len(names))
