#!/opt/local/bin/python3

import csv

where = dict()
alias = dict()

def link_usual_suspects(t, a):
	links = []
	if t.find('uppaal') > -1 or a.find('uppaal') > -1:
		links.append('https://uppaal.org')
	if t.find('groove') > -1 or a.find('groove') > -1:
		links.append('https://groove.cs.utwente.nl')
	if t.find('vercors') > -1 or a.find('vercors') > -1:
		links.append('https://vercors.ewi.utwente.nl')
	if t.find('modest') > -1 or a.find('modest') > -1:
		links.append('https://www.modestchecker.net')
	if t.find('isabelle') > -1 or a.find('isabelle') > -1:
		links.append('https://isabelle.in.tum.de')
	if t.find('llvm') > -1 or a.find('llvm') > -1:
		links.append('https://llvm.org')
	return ' + '.join(links)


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
	if x.startswith('Hybrid'):
		x = x.replace('Hybrid','').replace('(','').replace(')','').strip()
	if x.startswith('in '):
		x = x[3:]
	if x.startswith('https://teams'):
		return 'Online'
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

def produce_timestamp(y, d):
	if not d:
		return y
	months = {'January':'01','February':'02','March':'03','April':'04','May':'05','June':'06','July':'07','August':'08','September':'09','October':'10','November':'11','December':'12'}
	m, d = d.split()
	if len(d) == 1:
		d = '0'+d
	return f'{y}-{months[m]}-{d}'

def normalise_m11(s):
	return s.replace(', ', ' + ') + ' (BSc TCS Design Project)'

with open('people.csv', 'r', encoding='utf-8') as people:
	for line in people:
		if line.startswith(' ') or line.startswith('-'):
			continue
		values = line.strip().split(';')
		if values[1]:
			where[values[0]] = values[1]
		for aka in values[3:]:
			alias[aka] = values[0]

