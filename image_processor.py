from PIL import Image, ImageDraw, ImageFont

# Create canvas
img = Image.new("RGB", (800, 600), "white")
draw = ImageDraw.Draw(img)

# Basic usage - default font
draw.text((300, 650), "Hello", fill="black")

# Better - load a TTF font with size control
font = ImageFont.load_default()
draw.text((300, 650), "Hello", fill="black", font=font)

img.save("output.png")
img.show()
