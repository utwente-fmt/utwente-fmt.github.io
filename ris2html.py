#!/opt/local/bin/python3

import csv
from pathlib import Path
from datetime import datetime

people_links = dict()

def html_escape(x):
	return x.replace('&','&amp;').replace('<','&lt;').replace('>','&lt;')

def item(k, v):
	return f'<li><span class="title">{k}</span>: {v}</li>'

def name_this_uri(x, simple=False):
	if simple:
		return f'<a href="{x}">{x.split('/')[2]}</a>'
	if x.startswith('https://www.utwente.nl/en/eemcs/fmt/'):
		return f'<a href="{x}">FMT page</a>'
	if x.startswith('https://doi.org/'):
		return f'<a href="{x}">DOI {x.split('/')[-2]}/{x.split('/')[-1]}</a>'
	if x.startswith('https://arxiv.org/abs/1910.11672'):
		return f'<a href="{x}">DOI 10.48550/arXiv.{x.split('/')[-1]}</a>'
	if x.startswith('https://purl.utwente.nl/essays/'):
		return f'<a href="{x}">ESSAY №{x.split('/')[-1]}</a>'
	if x.startswith('https://bachelorshowcase-eemcs.apps.utwente.nl/'):
		return f'<a href="{x}">Bachelor Showcase {x.split('/')[-2]}</a>'
	if x.startswith('https://groove.cs.utwente.nl'):
		return f'<a href="{x}">GROOVE</a>'
	if x.startswith('https://llvm.org'):
		return f'<a href="{x}">The LLVM Compiler Infrastructure</a>'
	if x.startswith('https://uppaal.org'):
		return f'<a href="{x}">UPPAAL</a>'
	if x.startswith('https://www.modestchecker.net'):
		return f'<a href="{x}">Modest Toolset</a>'
	if x.startswith('https://isabelle.in.tum.de'):
		return f'<a href="{x}">Isabelle</a>'
	if x.startswith('https://vercors.ewi.utwente.nl'):
		return f'<a href="{x}">VerCors</a>'
	if x.find('.apps.utwente.nl/') > -1:
		# https://sekhmet.apps.utwente.nl/login.html
		# https://utml2.apps.utwente.nl/
		name = x.split('.apps.utwente.nl/')[0].split('/')[-1]
		if name.find('utml') > -1:
			name = name.upper()
		else:
			name = name[0].upper() + name[1:]
		return f'<a href="{x}">{name} UT App</a>'
	if x.find('.github.io/') > -1:
		ext = x.split('.')[-1]
		if len(ext) == 3:
			return f'<a href="{x}">{ext.upper()} at GitHub</a>'
		else:
			return f'<a href="{x}">Page at GitHub</a>'
	return f'<a href="{x}">{x}</a>'

def linkify(x, simple=False):
	if x.find(' + ') > -1:
		return ' + '.join([linkify(z) for z in x.split(' + ')])
	if simple and x.startswith('slides/'):
		return f'<a href="{x}">{x.split('/')[-1]}</a>'
	if x.startswith('http'):
		return name_this_uri(x, simple)
	if x.find(' (') > -1:
		name, aff = x.split(' (')
		if name in people_links:
			name = f'<a href="{people_links[name]}">{name}</a>'
		return f'{name} ({aff}'
	if x in people_links:
		return f'<a href="{people_links[x]}">{x}</a>'
	return x

template = '''<!DOCTYPE html>
<html lang="en">
  <head>
    <meta http-equiv="Content-type" content="text/html; charset=utf-8">
    <title>FMT Colloquium ({0})</title>
    <style media="screen">
      .header, .footer h2 {{ text-align: center; }}
      .footer p {{ text-align: right; font-style: italic; font-size: smaller; }}
      h1 {{ margin-top: -.9em; }}
      li .title {{ font-weight: bolder; }}
      h3 .title {{ font-style: italic; color: #AF362F; }}
      h3 .kind {{ color: #148315; }}
      h2 a:not(.this, .up) {{ font-size: smaller; }}
      a:link, a:visited {{ color: #4893B7; text-decoration: none; }}
      body {{ background-color: #f0f1f2; font-family: Arial, Helvetica, sans-serif; }}
    </style>
  </head>
  <body>
    <div class="header">
      <a href="http://fmt.cs.utwente.nl/">
        <img src="fmt.png" alt="Formal Methods and Tools" title="Formal Methods and Tools research group of the University of Twente">
      </a>
      <h1>FMT Colloquium</h1>
      <h2>
        <a class="up" href="https://www.utwente.nl/en/eemcs/fmt/neo-group-colloquium/2026/9/999538/upcoming-fmt-group-colloquia">Upcoming</a>
        {1}
      </h2>
    </div>
    <h2>
      List of presentations ({3}) in {0}
    </h2>
    <hr>
    {4}
    <hr>
    <div class="footer">
    <h2>
    	<a class="up" href="https://www.utwente.nl/en/eemcs/fmt/neo-group-colloquium/2026/9/999538/upcoming-fmt-group-colloquia">Upcoming</a>
      {1}
    </h2>
    <hr>
      <p>Page generated on {2}.
      All material on this website is © by FMT Colloquium speakers unless stated otherwise.
      <br>The list is maintained by <a href="mailto:v.zaytsev@utwente.nl">Vadim Zaytsev</a>.</p>
    </div>
  </body>
</html>
'''

