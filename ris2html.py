#!/opt/local/bin/python3

import csv
from datetime import datetime

people_links = {#
	'Arend Rensink': 'https://people.utwente.nl/arend.rensink',
	'Arnd Hartmanns': 'https://arnd.hartmanns.name/',
	'Bram Kohlen': 'https://scholar.google.com/citations?user=zqryHvEAAAAJ',
	'Edoardo Putti': 'https://personen.utwente.nl/e.putti',
	'Iman Hemati Moghadam': 'https://scholar.google.com/citations?user=-WaQ1YwAAAAJ',
	'Jaco van de Pol': 'https://www.cs.au.dk/~jaco/',
	'Lola Solovyeva': 'https://people.utwente.nl/o.solovyeva',
	'Lukas Armborst': 'https://www.linkedin.com/in/lukas-armborst/',
	'Marcus Gerhold': 'https://mgerhold.personalweb.utwente.nl/',
	'Marieke Huisman': 'https://mariekehuisman.personalweb.utwente.nl/',
	'Milan Lopuhaä-Zwakenberg': 'https://milanlopuhaazwakenberg.personalweb.utwente.nl/',
	'Nhat Bui': 'https://people.utwente.nl/n.bui',
	'Reza Soltani': 'https://people.utwente.nl/r.soltani',
	'Stefano Nicoletti': 'https://stefanonicoletti.com/',
	'Vadim Zaytsev': 'https://grammarware.net/',
	'Yanni Dong': 'https://www.universiteitleiden.nl/en/staffmembers/yanni-dong',
}

def item(k, v):
	return f'<li><span class="title">{k}</span>: {v}</li>'

def linkify(x):
	if x.find(' + ') > -1:
		return ' + '.join([linkify(z) for z in x.split(' + ')])
	if x.find(' (') > -1:
		name, aff = x.split(' (')
		if name in people_links:
			name = f'<a href="{people_links[name]}">{name}</a>'
		return f'{name} ({aff}'
	if x in people_links:
		return f'<a href="{people_links[x]}">{x}</a>'
	return x

template = '''<!DOCTYPE html>
<html>
  <head>
    <meta http-equiv="Content-type" content="text/html; charset=utf-8">
    <title>FMT Colloquium ({0})</title>
    <style type="text/css" media="screen">
      .header {{ text-align: center; }}
      .footer {{ text-align: right; font-style: italic; font-size: smaller; }}
      h1 {{ margin-top: -.9em; }}
      li .title {{ font-weight: bolder; }}
      h3 .title {{ font-style: italic; color: #AF362F; }}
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
        <a href="https://www.utwente.nl/en/eemcs/fmt/neo-group-colloquium/2026/9/999538/upcoming-fmt-group-colloquia">
          Upcoming
        </a>
        {1}
    </div>
    <h2>
      List of presentations in {0} (latest first)
    </h2>
    <hr>
    {3}
    <hr>
    <div class="footer">
      Page generated on {2}.
      All material on this website is © by FMT Colloquium speakers unless stated otherwise.
      <br>
      The list is maintained by <a href="mailto:v.zaytsev@utwente.nl">Vadim Zaytsev</a>.
    </div>
  </body>
</html>
'''

data = dict()

with open('archive.ris', 'r', encoding='utf-8') as ris:
	lines = [line.strip() for line in ris.readlines()]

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
for key in sorted(data.keys()):
	nav += f' — <a href="{key}.html">{key}</a>'
for key in data:
	print(f'Y{key} has {len(data[key])} entries')
	text = []
	for entry in data[key]:
		wd = list('☐☐☐☐☐')
		wd[datetime(int(entry['DA'][:4]),int(entry['DA'][5:7]),int(entry['DA'][8:10])).weekday()] = '■'
		wd = ''.join(wd)
		title = entry['TI'] if 'TI' in entry else 'Untitled'
		text.append(f'<h3>{wd} <span class="title">{title}</span></h3>')
		text.append('<ul>')
		if 'DA' in entry:
			text.append(item('Time and place', entry['DA']))
		if 'AU' in entry:
			text.append(item('Speaker', linkify(entry['AU'])))
		if 'A2' in entry:
			text.append(item('Supervisor', linkify(entry['A2'])))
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
		if 'C1' in entry:
			text.append(item('Note', linkify(entry['C1'])))
		text.append('</ul>')

	with open(f'{key}.html', 'w', encoding='utf-8') as html:
		html.write(template.format(key, nav, today, '\n'.join(text) + f'(TODO {len(data[key])} entries skipped)'))
