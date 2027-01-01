"""final.py out.mp4 MBIT: the whole film in story order, silent H.264, two passes at a fixed rate"""
import sys,os,glob,subprocess; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
import post,cv2
out,br=sys.argv[1],sys.argv[2]; F=[f for i in post.ORDER for f in sorted(glob.glob(f'frames/{i}/[0-9]*.png')) if '.tmp' not in f]
tmp='out/lossless.mkv'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x804','-r','24','-i','-','-an','-c:v','libx264','-preset','ultrafast','-crf','6','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv',tmp],stdin=subprocess.PIPE)
for f in F: p.stdin.write(cv2.imread(f).tobytes())
p.stdin.close(); p.wait()
for n in(1,2): subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',tmp,'-an','-c:v','libx264','-preset','slow','-b:v',br+'M','-maxrate','24M','-bufsize','36M','-pass',str(n),'-passlogfile','out/pass','-tune','grain','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']+(['-f','null','/dev/null'] if n==1 else ['-movflags','+faststart',out]))
print(out,len(F),'frames',round(len(F)/24,2),'s',round(os.path.getsize(out)/1e6,1),'MB')
