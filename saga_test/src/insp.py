import bpy
p='dl/human/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
with bpy.data.libraries.load(p) as (a,b):
    print('OBJ',a.objects); print('COL',a.collections)
    b.objects=[o for o in a.objects if 'emale' in o or 'ead' in o or 'and' in o]
for o in b.objects:
    if o and o.type=='MESH': print(o.name,len(o.data.vertices),[m.type for m in o.modifiers],tuple(round(x,2) for x in o.dimensions), [m.name for m in o.data.materials if m])
