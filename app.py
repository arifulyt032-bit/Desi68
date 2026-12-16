import os
import cloudinary
import cloudinary.uploader
import cloudinary.api
from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)

# Key Name: Arifulislam
cloudinary.config(
    cloud_name="ylwwnnwz",
    api_key="712516282792516",
    api_secret="gnvvFl0iHA5whaSKJDrrnh33iWA",
    secure=True
)

SITE_NAME = "Desi68"
ADMIN_PIN = "Arifulmirza"
KEY_NAME = "Arifulislam"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="bn">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ site_name }} - ভিডিও হাব</title>
  <style>
    body {
      font-family: system-ui, sans-serif;
      background: #0b1120;
      color: #f8fafc;
      margin: 0;
      padding: 20px;
    }
    .wrap {
      max-width: 820px;
      margin: 0 auto;
    }
    .card {
      background: #111827;
      padding: 20px;
      border-radius: 14px;
      margin-bottom: 20px;
      border: 1px solid rgba(255,255,255,0.08);
    }
    h1, h2 {
      margin-top: 0;
    }
    .brand {
      color: #38bdf8;
    }
    .meta {
      font-size: 13px;
      color: #94a3b8;
      margin-bottom: 12px;
    }
    .search-box {
      width: 100%;
      padding: 11px 14px;
      border-radius: 10px;
      border: 1px solid #334155;
      background: #0f172a;
      color: #fff;
      font-size: 15px;
      box-sizing: border-box;
      margin-bottom: 16px;
    }
    input[type="file"] {
      display: block;
      margin: 14px 0;
      color: #cbd5e1;
    }
    button {
      background: #38bdf8;
      color: #082f49;
      border: none;
      padding: 10px 18px;
      border-radius: 8px;
      font-weight: 700;
      cursor: pointer;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 16px;
    }
    .video-box {
      background: #111827;
      padding: 14px;
      border-radius: 14px;
      border: 1px solid rgba(255,255,255,0.08);
    }
    video {
      width: 100%;
      border-radius: 10px;
      margin-top: 10px;
      background: #000;
    }
    .empty {
      color: #94a3b8;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1><span class="brand">{{ site_name }}</span></h1>
      <div class="meta">Key: {{ key_name }} | Cloud: ylwwnnwz</div>
      <p>ভিডিও আপলোড করলে তা সরাসরি ক্লাউডে সেভ হবে—ফোনের স্টোরেজ খরচ হবে না।</p>
            <form method="POST" action="/upload" enctype="multipart/form-data">
                <input type="password" name="admin_pin" placeholder="অ্যাডমিন পিন দিন" required />
                <input type="file" name="video" accept="video/*" required />
                <button type="submit">ক্লাউডে আপলোড করুন</button>
            </form>

    </div>

    <input type="text" id="searchInput" class="search-box" placeholder="ভিডিও সার্চ করুন..." onkeyup="filterVideos()" />

    <h2>{{ site_name }} ভিডিওসমূহ</h2>
    {% if videos %}
      <div class="grid" id="videoGrid">
        {% for vid in videos %}
          <div class="video-box" data-title="{{ vid.public_id|lower }}">
            <strong>{{ vid.public_id }}</strong>
            <video controls preload="metadata">
              <source src="{{ vid.secure_url }}" type="video/mp4" />
              আপনার ব্রাউজার ভিডিও প্লে সাপোর্ট করছে না।
            </video>
          </div>
        {% endfor %}
      </div>
    {% else %}
      <p class="empty">ক্লাউডে এখনো কোনো ভিডিও নেই।</p>
    {% endif %}
  </div>

  <script>
    function filterVideos() {
      const q = document.getElementById("searchInput").value.toLowerCase();
      const cards = document.querySelectorAll("#videoGrid .video-box");
      cards.forEach(card => {
        const title = card.getAttribute("data-title") || "";
        card.style.display = title.includes(q) ? "" : "none";
      });
    }
  </script>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    try:
        result = cloudinary.api.resources(
            resource_type="video",
            type="upload",
            prefix="desi68/",
            max_results=30
        )
        videos = result.get("resources", [])
    except Exception:
        videos = []
    return render_template_string(HTML_TEMPLATE, videos=videos, site_name=SITE_NAME, key_name=KEY_NAME)

@app.route("/upload", methods=["POST"])
def upload_video():
    entered_pin = request.form.get("admin_pin", "")
    if entered_pin != ADMIN_PIN:
        return "শুধুমাত্র অ্যাডমিন ভিডিও আপলোড করতে পারবে।", 403    
    if "video" not in request.files:
        return redirect(url_for("index"))
    file = request.files["video"]
    if file.filename == "":
        return redirect(url_for("index"))
    base_name = os.path.splitext(os.path.basename(file.filename))[0]
    temp_path = "/tmp/upload_" + os.path.basename(file.filename)
    try:
        file.save(temp_path)
        cloudinary.uploader.upload_large(
            temp_path,
            resource_type="video",
            folder="desi68",
            public_id=base_name
        )
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

