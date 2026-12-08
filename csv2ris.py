#!/opt/local/bin/python3

import csv

where = dict()
alias = dict()

def normalise_human(x):
	global alias, where
	x = x.strip()
	if x.startswith('(') and x.endswith(')'):
		x = x[1:-1].strip()
	if x.startswith('@'):
		x = x[1:]
	if x.find(' + ') > 0:
		return ' + '.join([normalise_human(sup) for sup in x.split(' + ')])
	if x in alias:
		x = alias[x]
	if x in where:
		return f'{x} ({where[x]})'
	return x

def normalise_abstract(x):
	x = x.strip()
	if x.count('\n') > 5:
		return x.replace('\n', ' ').replace('  ', ' ').replace('  ', ' ')
	return '\\n'.join(map(lambda z:z.strip(), x.split('\n'))).replace('\\n\\n', '\\n')

def normalise_location(x):
	if x.startswith('CI '):
		return 'Citadel ' + x[3:]
	if x.startswith('CR '):
		return 'Carré ' + x[3:]
	if x.startswith('CU '):
		return 'Cubicus ' + x[3:]
	if x.startswith('DR '):
		return 'Drienerburght ' + x[3:]
	if x.startswith('HT '):
		return 'Horst Toren ' + x[3:]
	if x.startswith('LA '):
		return 'Langezijds ' + x[3:]
	if x.startswith('OH '):
		return 'Oost Horst ' + x[3:]
	if x.startswith('RA '):
		return 'Ravelijn ' + x[3:]
	if x.startswith('SP '):
		return 'Spiegel ' + x[3:]
	if x.startswith('ZI '):
		return 'Zilverling ' + x[3:]
	return x

def normalise_time_place(d, t, l):
	date = d
	if t:
		date += ', ' + t
	if l:
		date += ', ' + normalise_location(l)
	return date

with open('people.csv', 'r', encoding='utf-8') as people:
	for line in people:
		if line.startswith(' ') or line.startswith('-'):
			continue
		values = line.strip().split(';')
		if values[1]:
			where[values[0]] = values[1]
		for aka in values[3:]:
			alias[aka] = values[0]

with open('archive1.csv', 'r') as csvfile, open('archive.ris', 'w', encoding='utf-8') as ris:
	xlsreader = csv.reader(csvfile, delimiter=';')
	header = True
	for row in xlsreader:
		if header:
			header = not header
			continue
		if not row[0]:
			continue
		if row[12] == 'TRUE':
			print(f'[SKIP] {row[0]} {row[1]} — cancelled')
			continue
		if row[13] == 'TRUE':
			print(f'[SKIP] {row[0]} {row[1]} — skipped')
			continue

		author = row[1]
		if author == '[reserved for IWD event]':
			continue
		if row[0] in ('2026-04-01', '2026-04-30', '2026-05-07', '2026-06-25', '2026-07-02'):
			# handled manually
			continue

		# NB: CURRENT
		if row[0] in ('2027-01-07', '2027-01-21', '2027-01-28'):
			# not yet ready for publication
			continue

		sup = ''
		note = row[8]
		# Milan's Capita Selecta student
		if note.find('Capita Selecta student') > 0:
			one, two = row[8].split("'")
			sup = normalise_human(one)
			author += ' (MSc CS Capita Selecta)'
			note = ''
		if note.startswith("CapSel "):
			author += ' (MSc CS Capita Selecta)'
			sup = normalise_human(note.split()[-1])
			note = ''
		if note == 'MSc Milan':
			note = "Milan's Master's student"
		if note.endswith("'s Master's student"):
			author += ' (MSc CS Final Project)'
			sup = normalise_human(note.split("'s")[0])
			note = ''
		if note == "Arend's M11 Design Project Group 15":
			note = "Arend's Design Project Group"
		if note.endswith("'s Design Project Group") or note.endswith("'s M11 Design Project Group"):
			author += ' (BSc TCS Design Project)'
			sup = normalise_human(note.split("'s")[0])
			note = ''
		if note == "Intro. by Lisandro, Master's student":
			author += ' (MSc CS Final Project)'
			note = ''
			sup = normalise_human('Lisandro')
		if note == "Intro. by Ömer Şakar, practice for SEFM":
			author += ' (MSc CS Final Project)'
			note = ''
			sup = normalise_human('Ömer Şakar')
		if note.endswith("'s student"):
			# NB: we don't say which programme or level
			sup = normalise_human(note.split("'")[0])
			note = ''
		if note == 'Students Georgiana':
			note = ''
			sup = normalise_human('Georgiana')
		if note == 'Student Milan and Stefano':
			note = ''
			sup = normalise_human('Milan + Stefano')
		author = normalise_human(author)

		editor = row[7]
		# fixing a one-time bug
		if editor == 'Vadim ZaytsevYeray del Cristo Barrios Fleitas Arend Rensink':
			editor = 'Arend Rensink'
			note = ''
		editor = normalise_human(editor)

		print(f'[PORT] {row[0]} {row[1]}')
		ris.write(f'TY  - ADVS\n')
		if row[9]:
			ris.write(f'TI  - {row[9]}\n')
		ris.write(f'DA  - {normalise_time_place(row[0],row[2],row[4])}\n')
		if author:
			ris.write(f'AU  - {author}\n')
		if sup:
			ris.write(f'A2  - {sup}\n')
		if editor:
			ris.write(f'ED  - {editor}\n')
		if row[10]:
			ris.write(f'AB  - {normalise_abstract(row[10])}\n')
		if note:
			ris.write(f'C1  - {note}\n')
		if row[11]:
			ris.write(f'C2  - {normalise_abstract(row[11])}\n')
		ris.write(f'ER  - \n')
		ris.write('\n')
