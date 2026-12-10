from engine import *
from scenes import *
cv = Canvas(bg=SKY_TOP)
sky(cv); stars(cv, 1.2); moon(cv, 980, 140, 62)
skyline(cv, 0, 600); skyline(cv, 1, 630); skyline(cv, 2, 660)
searchlight(cv, 300, 610, 0.35); searchlight(cv, 300, 610, -0.25)
rooftop(cv, 560)
rain(cv, 0.35)
comic_text(cv, (640, 220), "POW!", 120, angle=-8)
bubble(cv, 120, 90, 360, 120, "Я — Чёрный Плащ, герой, которого город зовёт!", 26, tail=(430, 300))
vignette(cv)
cv.finish().save('test_bg.png')
