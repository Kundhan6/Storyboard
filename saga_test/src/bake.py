from world import *
s=reset(8192,1820,14); M,c=full_city(maxl=40,near=(0,0)); water(M); setfog(zcam=6.)
cam=camera((-150,0,6),(10,0,6),35); d=cam.data; d.type='PANO'
for k in('panorama_type',): 
    try: setattr(d,k,'EQUIRECTANGULAR')
    except Exception as e: d.cycles.panorama_type='EQUIRECTANGULAR'
h=d if hasattr(d,'latitude_min') else d.cycles; h.latitude_min=math.radians(-4); h.latitude_max=math.radians(76); h.longitude_min=-math.pi; h.longitude_max=math.pi
s.cycles.adaptive_threshold=.05; s.cycles.use_auto_tile=True; s.cycles.tile_size=2048
s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='16'; s.render.filepath=ROOT+'/bake/band.exr'; t=time.time(); bpy.ops.render.render(write_still=True); print('BAKED',time.time()-t)
import OpenEXR; f=OpenEXR.File(ROOT+'/bake/band.exr'); a=[v.pixels for k,v in f.channels().items()][0][...,:3]; print(a.shape,a.mean())
H=4096; y0=int((90-76)/180*H); out=np.zeros((H,8192,3),np.float32); n=a.shape[0]; out[y0:y0+n]=a; top=a[:6].mean((0)); 
for i in range(y0): k=(i/y0)**1.0; out[i]=top*k+top.mean(0)*(1-k)
bot=a[-4:].mean(0); out[y0+n:]=bot[None]*.9
OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':out.astype(np.float16)}).write(ROOT+'/bake/pano.exr'); print('DONE')
