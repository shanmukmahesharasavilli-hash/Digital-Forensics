
from PIL import Image, ImageDraw

# Original image
image = Image.new("RGB", (512, 512), "#87CEEB")
draw = ImageDraw.Draw(image)

# Ground
draw.rectangle((0, 350, 512, 512), fill="#477A3B")

# House
draw.rectangle((140, 190, 370, 350), fill="#D9A066")
draw.polygon(
    [(120, 190), (255, 80), (390, 190)],
    fill="#8B4513"
)

# Door and windows
draw.rectangle((225, 260, 285, 350), fill="#654321")
draw.rectangle((165, 220, 210, 265), fill="#ADD8E6")
draw.rectangle((300, 220, 345, 265), fill="#ADD8E6")

image.save("test_images/original.jpg", quality=95)

# Edited image
edited = image.copy()
edited_draw = ImageDraw.Draw(edited)

edited_draw.ellipse(
    (350, 100, 470, 220),
    fill="#FF4500",
    outline="#FFFFFF",
    width=4
)

edited_draw.text((370, 145), "EDITED", fill="white")

edited.save("test_images/edited.jpg", quality=95)

print("Test images created successfully.")
