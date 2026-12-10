from engine import *
from characters import draw_batman, draw_duck
cv = Canvas(w=520, h=520, bg=(150,190,230))
draw_batman(cv, 260, 480, s=1.15, facing=-1, cape_amp=0.0)
cv.finish().save('test_bat.png')
cv2 = Canvas(w=520, h=520, bg=(150,190,230))
draw_duck(cv2, 260, 480, s=1.15, facing=1)
cv2.finish().save('test_duck.png')
