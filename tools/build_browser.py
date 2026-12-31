#!/usr/bin/env python3
"""Writes app/open-in-browser.html: the same app with map.json and pins.json inside, so it opens with a double click.
Run it after every change of index.html, map.json or pins.json. Needs only Python 3."""
import json
from pathlib import Path
A=Path(__file__).resolve().parent.parent/'app';h=(A/'index.html').read_text(encoding='utf-8')
d={f:json.loads((A/f).read_text(encoding='utf-8')) for f in('map.json','pins.json')}
s=json.dumps(d,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
i=h.index('<script');(A/'open-in-browser.html').write_text(h[:i]+'<script>window.DATA='+s+'</script>\n'+h[i:],encoding='utf-8');print('written app/open-in-browser.html')
