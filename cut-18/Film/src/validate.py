"""Check timing, final output dimensions, audio and the small GitHub encode."""
import json,subprocess,sys
from pathlib import Path
from timecode import daily, rivals, results, ahead, losses, english
assert len(results)==163 and ahead==153 and losses==0
assert [(x['text'],format(x['prob'],'.2f')) for x in english]==[
    ('It','0.87'),('was','0.97'),('a','0.97'),('beautiful','0.63'),
    ('day','0.96'),('for','0.93'),('a','0.78'),('float','0.09')]
assert sum(w for _,w,_ in rivals)==119
assert sum(d for _,_,d in rivals)==44
assert len(rivals)==6 and len(daily)==26
assert sum(r['downloads'] for r in daily)==11377
clips=json.loads(Path('assets/clip_scores.json').read_text())['clips']
assert [[(w['text'],format(w['prob'],'.2f')) for w in clips[f]['output']['words']] for f in ('es','ja','ko')]==[
    [('Los','0.98'),('luchadores','0.98')],[('その','1.00'),('ため','0.76')],[('하지만','1.00'),('여전히','0.85')]]
def test(kind):
    feed=kind=='LinkedIn'
    stem='Pronunciada' if kind=='master' else 'Pronunciada-'+kind
    p=Path('../Premiere/'+stem+'.mp4')
    cmd=['ffprobe','-v','error','-of','json','-show_streams','-show_format',str(p)]
    meta=json.loads(subprocess.check_output(cmd))
    assert abs(float(meta['format']['duration'])-60)<.001
    v,a=meta['streams']
    assert v['r_frame_rate']=='60/1' and v['nb_frames']=='3600'
    assert v['codec_name']=='h264' and a['codec_name']=='aac'
    assert a['sample_rate']=='48000' and a['channels']==2
    assert float(v['duration'])==float(a['duration'])==60
    assert (v['width'],v['height'])==((1080,1350) if feed else (1920,1080))
    assert 'CC BY 4.0' in meta['format']['tags']['comment']
    data=p.read_bytes()
    assert data.index(b'moov')<data.index(b'mdat')
    print(p.name,v['width'],v['height'],v['nb_frames'],v['duration'],a['duration'],p.stat().st_size,flush=True)
    if kind=='GitHub':assert p.stat().st_size<10000000
    seconds=[1.17,3.11,6.16,8.26,9.99,12.11,15.75,16.88,19.08,20.94,23.38,24.01,25.13,25.63,26.3,27.17,28.53,30.58,33.99,37.93,40.28,41.34,42.52,44.73,49.65,53.67,58.94]
    expr='+'.join('eq(n\\,%s)'%round(s*60) for s in seconds)
    nx=6 if feed else 4
    ny=(len(seconds)+nx-1)//nx
    path='build/proof-'+kind+'.jpg'
    subprocess.run(['ffmpeg','-y','-v','error','-xerror','-threads','2','-i',str(p),'-filter_threads','1','-vf',f'select={expr},scale={216 if feed else 332}:-2,tile={nx}x{ny}','-frames:v','1','-q:v','2',path],check=True)
    report=subprocess.run(['ffmpeg','-v','info','-nostats','-i',str(p),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=subprocess.PIPE,check=True)
    print([s.strip() for s in report.stderr.decode().split('Summary:')[-1].splitlines() if 'I:' in s or 'Peak:' in s])
for kind in sys.argv[1:] or ['master','GitHub','LinkedIn']:test(kind)
