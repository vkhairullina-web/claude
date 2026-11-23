# -*- coding: utf-8 -*-
import json, sys, glob

FIX = {
'al': [
 ("jeton vetëm në Lushnje", "jeton vetëm në Lushnjë"),
 ('"185": "Vjollca Aliu"', '"185": "Vjollca Alia"'),
 ('"181": "Mirela Hoxha"', '"181": "Mirela Toska"'),
 ('"199": "Shpresa Lleshi"', '"199": "Lindita Lleshi"'),
 ("Kronika Mjekësore Europiane", "Kronika Mjekësore Evropiane"),
 ("Kronikën Mjekësore Europiane", "Kronikën Mjekësore Evropiane"),
 ("Botim europian", "Botim evropian"),
 ("EUROPA · MMXXIII", "EVROPA · MMXXIII"),
 ("në Europë", "në Evropë"),
 ("tregun europian", "tregun evropian"),
 ("bimë europiane", "bimë evropiane"),
 ("në Europë janë studiuar", "në Evropë janë studiuar"),
 ("standardit europian", "standardit evropian"),
 ("mjekësinë popullore europiane", "mjekësinë popullore evropiane"),
 ("standardet moderne europiane", "standardet moderne evropiane"),
 ("kolegët e mi europianë", "kolegët e mi evropianë"),
 ("të gjithë Europës", "të gjithë Evropës"),
 ("u soll në Europë", "u soll në Evropë"),
 ("Vizitova ambulanca", "Vizitova qendra shëndetësore"),
 ("22 ambulanca në provincë", "22 qendra shëndetësore në rrethe"),
],
'mk': [
 ("Нарачав 3 кутии — за жена ми, за свекрвата", "Нарачав 3 кутии — за жена ми, за тештата"),
 ("Се надевам дека уште има. Свеќрвата", "Се надевам дека уште има. Свекрвата"),
 ("проф. д-р Горан Петровски", "проф. д-р Димитар Стефановски"),
 ('"58": "Весна С., 65 години', '"58": "Лилјана С., 65 години'),
 ('"159": "Број по ред:"', '"159": "Реден број:"'),
 ('"162": "Број по ред:"', '"162": "Реден број:"'),
 ('"173": "Име и фамилија"', '"173": "Име и презиме"'),
 ("матурската прослава на своите внуци", "матурската вечер на своите внуци"),
 ("матурската прослава на внукот", "матурската вечер на внукот"),
 ("свадбите и матурските прослави", "свадбите и матурските вечери"),
 ("свадбите, матурските прослави", "свадбите, матурските вечери"),
 ("Пазарот ми го прави некој друг.", "Пазар ми носи соседката."),
 ("Јас сум во Германија.", "Јас сум во Швајцарија."),
],
'rs': [
 ("za mamu, za taštu i 2 za sebe", "za mamu, za svekrvu i 2 za sebe"),
 ("Moja tašta godinama živi", "Moja svekrva godinama živi"),
 ('"207": "Snežana Mitrović"', '"207": "Gordana Mitrović"'),
 ("prof. dr Dragan Jovanović", "prof. dr Dušan Milosavljević"),
 ("Pijacu mi obavlja neko drugi.", "Na pijacu mi ide komšinica."),
 ("Ćerka radi u Nemačkoj.", "Ćerka radi u Austriji."),
 ("Naručila sam i za susedu od 73 godine", "Naručila sam i za komšinicu od 73 godine"),
 ("susedi nisu videli ništa", "komšije nisu videle ništa"),
 ('"52": "— Zorica P., 76 godina, Kragujevac"', '"52": "— Zorica P., 76 godina, Leskovac"'),
 ("Subotica, Čačak.", "Subotica, Leskovac."),
 ("maturske proslave svojih unuka", "maturski ples svojih unuka"),
 ("na maturu svog unuka", "na maturski ples svog unuka"),
 ("svadbi i matura po tome", "svadbi i maturskih plesova po tome"),
 ("uzmu svadbe, mature i unuke", "uzmu svadbe, maturske plesove i unuke"),
 ("neću moći da odem na maturu svog unuka", "neću moći da odem na maturski ples svog unuka"),
],
'bg': [
 ("Половината от пенсията ми отива за тях", "Половината от заплатата ми отива за тях"),
 ("за жена ми, за свекърва ми и за сестра ми", "за жена ми, за тъща ми и за сестра ми"),
 ("проф. д-р Георги Петров", "проф. д-р Богомил Калчев"),
 ("Русе, учителка в пенсия", "Русе, пенсионирана учителка"),
 ("Пазара ми го прави друг.", "Пазара ми го върши съседката."),
 ("КРАЙ ЛИЦЗЯН", "КРАЙ ЛИДЖАНГ"),
 ("Аз съм в Германия.", "Аз съм в Италия."),
 ("Институт за биомедицински изследвания", "Институт по биомедицински изследвания"),
 ("Института за биомедицински изследвания", "Института по биомедицински изследвания"),
 ("Институтът за биомедицински изследвания", "Институтът по биомедицински изследвания"),
 ("абитуриентския бал на внуците си", "абитуриентското тържество на внуците си"),
 ("абитуриентския бал на внука си", "абитуриентското тържество на внука си"),
 ("сватбите и баловете според", "сватбите и абитуриентските тържества според"),
 ("сватбите, баловете и внуците", "сватбите, абитуриентските тържества и внуците"),
],
'hr': [
 ("Pola mirovine mi ide na njih", "Pola plaće mi ide na njih"),
 ("za mamu, za punicu i 2 za sebe", "za mamu, za svekrvu i 2 za sebe"),
 ("Moja punica godinama živi", "Moja svekrva godinama živi"),
 ("prof. dr. Ivan Marković", "prof. dr. sc. Krešimir Antolić"),
 ('"193": "Zorica Vuković"', '"193": "Zdenka Vuković"'),
 ('"199": "Milka Šimić"', '"199": "Marica Šimić"'),
 ('"209": "Štefica Lukić"', '"209": "Štefica Posavec"'),
 ("maloj privatnoj klinici u centru Zagreba", "maloj privatnoj poliklinici u centru Zagreba"),
 ("pacijenticu u klinici u Zagrebu", "pacijenticu u poliklinici u Zagrebu"),
 ("domove za starije, sela", "domove za starije i nemoćne, sela"),
 ("Namirnice mi kupuje drugi.", "Namirnice mi kupuje susjeda."),
 ("Ja sam u Njemačkoj.", "Ja sam u Irskoj."),
 ("96,2%", "96,2 %"), ("94,7%", "94,7 %"), ("98,1%", "98,1 %"), ("87,3%", "87,3 %"),
 ("91,5%", "91,5 %"), ("89,4%", "89,4 %"), ("93,8%", "93,8 %"), ("95,6%", "95,6 %"),
 ('"129": "97%"', '"129": "97 %"'), ("94,3%", "94,3 %"),
 ("Pokriva 100% preporučenoga", "Pokriva 100 % preporučenoga"),
 ("popust doseže do 50%", "popust doseže do 50 %"),
 ("popust do 50%, ali program", "popust do 50 %, ali program"),
 ('"166": "Za popust od 50%"', '"166": "Za popust od 50 %"'),
 ("100% prirodna formula", "100 % prirodna formula"),
],
'lv': [
 ("Puse pensijas aiziet tiem", "Puse algas aiziet tiem"),
 ("mammai, sievasmātei un 2 sev", "mammai, vīramātei un 2 sev"),
 ("Mana sievasmāte gadiem dzīvo", "Mana vīramāte gadiem dzīvo"),
 ("profesors Dr. med. Jānis Ozoliņš", "profesors Ervīns Strazdiņš, Dr. med."),
 ("prof. Dr. med. Jānis Ozoliņš", "profesors Ervīns Strazdiņš, Dr. med."),
 ("Juņņaņā", "Juņnaņā"), ("Juņņaņas", "Juņnaņas"), ("Juņņaņa", "Juņnaņa"),
 ("Jelgava, Jūrmala, Rēzekne", "Jelgava, Ventspils, Rēzekne"),
 ("Pati nokāpju uz tirgu.", "Pati aizeju uz tirgu."),
 ("6500 kilometrus no mājām", "8000 kilometrus no mājām"),
 ("Četras līdz astoņas autiņbiksītes dienā", "Četras līdz astoņas pieaugušo autiņbiksītes dienā"),
 ("ĶIRURĢISKS TĪKLIŅŠ — VAI AUTIŅBIKSĪTES.", "ĶIRURĢISKS TĪKLIŅŠ — VAI PIEAUGUŠO AUTIŅBIKSĪTES."),
 ("Es esmu Anglijā.", "Es esmu Īrijā."),
 ("22 ārstu prakses ārpus Rīgas", "22 ģimenes ārstu prakses ārpus Rīgas"),
 ("Ārsts teica tikai", "Ģimenes ārsts teica tikai"),
],
}

for geo, pairs in FIX.items():
    files = sorted(glob.glob('geo6/%s-*.json' % geo))
    blob = {f: open(f, encoding='utf-8').read() for f in files}
    missed = []
    for a, b in pairs:
        hits = sum(blob[f].count(a) for f in files)
        if hits == 0:
            missed.append(a)
            continue
        for f in files:
            blob[f] = blob[f].replace(a, b)
    for f in files:
        open(f, 'w', encoding='utf-8').write(blob[f])
        json.load(open(f, encoding='utf-8'))
    print('%s: применено %d/%d' % (geo, len(pairs) - len(missed), len(pairs)))
    for m in missed:
        print('   НЕ НАЙДЕНО:', m[:70])
