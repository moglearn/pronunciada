"""Interactive version of the Pipecat repeat-after-me demo. Run python tutor.py."""
import argparse
import asyncio
from collections import deque
import json
import os
import sys
import time

import numpy as np
import soundfile as sf
from loguru import logger
from scipy.signal import resample_poly

logger.remove()  # Keep the Pipecat import banner out of the terminal transcript.
import demo

BLUE, RED, FAINT, BASE = '34', '31', '90', '0'
USE_COLOR = sys.stdout.isatty() and 'NO_COLOR' not in os.environ
BLOCKS = '▁▂▃▄▅▆▇█'


def color(s, style):
    return f'\033[{style}m{s}\033[0m' if USE_COLOR else s


def bars(samples, n):
    levels = np.array([np.sqrt(np.mean(u**2)) for u in np.array_split(samples,n)])
    scale = max(np.percentile(levels, 97), 1e-8)
    return ''.join(BLOCKS[min(7, round(7 * (v / scale)**.7))] for v in levels)


class Output:
    """Mix the two sides without letting the audio driver pace the pipeline."""
    def __init__(self, silent=False):
        self.channels = [deque(), deque()]
        self.device = None
        if silent:
            return
        import miniaudio as ma
        self.device = ma.PlaybackDevice(nchannels=1, sample_rate=24000, buffersize_msec=70)
        self.stream = self.generate()
        next(self.stream)
        self.device.start(self.stream)

    def generate(self):
        n = yield b''
        offsets = [0, 0]
        while True:
            out = np.zeros(n, np.int32)
            for i, q in enumerate(self.channels):
                j = 0
                while q and j < n:
                    part = q[0][offsets[i]:offsets[i]+n-j]
                    out[j:j+len(part)] += part
                    j += len(part)
                    offsets[i] += len(part)
                    if offsets[i] == len(q[0]):
                        q.popleft()
                        offsets[i] = 0
            n = yield np.clip(out, -32768, 32767).astype('<i2').tobytes()

    def add(self, data, channel=0):
        if self.device:
            self.channels[channel].append(np.frombuffer(data, dtype='<i2'))

    def close(self):
        if self.device:
            self.device.close()


class Session:
    """Only the scorer result and the bot's real interruption advance the transcript."""
    def __init__(self, output):
        self.out = output
        self.lines = []
        self.zero = None
        self.pcm = demo.load('learner', demo.IN_RATE)
        x = np.frombuffer(self.pcm, np.int16).astype(float)
        self.input_audio = np.clip(resample_poly(x,3,2)*1.28,-32768,32767).astype('<i2').tobytes()
        self.waveform = bars(x[round(.65*demo.IN_RATE):round(2.57*demo.IN_RATE)],32)
        self.speaking = False

    def play(self, data):
        self.out.add(data)

    def emit(self, key, label, message, style=BASE, newline=True):
        self.lines.append(dict(t=round(time.perf_counter()-self.zero,5),
                               key=key, label=label, text=message))
        if key == 'learner' and sys.stdout.isatty():
            return
        print(color(label.ljust(11), FAINT if label != 'Learner' else BLUE)
              +color(message,style), end='\n' if newline else '', flush=True)

    def signal(self, name, ts):
        loop = asyncio.get_running_loop()
        if name == 'prompt':
            self.zero = ts
            self.emit('prompt','Tutor','Repeat after me.')
            loop.call_later(1.18, self.emit,'reference','',demo.TARGET+'.')
            loop.call_later(3.32, self.emit,'trailing','','Whenever you',BASE,False)
        elif name == 'input':
            self.out.add(self.input_audio,1)
        elif name == 'InterruptionFrame':
            self.lines.append(dict(t=round(ts-self.zero,5),key='cut',label='',text='—  [interrupted]'))
            print('—  '+color('[interrupted]',BLUE))
            self.emit('learner','Learner',self.waveform,BLUE,False)
            # On an interactive terminal, each level appears as its audio reaches the bot.
            if sys.stdout.isatty():
                self.speaking=True
                self.meter(4)
        elif name == 'VADUserStoppedSpeakingFrame':
            self.speaking=False
            print()
            self.emit('waiting','','Scoring…',FAINT,False)
        elif name == 'reply':
            if sys.stdout.isatty():
                print('\r\033[K',end='')
            else:
                print()
            self.emit('feedback','Tutor','Try “float” again.')
            loop.call_later(1.105,self.emit,'tip','','Keep the L, like in “fly.”')

    def meter(self,n):
        if not self.speaking:
            return
        print('\r'+color('Learner'.ljust(11)+self.waveform[:n],BLUE),end='',flush=True)
        if n < len(self.waveform):
            asyncio.get_running_loop().call_later(.059,self.meter,n+1)

    async def review(self, details):
        word = min(details['result']['words'],key=lambda w:w['prob'])
        phones = word['phones']
        worst = min(phones,key=lambda p:p['prob'])
        if sys.stdout.isatty():
            print('\033[2J\033[H',end='')
        self.emit('focus','Word',f"{word['text']}   {word['prob']:.2f}")
        print()
        for role, f, start, end, spelling in [
                ('Tutor','prompt-out',2.535,2.986,'float'),
                ('Learner','learner-in',word['start']-.022,word['end']+.121,'f_oat')]:
            x,sr = sf.read(demo.BUILD/(f+'.wav'))
            x = x[round(start*sr):round(end*sr)]
            if x.size < 24:
                raise RuntimeError('No word audio found in the recorded turn.')
            y = resample_poly(x,24000,sr)
            y = y * (20000 / max(abs(y).max(),1e-6))
            y[-90:] *= np.linspace(1,0,90)
            await asyncio.sleep(.65)
            self.emit('compare'+role,role,spelling+'   '+bars(x,22),BLUE if role=='Learner' else BASE)
            self.out.add(y.astype('<i2').tobytes())
            await asyncio.sleep(.66)
        print()
        for label,fmt in [('Sound',lambda p: f"/{p['ipa']}/"), ('Score',lambda p:f"{p['prob']:.2f}")]:
            row = [fmt(p).ljust(8) for p in phones]
            self.lines.append(dict(t=round(time.perf_counter()-self.zero,5),key=label,
                                   label=label,text=''.join(row).rstrip()))
            print(color(label.ljust(11),FAINT)+''.join(
                color(item,RED if p is worst else BASE) for item,p in zip(row,phones)))
        print()

async def main(silent):
    ref = input(color('Sentence'.ljust(11), FAINT)).strip().rstrip('.')
    if not ref:
        ref = demo.TARGET
        print(' '*11+ref)
    if ref != demo.TARGET:
        raise SystemExit(f'This recording is paired with “{demo.TARGET}”. Press Enter to use it.')
    try:
        output = Output(silent)
    except Exception as exc:
        print(f'Audio device unavailable ({exc}). Continuing in text mode.',file=sys.stderr)
        output = Output(True)
    session = Session(output)
    try:
        print()
        info = await asyncio.wait_for(demo.main(ref,session),timeout=45)
        review = input('\nReview “float”? [y/N] ').strip().lower()
        if review in ('y','yes'):
            if not sys.stdout.isatty():
                print()
            await session.review(info)
        (demo.BUILD/'terminal.json').write_text(json.dumps(session.lines,ensure_ascii=False,indent=2)+'\n')
    finally:
        output.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--silent',action='store_true',help='Run headlessly without a speaker')
    asyncio.run(main(parser.parse_args().silent))
