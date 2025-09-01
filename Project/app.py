from flask import Flask, request, send_file, render_template_string
from rembg import remove
from PIL import Image
import io

app = Flask(__name__)
HTML = """
<!doctype html>
<title>BG Replace</title>
<h3>Upload foreground and background images</h3>
<form method=post enctype=multipart/form-data>
  Foreground: <input type=file name=foreground required><br><br>
  Background (optional): <input type=file name=background><br><br>
  <button>Upload & Process</button>
</form>
"""

@app.route("/", methods=["GET","POST"])
def index():
    if request.method == "POST":
        fg_file = request.files['foreground']
        bg_file = request.files.get('background')

        fg = Image.open(fg_file.stream).convert("RGBA")
        fg_nobg = remove(fg)

        if bg_file and bg_file.filename:
            bg = Image.open(bg_file.stream).convert("RGBA")
        else:
            # default: white background same size as subject
            bg = Image.new("RGBA", fg_nobg.size, (255,255,255,255))

        # center subject on background
        bw, bh = bg.size
        fw, fh = fg_nobg.size
        offset = ((bw-fw)//2, (bh-fh)//2)
        bg.paste(fg_nobg, offset, fg_nobg)

        buf = io.BytesIO()
        bg.save(buf, format="PNG")
        buf.seek(0)
        return send_file(buf, mimetype="image/png", download_name="result.png")
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(debug=True)
