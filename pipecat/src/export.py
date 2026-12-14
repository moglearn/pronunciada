"""Render the 40-second picture. Use mix.py and finish.sh for audio and mux."""
from film import *
import subprocess
from pathlib import Path
from time import monotonic
def render():
    Path('build').mkdir(exist_ok=True)
    params=['ffmpeg','-v','error','-y','-f','rawvideo','-s','1920x1080','-pix_fmt','rgba','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709,format=yuv420p','-an','-c:v','libx264','-crf','15.5','-preset','veryfast','-tune','animation','-threads','2','-g','180','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','build/picture.mp4']
    enc=subprocess.Popen(params,stdin=subprocess.PIPE)
    begin=monotonic()
    for j in range(int(FPS*LENGTH)):
        sec=j/FPS
        b=sec/BEAT
        a=frame(sec)
        if intro_end+.013 < sec < intro_end+.35:
            # Symmetric motion blur on the terminal opening.
            for i,delta in enumerate([-.28,.28],2):
                cv2.addWeighted(a,1-1/i,frame(sec+delta/FPS),1/i,0,a)
        enc.stdin.write(memoryview(a))
        if j%300==0:print('frame',j,round(monotonic()-begin,1),flush=True)
    enc.stdin.close()
    assert enc.wait()==0
    print('complete',round(monotonic()-begin,1))
if __name__=='__main__':render()