with open('data/nhat.ris', 'w', encoding='utf-8') as ris:
	with open('archive1.csv', 'r') as csvfile:
		xlsreader = csv.reader(csvfile, delimiter=';')
		header = True
		for row in xlsreader:
			if header:
				header = not header
				continue
			if not row[0]:
				continue
			if row[12] == 'TRUE':
				# print(f'[SKIP] {row[0]} {row[1]} — cancelled')
				continue
			if row[13] == 'TRUE':
				# print(f'[SKIP] {row[0]} {row[1]} — skipped')
				continue

			author = row[1]
			joint = ''
			link = ''
			sup = ''
			chair = row[7]
			note = row[8]
			title = row[9]
			dt = normalise_time_place(row[0],row[2],row[4])

			if author == '[reserved for IWD event]':
				continue
			if row[0] in ('2026-04-01', '2026-04-30', '2026-05-07', '2026-06-25', '2026-07-02', '2026-12-03', '2026-11-12', '2026-12-17'):
				# handled manually
				continue

			# NB: CURRENT
			if row[0] in ('2027-01-07', '2027-01-21', '2027-01-28'):
				# not yet ready for publication
				continue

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
			if note.find("Design Project Group") > 0:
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

			# fixing a one-time bug
			if chair == 'Vadim ZaytsevYeray del Cristo Barrios Fleitas Arend Rensink':
				chair = 'Arend Rensink'
				note = ''
			if dt.startswith('2025-11-13'):
				link = 'https://www.eur.nl/en/about-eur/policy-and-regulations/integrity/research-integrity/dilemma-game'
			chair = normalise_human(chair)

			# more one-time fixes
			if title == 'Developing a web-based solution for the Time Registration system of the Batavierenrace':
				author = normalise_m11('Lieke Turenhout, Max Jeltes, Niels Kruk, Ruben de Koning, Sybe de Oude')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/_xJccGq7/'
			elif title == 'Team Fantasy':
				author = normalise_m11('Abdel Bel Makhfi, Tim van de Wetering, Timothy Runhaar, Tycho Dubbeling, Wouter v.d. Boer, Yifan Sun')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/-EUsyNBx/'
			elif title == 'RateMyTeacher(EduQR) - Measuring the quality of education':
				author = normalise_m11('Avgerinos Demosthenous, Christian Jerkovic, Gratsiela Lyutskanova, Jean Luis Clement, Mengmeng Li, Shuhang Tian')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/-EUsyNBx/'
				dt = dt.replace('14:00', '14:30')
			elif title == 'Royal Ties':
				author = normalise_m11('Brianna Drîngă, David Galati, Michiel van Huijstee, Radmehr Ghadiri, Sebastian Mihai')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/hbTSR39h/'
			elif title == 'THALES: Finding Information LLM Style':
				author = normalise_m11('Ujjwal Dodeja, Yancho Bozhilov, George Valtas, Alen Badrajan, Jose Gavalines Tello')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/hbTSR39h/'
				dt = dt.replace('14:30', '15:00')
			elif title == 'ETAPS Conference Support System 1.1: Optimizing Stakeholder Experience':
				author = normalise_m11('Manya Narkar, Egor Krasnoperov, Harm Dreteler, Luna Peshkov, Robert-Jan Nijhuis, Stefan Simionescu')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/jhmGEaqD/'
			elif title == 'ParityGames.io: GUI for Parity Game Research and Teaching':
				author = normalise_m11("Mikuláš Vanoušek, Niels van Duijl, Hessel Stokman, Krystof Mitka, Thai Ha Bui, Yazan Mash'Al")
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/4XMBs3wv/'
			elif title == 'Improving the VSCode VerCors extension':
				author = normalise_m11('Denis Asenov, Bram Ottenschot, Jaron Lendering, Lucas Lalande, Pascal Bakker, Rick de Vries')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/y_UGLyuf/'
			elif title == 'FMT: Teacher Assistant Database':
				author = normalise_m11('Mark Troicins, Arda Konça, Ervīn Zvirbulis, Marius Pană, Vladislav Mukhachev')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/Qs7yA4gt/'
			elif title == 'FietsWay, the bicycle-routing APP':
				author = normalise_m11('Quincy Alexander Lelasseux, Sara Michael Iyasu, Steven Fraters, Vlad-Andrei Alexe, Yousef Gouriye')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/JQrQaGgu/'
			elif title == 'Comp<re: A Dashboard for Modular Differential Testing':
				author = normalise_m11('Alexandru Zambori, Ana Gavra, Diana Bîrjoveanu, Florin Priboi, Ovidiu Lascu, Răzvan Ștefan')
				link = 'https://bachelorshowcase-eemcs.apps.utwente.nl/view/yTRrsNZs/'
				sup += ' + '+normalise_human('Vadim')
			elif title == 'SLE as an Evolving Body of Knowledge: A 19-Year Comparative Analysis of Calls and Proceedings':
				link = 'https://doi.org/10.1145/3806383.3815513'
			elif title == 'If You Build It, Will They Come? Lessons from 20 Years of Industrial Use of a Code Transformation DSL':
				link = 'https://doi.org/10.1145/3832783.3834520'

			abstract = normalise_abstract(row[10])
			if abstract.find('This is joint work with Andrea Corradini, University of Pisa')>-1:
				# one time "fix"
				joint = 'Andrea Corradini (University of Pisa)'

			if not link:
				link = link_usual_suspects(title.lower(), abstract.lower())
			if title.endswith('.'):
				title = title[:-1]

			# print(f'[PORT] {row[0]} {row[1]}')
			ris.write(f'TY  - ADVS\n')
			ris.write(f'DS  - Nhat/Ömer’s spreadsheet\n')
			ris.write(f'DA  - {dt}\n')
			if title:
				ris.write(f'TI  - {title}\n')
			if author:
				ris.write(f'AU  - {author}\n')
			if sup:
				ris.write(f'A2  - {sup}\n')
			if joint:
				ris.write(f'A3  - {joint}\n')
			if chair:
				ris.write(f'ED  - {chair}\n')
			if abstract:
				ris.write(f'AB  - {abstract}\n')
			if note:
				ris.write(f'C1  - {note}\n')
			if row[11]:
				ris.write(f'C2  - {normalise_abstract(row[11])}\n')
			if link:
				if link.startswith('https://doi.org'):
					ris.write(f'L3  - {link}\n')
				else:
					ris.write(f'LK  - {link}\n')
			ris.write(f'ER  - \n')
			ris.write('\n')
