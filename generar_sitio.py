"""Genera un sitio local de una página (HTML estático) a partir de un JSON.
Uso: python -I generar_sitio.py config.json salida/
Incluye: título y descripción SEO, datos estructurados LocalBusiness (JSON-LD), botones de llamada y WhatsApp,
servicios, preguntas frecuentes, mapa de zonas, página de privacidad, robots.txt y sitemap.xml.
No inventa reseñas, dirección ni años de experiencia: solo usa lo que está en el JSON.
"""
import html
import json
import pathlib
import re
import sys

E = html.escape


def slug(s):
    s = s.lower()
    for a, b in zip("áéíóúñü", "aeiounu"):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def validar(c):
    obl = ["nombre", "rubro", "ciudad", "dominio", "telefono", "whatsapp", "servicios", "zonas", "faq", "color"]
    falt = [k for k in obl if not c.get(k)]
    if falt:
        raise ValueError("Faltan campos: " + ", ".join(falt))
    if not re.match(r"^#[0-9a-fA-F]{6}$", c["color"]):
        raise ValueError("color debe ser #rrggbb")
    if not re.match(r"^\+?\d{8,15}$", c["whatsapp"]):
        raise ValueError("whatsapp debe ser solo dígitos con código de país")
    if not re.match(r"^[a-z0-9.-]+\.[a-z]{2,}$", c["dominio"]):
        raise ValueError("dominio inválido")


def jsonld(c):
    d = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": c["nombre"], "url": "https://" + c["dominio"] + "/",
         "telephone": c["telefono"], "areaServed": [{"@type": "Place", "name": z} for z in c["zonas"]],
         "description": f"{c['rubro']} en {c['ciudad']}"}
    if c.get("direccion"):
        d["address"] = {"@type": "PostalAddress", "streetAddress": c["direccion"], "addressLocality": c["ciudad"]}
    faq = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q["p"], "acceptedAnswer": {"@type": "Answer", "text": q["r"]}} for q in c["faq"]]}
    return [d, faq]


def pagina(c):
    col = c["color"]
    tel = re.sub(r"[^\d+]", "", c["telefono"])
    wa = "https://wa.me/" + c["whatsapp"].lstrip("+") + "?text=" + E("Hola, quiero consultar por " + c["rubro"], quote=True).replace(" ", "%20")
    title = f"{c['rubro']} en {c['ciudad']} | {c['nombre']}"
    desc = f"{c['rubro']} en {c['ciudad']} y zonas cercanas. Consultá por teléfono o WhatsApp y pedí tu presupuesto."
    servicios = "".join(f"<li><b>{E(s['t'])}</b><br>{E(s['d'])}</li>" for s in c["servicios"])
    zonas = "".join(f"<li>{E(z)}</li>" for z in c["zonas"])
    faq = "".join(f"<details><summary>{E(q['p'])}</summary><p>{E(q['r'])}</p></details>" for q in c["faq"])
    ld = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("<", chr(92) + "u003c").replace(">", chr(92) + "u003e").replace("&", chr(92) + "u0026") + "</script>" for x in jsonld(c))
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="https://{c['dominio']}/">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta name="theme-color" content="{col}">
<style>:root{{--c:{col}}}*{{box-sizing:border-box}}body{{margin:0;font:17px/1.65 system-ui,Segoe UI,Arial,sans-serif;color:#1a2230}}
.w{{max-width:900px;margin:0 auto;padding:0 18px}}header{{background:var(--c);color:#fff;padding:46px 0}}h1{{font-size:clamp(1.8rem,5vw,2.8rem);line-height:1.15;margin:0 0 10px}}
.btn{{display:inline-block;background:#fff;color:var(--c);padding:13px 22px;border-radius:10px;font-weight:700;text-decoration:none;margin:8px 8px 0 0}}.btn.o{{background:transparent;color:#fff;border:2px solid #fff}}
section{{padding:28px 0}}h2{{margin:0 0 10px}}ul{{padding-left:20px}}details{{border:1px solid #dfe5ee;border-radius:10px;padding:10px 14px;margin:8px 0}}summary{{cursor:pointer;font-weight:600}}
footer{{border-top:1px solid #dfe5ee;padding:22px 0;color:#55627a;font-size:14px}}.fix{{position:fixed;left:0;right:0;bottom:0;display:flex;gap:8px;padding:10px;background:#fff;border-top:1px solid #dfe5ee}}
.fix a{{flex:1;text-align:center;padding:12px;border-radius:10px;color:#fff;background:var(--c);text-decoration:none;font-weight:700}}@media(min-width:760px){{.fix{{display:none}}}}</style>{ld}</head>
<body><header><div class="w"><h1>{E(c['rubro'])} en {E(c['ciudad'])}</h1><p>{E(c.get('bajada', 'Pedí tu presupuesto por teléfono o WhatsApp.'))}</p>
<a class="btn" href="tel:{tel}">Llamar {E(c['telefono'])}</a><a class="btn o" href="{wa}">WhatsApp</a></div></header>
<main class="w"><section><h2>Servicios</h2><ul>{servicios}</ul></section><section><h2>Zonas donde trabajamos</h2><ul>{zonas}</ul></section>
<section><h2>Preguntas frecuentes</h2>{faq}</section></main>
<footer><div class="w">{E(c['nombre'])} · <a href="/privacidad.html">Privacidad</a>{(' · ' + E(c['direccion'])) if c.get('direccion') else ''}</div></footer>
<div class="fix"><a href="tel:{tel}">Llamar</a><a href="{wa}">WhatsApp</a></div></body></html>"""


def privacidad(c):
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Privacidad | {E(c['nombre'])}</title>
<body style="font:17px/1.6 system-ui,Arial;max-width:760px;margin:30px auto;padding:0 18px"><h1>Política de privacidad</h1>
<p>Este sitio no usa formularios ni cookies de seguimiento. Si nos escribís por teléfono o WhatsApp, usamos tus datos solo para responder tu consulta y no los compartimos con terceros. Para pedir que borremos tus datos, escribinos al mismo medio.</p>
<p><a href="/">Volver</a></p></body></html>"""


def generar(cfg_path, out):
    c = json.loads(pathlib.Path(cfg_path).read_text(encoding="utf-8"))
    validar(c)
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(pagina(c), encoding="utf-8")
    (out / "privacidad.html").write_text(privacidad(c), encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{c['dominio']}/sitemap.xml\n", encoding="utf-8")
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                     f"<url><loc>https://{c['dominio']}/</loc></url><url><loc>https://{c['dominio']}/privacidad.html</loc></url></urlset>", encoding="utf-8")
    return out


if __name__ == "__main__":
    print(generar(sys.argv[1], sys.argv[2]))
