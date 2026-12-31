"""mv.py out.mp4 [ID...]: joins finished shots in story order into one silent H.264 film, 24 fps"""
import sys,os,glob,subprocess,shutil; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
import post,cv2; from shutil import which
out=sys.argv[1]; ids=sys.argv[2:] or post.ORDER; F=[f for i in ids for f in sorted(glob.glob(f'frames/{i}/[0-9]*.png')) if not f.endswith('.tmp.png')]
ff=which('ffmpeg')
if not ff: import imageio_ffmpeg; ff=imageio_ffmpeg.get_ffmpeg_exe()
p=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x804','-r','24','-i','-','-an','-c:v','libx264','-preset','slow','-crf',os.environ.get('CRF','17'),'-tune','grain','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart',out],stdin=subprocess.PIPE)
for f in F: p.stdin.write(cv2.imread(f).tobytes())
p.stdin.close(); p.wait(); print(out,len(F),'frames',round(len(F)/24,2),'s',round(os.path.getsize(out)/1e6,1),'MB')
