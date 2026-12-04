import io
import os
import json
import datetime
from xml.etree import ElementTree as ET
from flask import Flask, render_template, request, send_file, jsonify, Response, redirect
from PIL import Image, ImageDraw

try:
    import pillow_avif
except Exception:
    pass

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    if hasattr(pillow_heif, 'register_avif_opener'):
        pillow_heif.register_avif_opener()
except Exception:
    pass

try:
    import fitz  # PyMuPDF Engine
except Exception:
    pass

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB limit

# ==========================================
# ⚡ HOMEPAGE
# ==========================================
@app.route('/')
def home():
    return render_template('index.html')

# ==========================================
# ⚡ THE 15 MASTER STANDALONE TOOLS
# ==========================================
@app.route('/compress-image')
def compress_route():
    return render_template('compress-image.html')

@app.route('/passport-photo-maker')
def passport_photo_page():
    return render_template('passport-photo-maker.html')

@app.route('/photo-signature-joiner')
def photo_signature_joiner_page():
    return render_template('photo-signature-joiner.html')

@app.route('/add-name-date-on-photo')
def add_name_date_route():
    return render_template('add-name-date-on-photo.html')

@app.route('/crop-image')
def crop_route():
    return render_template('crop-image.html')

@app.route('/resize-image')
def resize_route():
    return render_template('resize-image.html')

@app.route('/convert-image')
def convert_route():
    return render_template('convert-image.html')

@app.route('/image-to-pdf')
def image_to_pdf_alias():
    return render_template('image-to-pdf.html')

@app.route('/crop-pdf')
def crop_pdf_page():
    return render_template('crop-pdf.html')

@app.route('/split-pdf')
def split_pdf_page():
    return render_template('split-pdf.html')

@app.route('/pdf-password')
def pdf_password_page():
    return render_template('pdf-password.html')

@app.route('/qr-code-generator')
def qr_route():
    return render_template('qr-code-generator.html')

@app.route('/add-watermark')
def watermark_route():
    return render_template('add-watermark.html')

@app.route('/rotate-image')
def rotate_route():
    return render_template('rotate-image.html')

@app.route('/favicon-converter')
def favicon_converter_page():
    return render_template('favicon-converter.html')

# ==========================================
# ⚡ ULTRA-SAFE 301 REDIRECTS (SPOKES TO MASTER TOOLS)
# ==========================================
@app.route('/compress-image-to-<int:target_kb>kb')
def redirect_compress_spokes(target_kb):
    return redirect('/compress-image', code=301)

@app.route('/passport-photo-3.5x4.5-cm')
@app.route('/2x2-inch-visa-photo-maker')
@app.route('/passport-photo-4x6-sheet')
def redirect_passport_spokes():
    return redirect('/passport-photo-maker', code=301)

@app.route('/ssc-photo-signature-joiner')
@app.route('/up-police-photo-signature-joiner')
def redirect_photo_sig_spokes():
    return redirect('/photo-signature-joiner', code=301)

@app.route('/ssc-photo-name-and-date-maker')
@app.route('/up-police-photo-name-date-maker')
def redirect_name_date_spokes():
    return redirect('/add-name-date-on-photo', code=301)

@app.route('/crop-image-1-1')
@app.route('/crop-image-16-9')
@app.route('/crop-image-9-16')
def redirect_crop_spokes():
    return redirect('/crop-image', code=301)

@app.route('/resize-image-200x230')
@app.route('/resize-image-140x60')
@app.route('/resize-image-1000x1000')
def redirect_resize_spokes():
    return redirect('/resize-image', code=301)

@app.route('/photo-to-pdf-maker')
@app.route('/jpg-to-pdf-a4')
def redirect_image_to_pdf_spokes():
    return redirect('/image-to-pdf', code=301)

@app.route('/crop-pdf-to-4x6')
@app.route('/trim-pdf-margins')
@app.route('/crop-pdf-top-half')
def redirect_crop_pdf_spokes():
    return redirect('/crop-pdf', code=301)

@app.route('/extract-pages-from-pdf')
@app.route('/separate-pdf-pages')
def redirect_split_pdf_spokes():
    return redirect('/split-pdf', code=301)