data = dict()
with open('people.csv', 'r', encoding='utf-8') as people:
	for line in people:
		if line.startswith(' ') or line.startswith('-'):
			continue
		values = line.strip().split(';')
		people_links[values[0]] = values[2]

lines = []
for csv in Path().glob('data/*.ris'):
	cx = 0
	with open(csv, 'r', encoding='utf-8') as ris:
		for line in ris.readlines():
			if line.startswith('TY  - '):
				cx += 1
			lines.append(line.strip())
		lines.append('')
	print(f'[DONE] {csv} — {cx} entries')

i = 0
while i < len(lines):
	record = {}
	while i < len(lines) and lines[i] != 'ER  -':
		key = lines[i][:2]
		val = lines[i][6:]
		record[key] = val
		i += 1
	if 'DA' not in record:
		print('No date found, record skipped!')
	else:
		year = record['DA'][:4]
		if year not in data:
			data[year] = []
		data[year].append(record)
	i += 1

today = datetime.today().strftime("%Y-%m-%d")
nav = ''
for key in sorted(data.keys(), reverse=True):
	nav += f' — <a href="{key}.html">{key}</a>'
cx = 0
for key in data:
	print(f'Y{key} has {len(data[key])} entries')
	cx += len(data[key])
	text = []
	for entry in sorted(data[key], key=lambda x:x['DA']):
		wd = list('☐☐☐☐☐')
		try:
			tmp = datetime(int(entry['DA'][:4]),int(entry['DA'][5:7]),int(entry['DA'][8:10]))
			wd[tmp.weekday()] = f'<span title="{tmp.strftime("%A")}">■</span>'
		except ValueError:
			pass
		wd = ''.join(wd)
		title = entry['TI'] if 'TI' in entry else 'Untitled'
		entry_id = entry['DA'].split(',')[0]+'-'+entry['AU'].split(' (')[0].split()[-1]
		if entry['AU'].find('BSc TCS Design Project') > -1:
			suffix = ' (<span class="kind">M11</span>)'
		else:
			suffix = ''
		if 'DS' in entry:
			if entry['DS'].startswith('https://web.archive.org/'):
				src = f' title="Source: Internet Archive Wayback Machine"'
			else:
				src = f' title="Source: {entry['DS']}"'
		else:
			src = ''
			print(f'[WARN] Entry {entry_id} has not DS!')
		text.append(f'<h3 id="{entry_id}"><a{src} href="#{entry_id}">⚓</a> {wd} <span class="title">{html_escape(title)}</span>{suffix}</h3>')
		text.append('<ul>')
		if 'DA' in entry:
			text.append(item('Time and place', entry['DA']))
		if 'AU' in entry:
			text.append(item('Speaker', linkify(entry['AU'])))
		if 'A2' in entry:
			if entry['A2'].count(' + ') == 0:
				text.append(item('Supervisor', linkify(entry['A2'])))
			else:
				text.append(item('Supervisors', linkify(entry['A2'])))
		if 'A3' in entry:
			text.append(item('Joint work with', linkify(entry['A3'])))
		if 'ED' in entry:
			text.append(item('Chair', linkify(entry['ED'])))
		materials = []
		if 'AB' in entry:
			materials.append('<details>')
			materials.append('<summary>Abstract</summary>')
			materials.append(entry['AB'].replace('\\n', '<br><br>'))
			materials.append('</details>')
		if 'C2' in entry:
			materials.append('<details>')
			materials.append('<summary>Bio</summary>')
			materials.append(entry['C2'].replace('\\n', '<br><br>'))
			materials.append('</details>')
		if materials:
			text.append(item('Materials', '\n'.join(materials)))
		if 'LK' in entry:
			for link in entry['LK'].split(' + '):
				text.append(item('Link', linkify(link)))
		if 'L1' in entry:
			text.append(item('Slides', linkify(entry['L1'], simple=True)))
		if 'L2' in entry:
			text.append(item('Recording', linkify(entry['L2'], simple=True)))
		if 'L3' in entry:
			text.append(item('Paper', linkify(entry['L3'])))
		# comment out the next two lines when deploying HTML
		# if 'C1' in entry:
		# 	text.append(item('Note', linkify(entry['C1'])))
		text.append('</ul>')

	with open(f'{key}.html', 'w', encoding='utf-8') as html:
		mynav = nav.replace(f'<a href="{key}', f'<a class="this" href="{key}')
		html.write(template.format(key, mynav, today, len(data[key]), '\n'.join(text)))

print(f'[DONE] {cx} entries in total visualised')