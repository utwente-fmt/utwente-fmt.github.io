#!/opt/local/bin/python3

import csv

def normalise_abstract(x):
	if x.count('\n') > 5:
		return x.replace('\n', ' ')
	return x.replace('\n', '\\n')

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
		nsvfile.write(f'T1  - {row[9]}\n')
		nsvfile.write(f'DA  - {row[0]}, {row[2]}, {row[4]}\n')
		nsvfile.write(f'AU  - {author}\n')
		if sup:
			nsvfile.write(f'A2  - {sup}\n')
		nsvfile.write(f'ED  - {row[7]}\n')
		if note:
			nsvfile.write(f'C1  - {note}\n')
		nsvfile.write(f'AB  - {normalise_abstract(row[10])}\n')
		nsvfile.write(f'ER  - \n')
		nsvfile.write('\n')
