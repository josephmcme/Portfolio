from PIL import Image
import os

# ===== CONFIG =====
WIDTH = 128
HEIGHT = 128
EXTENSIONS = (".jpg", ".jpeg", ".png")
OUTPUT_FILE = "images.h"
# ==================

def sanitize_var_name(filename):
    name = os.path.splitext(filename)[0]
    name = name.replace(" ", "_").replace("-", "_")
    if name[0].isdigit():
        name = "_" + name
    return name.lower()

image_files = [
    f for f in os.listdir(".")
    if f.lower().endswith(EXTENSIONS)
]

if not image_files:
    print("No images found.")
    exit()

with open(OUTPUT_FILE, "w") as f:
    f.write("#pragma once\n\n")
    f.write("#include <stdint.h>\n\n")
    f.write(f"#define IMG_WIDTH {WIDTH}\n")
    f.write(f"#define IMG_HEIGHT {HEIGHT}\n\n")

    enum_names = []
    array_names = []

    for file in image_files:
        var_name = sanitize_var_name(file)
        enum_name = f"IMG_{var_name.upper()}"

        enum_names.append(enum_name)
        array_names.append(var_name)

        print(f"Processing {file}")

        img = Image.open(file).convert("RGB")
        img = img.resize((WIDTH, HEIGHT), Image.BILINEAR)

        f.write(f"const uint16_t {var_name}[{WIDTH}*{HEIGHT}] = {{\n")

        for i, (r, g, b) in enumerate(img.getdata()):
            r5 = (r >> 3) & 0x1F
            g6 = (g >> 2) & 0x3F
            b5 = (b >> 3) & 0x1F
            rgb565 = (r5 << 11) | (g6 << 5) | b5

            f.write(f"0x{rgb565:04X}, ")

            if (i + 1) % 8 == 0:
                f.write("\n")

        f.write("\n};\n\n")

    # Generate enum
    f.write("typedef enum {\n")
    for name in enum_names:
        f.write(f"    {name},\n")
    f.write("    IMG_COUNT\n")
    f.write("} ImageIndex;\n\n")

    # Generate image pointer table
    f.write("static const uint16_t* images[] = {\n")
    for name in array_names:
        f.write(f"    {name},\n")
    f.write("};\n")

print(f"\nGenerated combined header: {OUTPUT_FILE}")
