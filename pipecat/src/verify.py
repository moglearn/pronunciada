"""Check the exported MP4 against both the soundtrack and the recorded pipeline."""
from cues import *
import subprocess as sp, hashlib
from scipy.signal import correlate
from PIL import Image
p='Pronunciada-Pipecat.mp4'
meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_format',p]))
v,a=meta['streams']
assert v['codec_name']=='h264' and (v['width'],v['height'])==(1920,1080)
assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
assert int(v['nb_frames'])==LENGTH*FPS and v['avg_frame_rate']=='60/1'
assert float(a['duration'])==float(v['duration'])==LENGTH
contents=Path(p).read_bytes()
assert contents.index(b'moov')<contents.index(b'mdat') and len(contents)<10_000_000
print('MP4',len(contents),v['nb_frames'],a['duration'],hashlib.sha256(contents).hexdigest())
assert take['input_frames']==172 and take['results']==1
pcm=sf.read('capture/learner-in.wav',dtype='int16')[0]
assert hashlib.sha256(pcm.tobytes()).hexdigest()==take['forwarded_sha256']==take['input_sha256']
assert values==['0.87','0.96','0.97','0.64','0.96','0.93','0.79','0.11']
assert probs==['0.83','0.25','0.35','0.56']
print('Scores and downstream audio hash verified')
dec=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',p,'-vn','-ac','1','-f','f32le','-']),np.float32)
src,sr=sf.read('build/mix.wav',dtype='float32')
for t,d in [(start+.02,3.45),(start+speech+.8,1.73),(start+respond+.01,2.55),(when('compareTutor'),.45),(when('compareLearner'),.46)]:
    j=round(t*sr); n=round(d*sr)
    s=src[j:j+n].mean(axis=1)
    lag=correlate(dec[j-1000:j+n+1000],s,mode='valid',method='fft').argmax()-1000
    r=np.corrcoef(dec[j:j+n],s)[0,1]
    print('Voice',round(t,3),'lag',lag,'correlation',round(r,5))
    assert r>.992 and abs(lag)<2
# Confirm every section of the on-screen narrative occurs in the right order.
t=[when(k) for k in ('prompt','reference','trailing','cut','waiting','finding','feedback','tip',
                     'focus','compareTutor','compareLearner','Score')]
assert all(b>a for a,b in zip(t,t[1:]))
assert 0<result-end<.5 and 1.55 < respond-result < 1.68
assert when('tip')+1.5<review<accept<when('focus')
assert take['played_seconds'] < take['prompt_seconds']
assert abs(cut-take['played_seconds']) < .03
assert last['text']=='float' and 'L in “float”' in line_text('finding')
assert line_text('focus').endswith('Needs practice')
assert all(' '.join(str(q).split()) in Path('tutor.py').read_text() for q in code)
assert code[-1] == 'pipeline = Pipeline([vad, scorer, tutor, speaker])'
assert code[4] == 'scorer.set_reference(sentence)'
print('Verified source, timing, word and phoneme labels')
frames=[1.82,4.28,6.62,8.23,11.84,14.84,18.31,20.71,22.75,24.35,27.63,29.43,30.88,34.42,39.94]
select='+'.join(f'eq(n\\,{round(FPS*t)})' for t in frames)
sp.run(['ffmpeg','-v','error','-xerror','-y','-threads','2','-i',p,'-filter_threads','1','-vf',f'select={select},scale=430:242,tile=3x5:padding=2:color=gray','-frames:v','1','-q:v','2','build/proof.jpg'],check=True)
print('All checks passed.')
