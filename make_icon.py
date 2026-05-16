from PIL import Image, ImageDraw, ImageFont

# 256x256 boyutunda siyah/koyu gri arka planlı bir resim oluştur
img = Image.new('RGBA', (256, 256), color=(25, 25, 25, 255))
draw = ImageDraw.Draw(img)

# Daha açık gri ve kalın bir dış çerçeve çiz
draw.rounded_rectangle((10, 10, 246, 246), radius=40, outline=(100, 100, 100, 255), width=8)

# --- "KS" Metnini Ekleme ---
try:
    # Windows'un standart kalın Arial fontunu kullan
    font = ImageFont.truetype("arialbd.ttf", 90) 
except IOError:
    font = ImageFont.load_default()

text = "KS"
# Metni tam ortaya hizalamak için konum hesaplama
text_bbox = draw.textbbox((0, 0), text, font=font)
text_width = text_bbox[2] - text_bbox[0]
text_height = text_bbox[3] - text_bbox[1]

x = (256 - text_width) / 2
y = (256 - text_height) / 2 - 20 # Biraz yukarı alıyoruz

draw.text((x, y), text, fill=(210, 210, 210, 255), font=font)

# --- "v1.0" Yazısını Ekleme ---
try:
    font_small = ImageFont.truetype("arial.ttf", 25)
except IOError:
    font_small = ImageFont.load_default()

draw.text((150, 190), "v1.0", fill=(120, 120, 120, 255), font=font_small)

# İkon olarak kaydet
img.save("icon.ico", format="ICO", sizes=[(256, 256)])
print("KS v1.0 ikonun (icon.ico) başarıyla oluşturuldu!")