import glob, os
from remove_bg_replace_bg import process  # import the process function

bg = "backgrounds/beach.jpg"
os.makedirs("output", exist_ok=True)

for fg_path in glob.glob("input/*.*"):
    name = os.path.splitext(os.path.basename(fg_path))[0]
    out = os.path.join("output", f"{name}_on_beach.png")
    process(fg_path, bg, out, add_shadow=True)
