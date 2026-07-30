import os
from PIL import Image, ImageDraw, ImageFont

def generate_png_icon(filepath, size, text="F"):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    img = Image.new('RGBA', (size, size), color=(30, 58, 138, 255))
    draw = ImageDraw.Draw(img)
    
    # Inner border
    draw.rectangle([4, 4, size-4, size-4], outline=(59, 130, 246, 255), width=int(max(1, size/32)))
    
    # Draw simple logo shape
    margin = size // 4
    draw.rectangle([margin, margin, size - margin, margin + (size // 8)], fill=(255, 255, 255, 255))
    draw.rectangle([margin, margin, margin + (size // 8), size - margin], fill=(255, 255, 255, 255))
    draw.rectangle([margin, size // 2 - (size // 16), margin + (size // 2), size // 2 + (size // 16)], fill=(255, 255, 255, 255))
    
    img.save(filepath, 'PNG')

def generate_default_avatar(filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    size = 200
    img = Image.new('RGBA', (size, size), color=(226, 232, 240, 255))
    draw = ImageDraw.Draw(img)
    
    # Circle head
    draw.ellipse([70, 40, 130, 100], fill=(100, 116, 139, 255))
    # Shoulder body
    draw.ellipse([30, 110, 170, 220], fill=(100, 116, 139, 255))
    
    img.save(filepath, 'PNG')

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    icon_sizes = [72, 96, 128, 144, 152, 192, 384, 512]
    
    for sz in icon_sizes:
        generate_png_icon(os.path.join(base_dir, 'static', 'icons', f'icon-{sz}x{sz}.png'), sz)
    
    generate_default_avatar(os.path.join(base_dir, 'static', 'images', 'default-avatar.png'))
    print("Generated all PWA icons and default avatar successfully.")
