from feed import frame, BEAT
from PIL import Image
ts=[2,6,9,16,23,30,35.6,38.9,43.5,45.78,46.3,48.58,52.77,57.93,62.8,65.8,71.7,75.4,79.1,83.9,87.75,92.9,101.1,110]
out=Image.new('RGB',(252*6,315*4))
for i,t in enumerate(ts):
 im=Image.fromarray(frame(t*BEAT))
 out.paste(im.resize((252,315),Image.Resampling.LANCZOS),(i%6*252,i//6*315))
out.save('build/feedgrid.jpg',quality=96)