with open('data/stefano.ris', 'w', encoding='utf-8') as ris:
	with open('archive2.csv', 'r') as csvfile:
		xlsreader = csv.reader(csvfile, delimiter=';')
		header = True
		for row in xlsreader:
			if header:
				header = not header
				continue
			if not row[0]:
				continue
			dt = normalise_time_place(produce_timestamp(row[0], row[1]),"",row[8])
			timestamp = dt.split(', ')[0]
			title = row[6]
			abstract = normalise_abstract(row[7])
			chair = ''
			bio = ''
			joint = ''
			note = row[4]
			sup = ''
			link = ''

			if timestamp in ('2021-09-09', '2021-12-16', '2022-02-03', '2022-02-10', '2022-02-24', '2022-03-10', '2022-03-17', '2022-03-24', '2022-03-31', '2022-04-07', '2022-04-14', '2022-04-21', '2022-04-28', '2022-05-19', '2022-06-09', '2022-06-14', '2022-06-16', '2022-06-23', '2022-06-30', '2022-07-01', '2022-07-07', '2022-09-22', '2022-09-29', '2022-10-06', '2022-10-13', '2022-10-20', '2022-10-27', '2022-11-03', '2022-11-08', '2022-11-10', '2022-12-13', '2022-12-05', '2022-12-01', '2022-11-24', '2022-11-17', '2023-01-11', '2023-01-12', '2023-02-02', '2023-03-16', '2023-03-23', '2023-03-30', '2023-04-13', '2023-04-17', '2023-04-20', '2023-05-04', '2023-05-11', '2023-05-12', '2023-06-01', '2023-06-02', '2023-06-14', '2023-06-15', '2023-06-22', '2023-06-29', '2023-07-06', '2023-07-13', '2023-06-08', '2022-05-12'):
				# cancelled or handled manually
				continue
			if not title and timestamp in ('2021-11-10',):
				# not relevant
				continue
			if timestamp == '2022-12-15':
				dt += ', 15:45, Ravelijn 1501'
			if note.startswith('(From 11:00)'):
				dt += ', 11:00'
			if timestamp == '2023-04-12':
				bio = 'Kuan-Hsun Chen is an assistant professor in the Computer Architecture and Embedded Systems group at the University of Twente. From Aug. 2019 to Aug. 2021, he was a Postdoc at TU Dortmund University in Germany, where he also earned his Ph.D. degree in Computer Science. His research focus is mainly embedded system software. He has previously worked in many areas of computer systems, such as fault-tolerance, operating systems, emerging memory architectures, efficient tree-based ensemble inference, and worst-case timing analysis.'

			if dt.find('chaired by') > -1:
				chair = normalise_human(dt.split('chaired by ')[-1])
				dt = dt.split(', chaired by')[0]
			if note.find('Chaired by') > -1:
				chair = normalise_human(note.split('Chaired by ')[-1].replace(')',''))
				note = ''

			author = row[2]
			if author == 'Bob, Ömer and Lukas':
				author = 'Bob + Ömer Şakar + Lukas'
			if author == "Aamir Farooq & Vadim Zaytsev (Universiteit Twente)":
				author = 'Aamir Farooq (BSc TCS Research Project) + Vadim Zaytsev'
			author = normalise_human(author)

			if author.find('Holidays') > -1 or author.find('Cancelled') > -1 or author.find('Koningsdag') > -1 or author.find('Ascension day') > -1:
				continue

			if not chair:
				if row[9].startswith('Chaired by'):
					chair = normalise_human(row[9].split('Chaired by')[-1].strip())
				elif timestamp.startswith('2021'):
					if int(timestamp[5:7])<8:
						chair = normalise_human('Mohsen Safari')
					else:
						chair = normalise_human('Stefano')
				elif timestamp.startswith('2022'):
					chair = normalise_human('Stefano')
				elif timestamp.startswith('2023'):
					if int(timestamp[5:7])<8:
						chair = normalise_human('Stefano')
					else:
						chair = normalise_human('Nhat')

			# one time enhancements
			if timestamp == '2021-09-16':
				author += ' (MSc EmSys Capita Selecta)'
				sup = normalise_human('Vadim')

			if title.find('Joint work with:') > -1:
				a,b = title.split('Joint work with:')
				title = a.strip()
				joint = b.strip().replace(', ', ' + ')
			if abstract.find('Joint work with') > -1:
				a,b = abstract.split('Joint work with')
				abstract = a.strip()
				joint = b.strip().replace(', ', ' + ')
				if joint.endswith('.'):
					joint = joint[:-1]

			if note == 'Capita Selecta Student Marieke':
				note = "Master's student Capita Selecta supervised by Marieke"
			if note == "Student (supervised by Vadim)":
				sup = normalise_human('Vadim')
				note = ''
			if note == "Master's Student (supervised by Arnd)":
				author += ' (MSc CS Final Project)'
				sup = normalise_human('Arnd')
				note = ''
			if note.startswith("Master's student Capita Selecta supervised by"):
				author += ' (MSc CS Capita Selecta)'
				sup = normalise_human(note.split(' by ')[-1])
				note = ''
			if note == "PhD Student at Aarhus University, supervised by Jaco van de Pol":
				author += ' (Aarhus University)'
				sup = normalise_human('Jaco van de Pol')
				note = ''
			if note == 'Bachelor design project' or note == 'Bachelor students' and dt.startswith('2021-11-10'):
				author = normalise_human(author.replace(', ', ' + ')) + ' (BSc TCS Design Project)'
				note = ''

			if len(title) > 60 and not abstract:
				abstract = title
				title = note
				note = ''
			if not bio and len(note) > 40:
				bio = note
				note = ''

			# one time double fix
			if timestamp == '2021-11-04':
				sup = normalise_human('Arend') # not Arnd
				author = author.replace('Aanstroot', 'Aanstoot') # another misspelling
				link = 'https://www.utwente.nl/en/eemcs/fmt/neo-group-colloquium/2021/11/197534/using-an-api-for-groove-in-different-use-cases + https://purl.utwente.nl/essays/92857 + https://groove.cs.utwente.nl/'

			if not link:
				link = link_usual_suspects(title.lower(), abstract.lower())
			if title.endswith('.'):
				title = title[:-1]
			if note:
				print(f'[NOTE] {note}')

			ris.write(f'TY  - ADVS\n')
			ris.write(f'DS  - Stefano’s archive spreadsheet\n')
			ris.write(f'DA  - {dt}\n')
			if title:
				ris.write(f'TI  - {title}\n')
			if row[2]:
				ris.write(f'AU  - {author}\n')
			if abstract:
				ris.write(f'AB  - {normalise_abstract(abstract)}\n')
			if sup:
				ris.write(f'A2  - {sup}\n')
			if joint:
				ris.write(f'A3  - {joint}\n')
			if chair:
				ris.write(f'ED  - {chair}\n')
			if note:
				ris.write(f'C1  - {note}\n')
			if bio:
				ris.write(f'C2  - {normalise_abstract(bio)}\n')
			if link:
				ris.write(f'LK  - {link}\n')
			ris.write(f'ER  - \n')
			ris.write('\n')
