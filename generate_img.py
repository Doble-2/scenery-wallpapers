from PIL import Image
img = Image.new('RGB', (100, 100), color = 'red')
img.save('/home/doble2/Escritorio/Personal/scenery-wallpapers/test_source/test.png')
print("Image created")
