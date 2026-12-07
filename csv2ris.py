#!/opt/local/bin/python3

import csv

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

with open('archive1.csv', 'r') as csvfile, open('archive.ris', 'w', encoding='utf-8') as nsvfile:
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
		sup = ''
		note = row[8]
		# Milan's Capita Selecta student
		if note.find('Capita Selecta student') > 0:
			one, two = row[8].split("'")
			sup = one # TODO: normalise
			author += ' (MSc CS Capita Selecta)'
			note = ''

		print(f'[PORT] {row[0]} {row[1]}')
		nsvfile.write(f'TY  - ADVS\n')
		if row[9]:
			nsvfile.write(f'TI  - {row[9]}\n')
		nsvfile.write(f'DA  - {normalise_time_place(row[0],row[2],row[4])}\n')
		if author:
			nsvfile.write(f'AU  - {author}\n')
		if sup:
			nsvfile.write(f'A2  - {sup}\n')
		nsvfile.write(f'ED  - {row[7]}\n')
		if note:
			nsvfile.write(f'C1  - {note}\n')
		if row[10]:
			nsvfile.write(f'AB  - {normalise_abstract(row[10])}\n')
		nsvfile.write(f'ER  - \n')
		nsvfile.write('\n')
