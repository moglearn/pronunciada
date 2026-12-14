from render import *

vertical='--feed' in sys.argv
if vertical:from feed import frame
fps=60
def exposed(i):
    t=i/fps;b=t/BEAT
    if (any(a<b<z for a,z in [(0.23,1.75),(9.37,10.99),(12.03,13.62),(17.6,20.74),(25.79,28.31),(39.47,40.88),(45.35,47.22),(drop_letter-.2,drop_letter+.23),(answer-.016,answer+.42),(102.32,103.46),(105.58,107.61)])):
        # Symmetric shutter avoids moving the impact a frame off the beat.
        out=frame(t-.22/fps)
        for j in range(1,4):
            cv2.addWeighted(out,j/(j+1),frame(t+(.44*j/3-.22)/fps),1/(j+1),0,out)
        return out
    return frame(t)
def build():
    start=time.time()
    out=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1080x1350' if vertical else '1920x1080','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-tune','animation','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-g','180','-force_key_frames','9.166667,17.683333','-an','build/vertical.mp4' if vertical else 'build/picture.mp4'],stdin=subprocess.PIPE)
    for i in range(60*fps):
        out.stdin.write(exposed(i))
        if i%300==0:print(i,round(time.time()-start,1),flush=True)
    out.stdin.close()
    assert out.wait()==0
    print('done',time.time()-start)
if __name__=='__main__':build()