@app.route('/protect-pdf')
@app.route('/unlock-pdf')
def redirect_pdf_password_spokes():
    return redirect('/pdf-password', code=301)

# ==========================================
# ⚡ 301 PERMANENT REDIRECTS (LEGACY HUBS & CONVERTERS)
# ==========================================
@app.route('/convert-from-<path:subpath>')
@app.route('/<src>-to-<tgt>')
@app.route('/pdf-converter')
@app.route('/pdf-to-word')
@app.route('/pdf-to-doc')
@app.route('/pdf-to-jpg-300-dpi')
@app.route('/jpeg-to-png')
@app.route('/heic-to-jpg')
@app.route('/jpg-to-<path:subpath>')
def legacy_converter_redirects(**kwargs):
    return redirect('/convert-image', code=301)

@app.route('/youtube-thumbnail-downloader')
@app.route('/yt-thumbnail-downloader')
@app.route('/get-yt-thumb')
@app.route('/meesho-image-generator')
@app.route('/meesho-low-shipping')
@app.route('/download-meesho-extension')
def legacy_general_clean_redirect():
    return redirect('/', code=301)

# ==========================================
# ⚡ DIRECT PERSONAL GMAIL CONTACT ENGINE
# ==========================================
@app.route('/api/submit-suggestion', methods=['POST'])
def submit_suggestion():
    import urllib.request
    try:
        data = request.get_json(silent=True) or request.form
        name = (data.get('name') or 'Anonymous').strip()
        email = (data.get('email') or '').strip()
        topic = (data.get('topic') or 'General Question').strip()
        msg = (data.get('message') or '').strip()

        if not name or not email or not msg:
            return jsonify({'status': 'error', 'message': 'All fields are required.'}), 400

        GOOGLE_SCRIPT_URL = os.environ.get(
            'CONTACT_SCRIPT_URL',
            'https://script.google.com/macros/s/AKfycbw-PJQnxn5bTBTLJsyykh4-veHKM7yl1hazexcXfXvMuIe43w__M0-qoSPuzvHV5pBuzA/exec'
        )

        payload = json.dumps({
            'name': name,
            'email': email,
            'topic': topic,
            'message': msg
        }).encode('utf-8')

        req = urllib.request.Request(
            GOOGLE_SCRIPT_URL,
            data=payload,
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            resp.read()

        print(f"⚡ [CONTACT] From: {name} ({email}) | Topic: {topic} | Message: {msg}")
        return jsonify({'status': 'success', 'message': 'Thank you! Your message has been sent.'}), 200
    except Exception as e:
        print(f"⚠️ [CONTACT ERROR] {str(e)}")
        return jsonify({'status': 'error', 'message': 'Could not send message right now.'}), 500

# ==========================================
# ⚡ AES-256 PDF ENCRYPTION & UNLOCK ENGINE
# ==========================================
@app.route('/api/pdf-password-process', methods=['POST'])
def process_pdf_password():
    try:
        import fitz  # PyMuPDF
        f = request.files.get('file')
        action = request.form.get('action', 'lock')
        password = request.form.get('password', '')

        if not f:
            return jsonify({'error': 'PDF file is required.'}), 400

        raw_name = os.path.splitext(f.filename)[0] or 'document'
        pdf_bytes = f.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        buf = io.BytesIO()

        if action == 'lock':
            if not password:
                doc.close()
                return jsonify({'error': 'Please enter a password to protect the PDF.'}), 400
            doc.save(buf, encryption=fitz.PDF_ENCRYPT_AES_256, user_pw=password, owner_pw=password)
            doc.close()
            buf.seek(0)
            return send_file(buf, mimetype="application/pdf", as_attachment=True, download_name=f"{raw_name}_protected.pdf")
        else:
            if doc.needs_pass:
                rc = doc.authenticate("")
                if rc <= 0:
                    if not password:
                        doc.close()
                        return jsonify({'error': 'This PDF requires a password to open. Please enter the password.'}), 400
                    rc = doc.authenticate(password)
                    if rc <= 0:
                        doc.close()
                        return jsonify({'error': 'Incorrect password! Please verify and enter the correct password.'}), 400
            
            doc.save(buf, encryption=fitz.PDF_ENCRYPT_NONE)
            doc.close()
            buf.seek(0)
            return send_file(buf, mimetype="application/pdf", as_attachment=True, download_name=f"{raw_name}_unlocked.pdf")

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==========================================
# ⚡ COREL-DRAW STYLE PDF-TO-SVG CURVES ENGINE
# ==========================================
def generate_unlocked_corel_svg(page):
    raw_svg = page.get_svg_image(text_as_path=True)
    try:
        ET.register_namespace('', 'http://www.w3.org/2000/svg')
        ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
        
        root = ET.fromstring(raw_svg)
        parent_map = {c: p for p in root.iter() for c in p}
        
        glyphs = {}
        for elem in root.iter():
            elem_id = elem.attrib.get('id')
            if elem_id and elem.tag.endswith('path'):
                glyphs[elem_id] = elem.attrib.get('d', '')

        use_nodes = [e for e in root.iter() if e.tag.endswith('use')]
        for use in use_nodes:
            parent = parent_map.get(use)
            if parent is None:
                continue
                
            href = use.attrib.get('{http://www.w3.org/1999/xlink}href') or use.attrib.get('href') or ''
            gid = href.lstrip('#')
            
            if gid in glyphs:
                d_val = glyphs[gid]
                x = use.attrib.get('x', '0')
                y = use.attrib.get('y', '0')
                xf = use.attrib.get('transform', '')
                
                new_p = ET.Element('{http://www.w3.org/2000/svg}path')
                new_p.attrib['d'] = d_val
                
                t_list = []
                if x != '0' or y != '0':
                    t_list.append(f"translate({x},{y})")
                if xf:
                    t_list.append(xf)
                if t_list:
                    new_p.attrib['transform'] = ' '.join(t_list)
                    
                for a in ['fill', 'stroke', 'style']:
                    if a in use.attrib:
                        new_p.attrib[a] = use.attrib[a]
                        
                idx = list(parent).index(use)
                parent.insert(idx, new_p)
                parent.remove(use)
                
        for d in [e for e in root.iter() if e.tag.endswith('defs')]:
            p = parent_map.get(d)
            if p is not None:
                p.remove(d)
                
        for cp in [e for e in root.iter() if e.tag.endswith('clipPath')]:
            p = parent_map.get(cp)
            if p is not None:
                p.remove(cp)
                
        for elem in root.iter():
            if 'clip-path' in elem.attrib:
                del elem.attrib['clip-path']
                
        return ET.tostring(root, encoding='utf-8').decode('utf-8')
    except Exception:
        return raw_svg

@app.route('/convert-pdf-to-svg-curves', methods=['POST'])
def convert_pdf_to_svg_curves():
    try:
        import fitz
        import zipfile

        uploaded_files = request.files.getlist('files')
        if not uploaded_files or not uploaded_files[0].filename:
            f = request.files.get('file')
            uploaded_files = [f] if f else []

        if not uploaded_files:
            return jsonify({'error': 'No PDF file provided'}), 400

        if len(uploaded_files) == 1:
            f = uploaded_files[0]
            raw_name = os.path.splitext(f.filename)[0] or 'document'
            doc = fitz.open(stream=f.read(), filetype="pdf")
            
            if len(doc) == 1:
                svg_data = generate_unlocked_corel_svg(doc[0])
                doc.close()
                buf = io.BytesIO(svg_data.encode('utf-8'))
                return send_file(buf, mimetype='image/svg+xml', as_attachment=True, download_name=f"smartpic_{raw_name}.svg")
            else:
                zip_buf = io.BytesIO()
                with zipfile.ZipFile(zip_buf, 'w', zipfile.ZIP_DEFLATED) as zf:
                    for p in range(len(doc)):
                        svg_data = generate_unlocked_corel_svg(doc[p])
                        zf.writestr(f"{raw_name}_page_{p+1}.svg", svg_data.encode('utf-8'))
                doc.close()
                zip_buf.seek(0)
                return send_file(zip_buf, mimetype='application/zip', as_attachment=True, download_name=f"smartpic_{raw_name}_svg_pack.zip")

        zip_buf = io.BytesIO()
        with zipfile.ZipFile(zip_buf, 'w', zipfile.ZIP_DEFLATED) as zf:
            for f in uploaded_files:
                raw_name = os.path.splitext(f.filename)[0] or 'document'
                doc = fitz.open(stream=f.read(), filetype="pdf")
                for p in range(len(doc)):
                    svg_data = generate_unlocked_corel_svg(doc[p])
                    zf.writestr(f"{raw_name}_page_{p+1}.svg", svg_data.encode('utf-8'))
                doc.close()

        zip_buf.seek(0)
        return send_file(zip_buf, mimetype='application/zip', as_attachment=True, download_name="smartpic_batch_svg_pack.zip")
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==========================================
# ⚡ 100% HEADER-MATCHING ULTRA HD FAVICON
# ==========================================
FAVICON_SVG_DATA = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><defs><linearGradient id='g' x1='0%' y1='0%' x2='100%' y2='100%'><stop offset='0%' stop-color='#6366f1'/><stop offset='50%' stop-color='#a855f7'/><stop offset='100%' stop-color='#ec4899'/></linearGradient></defs><rect width='100' height='100' rx='28' fill='url(#g)'/><path d='M52 16 L24 54 L46 54 L42 84 L76 44 L54 44 Z' fill='#fbbf24'/></svg>"""

def generate_pixel_perfect_favicon(size=96):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    for y in range(size):
        ratio = y / float(size)
        if ratio < 0.5:
            t = ratio * 2.0
            r = int(99 + (168 - 99) * t)
            g = int(102 + (85 - 102) * t)
            b = int(241 + (247 - 241) * t)
        else:
            t = (ratio - 0.5) * 2.0
            r = int(168 + (236 - 168) * t)
            g = int(85 + (72 - 85) * t)
            b = int(247 + (153 - 247) * t)
        draw.line([(0, y), (size, y)], fill=(r, g, b, 255))
        
    mask = Image.new("L", (size, size), 0)
    mask_draw = ImageDraw.Draw(mask)
    corner_radius = int(size * 0.28)
    mask_draw.rounded_rectangle([0, 0, size, size], radius=corner_radius, fill=255)
    img.putalpha(mask)
    
    icon_draw = ImageDraw.Draw(img)
    scale = size / 100.0
    bolt_points = [
        (52 * scale, 16 * scale),
        (24 * scale, 54 * scale),
        (46 * scale, 54 * scale),
        (42 * scale, 84 * scale),
        (76 * scale, 44 * scale),
        (54 * scale, 44 * scale)
    ]
    icon_draw.polygon(bolt_points, fill=(251, 191, 36, 255))
    
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

@app.route('/favicon.ico')
def serve_favicon_ico():
    buf = generate_pixel_perfect_favicon(96)
    return send_file(buf, mimetype='image/x-icon')

@app.route('/favicon.png')
@app.route('/favicon-128x128.png')
def serve_favicon_png():
    buf = generate_pixel_perfect_favicon(128)
    return send_file(buf, mimetype='image/png')

@app.route('/apple-touch-icon.png')
@app.route('/apple-touch-icon-precomposed.png')
def serve_apple_touch_icon():
    buf = generate_pixel_perfect_favicon(180)
    return send_file(buf, mimetype='image/png')

@app.route('/favicon-256x256.png')
def serve_favicon_256():
    buf = generate_pixel_perfect_favicon(256)
    return send_file(buf, mimetype='image/png')

@app.route('/favicon.svg')
def serve_favicon_svg():
    return Response(FAVICON_SVG_DATA, mimetype='image/svg+xml')

# ==========================================
# ⚡ ULTRA-SAFE 21 PURE SITEMAP & ROBOTS
# ==========================================
@app.route('/sitemap.xml')
def sitemap():
    today = datetime.date.today().isoformat()
    urls = [
        ('https://smartpictools.in/', '1.0'),
        ('https://smartpictools.in/compress-image', '0.9'),
        ('https://smartpictools.in/passport-photo-maker', '0.9'),
        ('https://smartpictools.in/photo-signature-joiner', '0.9'),
        ('https://smartpictools.in/add-name-date-on-photo', '0.9'),
        ('https://smartpictools.in/crop-image', '0.9'),
        ('https://smartpictools.in/resize-image', '0.9'),
        ('https://smartpictools.in/convert-image', '0.9'),
        ('https://smartpictools.in/image-to-pdf', '0.9'),
        ('https://smartpictools.in/crop-pdf', '0.9'),
        ('https://smartpictools.in/split-pdf', '0.9'),
        ('https://smartpictools.in/pdf-password', '0.9'),
        ('https://smartpictools.in/qr-code-generator', '0.9'),
        ('https://smartpictools.in/add-watermark', '0.9'),
        ('https://smartpictools.in/rotate-image', '0.9'),
        ('https://smartpictools.in/favicon-converter', '0.9'),
        ('https://smartpictools.in/about', '0.8'),
        ('https://smartpictools.in/privacy', '0.5'),
        ('https://smartpictools.in/terms', '0.5'),
        ('https://smartpictools.in/disclaimer', '0.5'),
        ('https://smartpictools.in/contact', '0.6'),
    ]

    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, p in urls:
        xml.append(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>{p}</priority></url>')
    xml.append('</urlset>')

    return Response("\n".join(xml), mimetype='application/xml')

@app.route('/robots.txt')
def robots():
    txt = "User-agent: *\nAllow: /\nSitemap: https://smartpictools.in/sitemap.xml\n"
    return Response(txt, mimetype='text/plain')

# ⚡ GOOGLE ADSENSE AUTHORIZED DIGITAL SELLERS (ADS.TXT)
@app.route('/ads.txt')
def ads_txt():
    ads_content = "google.com, pub-6941008868816067, DIRECT, f08c47fec0942fa0\n"
    return Response(ads_content, mimetype='text/plain')

@app.route('/google1c187c8e8addbbb4.html')
def google_verify():
    return 'google-site-verification: google1c187c8e8addbbb4.html'

# ==========================================
# ⚡ LEGAL & COMPANY PAGES
# ==========================================
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/disclaimer')
def disclaimer():
    return render_template('disclaimer.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ==========================================
# ⚡ TURBO AVIF & FALLBACK ENGINE
# ==========================================
@app.route('/process', methods=['POST'])
def process_fallback():
    try:
        file = request.files.get('image')
        target_fmt = request.form.get('format', 'AVIF').upper()
        if not file:
            return jsonify({'error': 'No file provided'}), 400

        img = Image.open(io.BytesIO(file.read()))
        
        # Fast RGB convert
        if img.mode != 'RGB':
            if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
                bg = Image.new('RGB', img.size, (255, 255, 255))
                bg.paste(img, mask=img.split()[3] if len(img.split()) > 3 else None)
                img = bg
            else:
                img = img.convert('RGB')

        # Fast Bilinear downscale for sub-second web speed
        if img.width > 1280 or img.height > 1280:
            img.thumbnail((1280, 1280), Image.Resampling.BILINEAR)

        buf = io.BytesIO()
        out_name = f"smartpic_converted.{target_fmt.lower()}"
        mimetype = f"image/{target_fmt.lower()}"

        if target_fmt == 'AVIF':
            saved = False
            try:
                img.save(buf, format='AVIF', quality=55, speed=10)
                saved = True
            except Exception:
                try:
                    img.save(buf, format='AVIF', quality=55)
                    saved = True
                except Exception:
                    pass
            
            if not saved:
                import pillow_heif
                heif_file = pillow_heif.from_pillow(img)
                heif_file.save(buf, format="AVIF", quality=55)

        elif target_fmt in ['JPG', 'JPEG']:
            img.save(buf, format='JPEG', quality=85)
            mimetype = 'image/jpeg'
        elif target_fmt == 'PNG':
            img.save(buf, format='PNG')
        elif target_fmt == 'WEBP':
            img.save(buf, format='WEBP', quality=80)
        elif target_fmt in ['TIFF', 'TIF']:
            img.save(buf, format='TIFF')
            mimetype = 'image/tiff'

        buf.seek(0)
        return send_file(buf, mimetype=mimetype, as_attachment=True, download_name=out_name)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
