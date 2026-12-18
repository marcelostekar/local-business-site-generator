# local-business-site-generator

Generates a one-page, mobile-first static site for a local service business from a JSON file: SEO title and description, LocalBusiness and FAQPage structured data (JSON-LD), call and WhatsApp buttons, services, areas served, FAQ, privacy page, robots.txt and sitemap.xml.

Genera un sitio estático de una página, pensado para móviles, para un negocio local de servicios a partir de un JSON: título y descripción SEO, datos estructurados LocalBusiness y FAQPage (JSON-LD), botones de llamada y WhatsApp, servicios, zonas, preguntas frecuentes, privacidad, robots.txt y sitemap.xml.

## Usage
```
python generar_sitio.py ejemplo-demo.json salida/
python test_generador.py
```
`ejemplo-demo.json` is a fictional business. Required fields: nombre, rubro, ciudad, dominio, telefono, whatsapp, servicios, zonas, faq, color. The address is optional and is only published if you provide it.

## Design choices
- Only the data you provide is published: no invented reviews, addresses or years of experience.
- All values are HTML-escaped, and JSON-LD escapes `<`, `>` and `&` so a value cannot close the script tag (found by the test suite).
- Input validation for color, WhatsApp number and domain.

## Notes
Written with AI assistance; reviewed and tested by the author. License: MIT. Author: Marcelo Stekar · [Nexo Audit](https://nexoaudit.com)
