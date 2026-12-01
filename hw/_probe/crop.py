from PIL import Image
p=r"E:\6_harness\car-edc\hw\_probe\siq_p3.png"
im=Image.open(p)
print(im.size)
# lower half right side views (SIQ-02FVS3 side/section)
box=(880,1300,1653,2100)
im.crop(box).resize(((box[2]-box[0])*2,(box[3]-box[1])*2), Image.LANCZOS).save(r"E:\6_harness\car-edc\hw\_probe\siq_crop_side.png")
# lower left (front + bottom views)
box2=(150,1300,980,2150)
im.crop(box2).resize(((box2[2]-box2[0])*2,(box2[3]-box2[1])*2), Image.LANCZOS).save(r"E:\6_harness\car-edc\hw\_probe\siq_crop_front.png")
print("ok")