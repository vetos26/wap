from engine import *
from characters import draw_duck, draw_batman
cv = Canvas(bg=(150,190,230))
cv.poly([(0,560),(1280,560),(1280,720),(0,720)], fill=(96,150,86))
draw_duck(cv, 330, 640, s=1.25, facing=1, wings=((1.1,1.45,1.2),(0.5,0.7,0.6)), eyes="open", cape_phase=0.7)
draw_batman(cv, 940, 650, s=1.35, facing=-1, arms=(0.6, 0.35), cape_amp=0.3)
cv.finish().save('/home/user/wap/animation/test_chars.png')
