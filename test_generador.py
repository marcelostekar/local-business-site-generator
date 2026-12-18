import json, pathlib, re, shutil, tempfile
import generar_sitio as g
cfg = json.loads(pathlib.Path("ejemplo-demo.json").read_text(encoding="utf-8"))
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "c.json").write_text(json.dumps(cfg), encoding="utf-8")
out = g.generar(tmp / "c.json", tmp / "site")
h = (out / "index.html").read_text(encoding="utf-8")
assert "<title>Plomero en Ciudad Ejemplo | Servicio Demo de Plomería</title>" in h
assert 'href="tel:+541155550100"' in h and "wa.me/5491155550100" in h
blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h)
assert len(blocks) == 2 and json.loads(blocks[0])["@type"] == "LocalBusiness" and json.loads(blocks[1])["@type"] == "FAQPage"
assert "address" not in json.loads(blocks[0])  # no inventa dirección
assert (out / "sitemap.xml").exists() and "Sitemap: https://ejemplo-plomero.example/" in (out / "robots.txt").read_text()
# escape de HTML en datos
cfg2 = dict(cfg, nombre="<img src=x onerror=alert(1)>")
(tmp / "d.json").write_text(json.dumps(cfg2), encoding="utf-8")
h2 = (g.generar(tmp / "d.json", tmp / "s2") / "index.html").read_text(encoding="utf-8")
assert "<img src=x" not in h2
# validaciones
for k, v in [("color", "rojo"), ("whatsapp", "abc"), ("dominio", "no es dominio")]:
    (tmp / "e.json").write_text(json.dumps(dict(cfg, **{k: v})), encoding="utf-8")
    try:
        g.generar(tmp / "e.json", tmp / "s3"); raise SystemExit("debió fallar " + k)
    except ValueError:
        pass
(tmp / "f.json").write_text(json.dumps({k: v for k, v in cfg.items() if k != "faq"}), encoding="utf-8")
try:
    g.generar(tmp / "f.json", tmp / "s4"); raise SystemExit("debió fallar faq")
except ValueError:
    pass
shutil.copytree(out, "sitio-demo", dirs_exist_ok=True)
print("generador OK")
