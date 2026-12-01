from PIL import Image
import urllib.request
p3=r"E:\6_harness\car-edc\hw\_probe\siq_p3.png"
im=Image.open(p3)
# tight side view (left of right view)
im.crop((960,1380,1250,2000)).resize((290*4,620*4), Image.LANCZOS).save(r"E:\6_harness\car-edc\hw\_probe\siq_side_zoom.png")
im.crop((1230,1380,1600,2000)).resize((370*3,620*3), Image.LANCZOS).save(r"E:\6_harness\car-edc\hw\_probe\siq_axisview_zoom.png")
# product photo
u="https://alimg.szlcsc.com/upload/public/product/middle/20230107/2F192DFCB0F58E41119C48C16EAA8647.jpg"
try:
    urllib.request.urlretrieve(u, r"E:\6_harness\car-edc\hw\_probe\siq_photo.jpg")
    print("photo ok")
except Exception as e:
    print("photo fail", e)