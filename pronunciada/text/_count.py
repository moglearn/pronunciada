"""How languages count: cardinal numbers as words, for the languages read by rules (_rules.py).

A table is a string of `base text` entries, the largest base that fits being used, or `=number text` for
one number that does not follow. In the text, < is how many times the base goes in and > what is left
over; `exact, with something left over` when the two differ; (a|b) are choices, the usual one first.
"""
from __future__ import annotations

import functools
import re
from collections.abc import Sequence

MOST = 64

COUNT = {
    "nl": "0 nul;1 (een|één);2 twee;3 drie;4 vier;5 vijf;6 zes;7 zeven;8 acht;9 negen;10 tien;11 elf;12 twaalf;"
        "13 dertien;14 veertien;15 vijftien;16 zestien;17 zeventien;18 achttien;19 negentien;"
        "20 twintig, > en twintig;30 dertig, > en dertig;40 veertig, > en veertig;50 vijftig, > en vijftig;"
        "60 zestig, > en zestig;70 zeventig, > en zeventig;80 tachtig, > en tachtig;"
        "90 negentig, > en negentig;100 honderd;200 < honderd;1000 duizend;2000 < duizend;1000000 < miljoen;"
        "1000000000 < miljard",
    "sv": "0 noll;1 (ett|en);2 två;3 tre;4 fyra;5 fem;6 sex;7 sju;8 åtta;9 nio;10 tio;11 elva;12 tolv;"
        "13 tretton;14 fjorton;15 femton;16 sexton;17 sjutton;18 arton;19 nitton;20 (tjugo|tjugi);"
        "30 (trettio|tretti);40 (förtio|förti);50 (femtio|femti);60 (sextio|sexti);70 (sjuttio|sjutti);"
        "80 (åttio|åtti);90 (nittio|nitti);100 (hundra|ett hundra);200 < hundra;1000 (tusen|ett tusen);"
        "2000 < tusen;1000000 en miljon;2000000 < miljoner;1000000000 en miljard;2000000000 < miljarder",
    "da": "0 nul;1 (en|et);2 to;3 tre;4 fire;5 fem;6 seks;7 syv;8 otte;9 ni;10 ti;11 elleve;12 tolv;13 tretten;"
        "14 fjorten;15 femten;16 seksten;17 sytten;18 atten;19 nitten;20 tyve, > og tyve;"
        "30 tredive, > og tredive;40 fyrre, > og fyrre;50 halvtreds, > og halvtreds;"
        "60 (tres|treds), > og (tres|treds);70 halvfjerds, > og halvfjerds;80 firs, > og firs;"
        "90 halvfems, > og halvfems;100 (hundrede|et hundrede), (hundrede|et hundrede) (og|) >;"
        "200 < hundrede, < hundrede (og|) >;1000 (tusind|et tusind), (tusind|et tusind) (|og) >;"
        "2000 < tusind, < tusind (|og) >;1000000 en million;2000000 < millioner",
    "nb": "0 null;1 (en|ett|én);2 to;3 tre;4 fire;5 fem;6 seks;7 (sju|syv);8 åtte;9 ni;10 ti;11 elleve;12 tolv;"
        "13 tretten;14 fjorten;15 femten;16 seksten;17 sytten;18 atten;19 nitten;20 (tjue|tyve);"
        "30 (tretti|tredve);40 førti;50 femti;60 seksti;70 sytti;80 åtti;90 nitti;"
        "100 (hundre|ett hundre), (hundre|ett hundre) og >;200 < hundre, < hundre og >;"
        "1000 (tusen|ett tusen), (tusen|ett tusen) (|og) >;2000 < tusen, < tusen (|og) >;1000000 en million;"
        "2000000 < millioner",
    "pl": "0 zero;1 (jeden|jedna|jedno);2 (dwa|dwie|dwóch);3 (trzy|trzech);4 (cztery|czterech);5 (pięć|pięciu);"
        "6 (sześć|sześciu);7 (siedem|siedmiu);8 (osiem|ośmiu);9 (dziewięć|dziewięciu);"
        "10 (dziesięć|dziesięciu);11 (jedenaście|jedenastu);12 (dwanaście|dwunastu);13 (trzynaście|trzynastu);"
        "14 (czternaście|czternastu);15 (piętnaście|piętnastu);16 (szesnaście|szesnastu);"
        "17 (siedemnaście|siedemnastu);18 (osiemnaście|osiemnastu);19 (dziewiętnaście|dziewiętnastu);"
        "20 (dwadzieścia|dwudziestu);30 (trzydzieści|trzydziestu);40 (czterdzieści|czterdziestu);"
        "50 (pięćdziesiąt|pięćdziesięciu);60 (sześćdziesiąt|sześćdziesięciu);"
        "70 (siedemdziesiąt|siedemdziesięciu);80 (osiemdziesiąt|osiemdziesięciu);"
        "90 (dziewięćdziesiąt|dziewięćdziesięciu);100 (sto|stu);200 (dwieście|dwustu);300 (trzysta|trzystu);"
        "400 (czterysta|czterystu);500 pięćset;600 sześćset;700 siedemset;800 osiemset;900 dziewięćset;"
        "1000 (tysiąc|tysiąca);2000 < (tysiące|tysięcy);5000 < tysięcy;1000000 milion;"
        "2000000 < (miliony|milionów);5000000 < milionów",
    "cs": "0 nula;1 (jedna|jeden|jedno);2 (dva|dvě|dvou);3 (tři|tří);4 (čtyři|čtyř);5 (pět|pěti);6 (šest|šesti);"
        "7 (sedm|sedmi);8 (osm|osmi);9 (devět|devíti);10 (deset|deseti);11 (jedenáct|jedenácti);"
        "12 (dvanáct|dvanácti);13 (třináct|třinácti);14 (čtrnáct|čtrnácti);15 (patnáct|patnácti);"
        "16 (šestnáct|šestnácti);17 (sedmnáct|sedmnácti);18 (osmnáct|osmnácti);19 (devatenáct|devatenácti);"
        "20 (dvacet|dvaceti);30 (třicet|třiceti);40 (čtyřicet|čtyřiceti);50 (padesát|padesáti);"
        "60 (šedesát|šedesáti);70 (sedmdesát|sedmdesáti);80 (osmdesát|osmdesáti);90 (devadesát|devadesáti);"
        "100 (sto|sta);200 (dvě stě|dvou set);300 < (sta|set);500 < set;1000 (tisíc|tisíce);"
        "2000 < (tisíc|tisíce);1000000 (milion|jeden milion);2000000 < (milionů|miliony)",
    "uk": "0 нуль;1 (один|одна|одне);2 (два|дві|двох);3 (три|трьох);4 (чотири|чотирьох);5 (п'ять|п'яти);"
        "6 (шість|шести);7 (сім|семи);8 (вісім|восьми);9 (дев'ять|дев'яти);10 (десять|десяти);11 одинадцять;"
        "12 дванадцять;13 тринадцять;14 чотирнадцять;15 п'ятнадцять;16 шістнадцять;17 сімнадцять;"
        "18 вісімнадцять;19 дев'ятнадцять;20 двадцять;30 тридцять;40 сорок;50 п'ятдесят;60 шістдесят;"
        "70 сімдесят;80 вісімдесят;90 дев'яносто;100 (сто|ста);200 двісті;300 триста;400 чотириста;"
        "500 п'ятсот;600 шістсот;700 сімсот;800 вісімсот;900 дев'ятсот;1000 (тисяча|одна тисяча|тисячі);"
        "2000 < (тисячі|тисяч);5000 < (тисяч|тисячі);1000000 (мільйон|один мільйон);"
        "2000000 < (мільйони|мільйонів)",
    "ro": "0 zero;1 (unu|una|un|o);2 (doi|două);3 trei;4 patru;5 cinci;6 șase;7 șapte;8 opt;9 nouă;10 zece;"
        "11 unsprezece;12 (doisprezece|douăsprezece);13 treisprezece;14 paisprezece;15 cincisprezece;"
        "16 șaisprezece;17 șaptesprezece;18 optsprezece;19 nouăsprezece;20 douăzeci, douăzeci și >;"
        "30 treizeci, treizeci și >;40 patruzeci, patruzeci și >;50 cincizeci, cincizeci și >;"
        "60 șaizeci, șaizeci și >;70 șaptezeci, șaptezeci și >;80 optzeci, optzeci și >;"
        "90 nouăzeci, nouăzeci și >;100 (o|una) sută;200 < sute;1000 o mie;2000 < mii;1000000 un milion;"
        "2000000 < milioane",
    "ca": "0 zero;1 (un|una|u);2 (dos|dues);3 tres;4 quatre;5 cinc;6 sis;7 set;8 (vuit|huit);9 nou;10 deu;"
        "11 onze;12 dotze;13 tretze;14 catorze;15 quinze;16 setze;17 (disset|desset);18 (divuit|dihuit);"
        "19 (dinou|denou);20 vint, vint i >;30 trenta;40 quaranta;50 cinquanta;60 seixanta;70 setanta;"
        "80 (vuitanta|huitanta);90 noranta;100 cent;200 (dos cents|dues centes);300 < (cents|centes);1000 mil;"
        "2000 < mil;1000000 un milió;2000000 < milions",
    "el": "0 μηδέν;1 (ένα|ένας|μία|μια);2 δύο;3 (τρία|τρεις|τριών);4 (τέσσερα|τέσσερις|τεσσάρων);5 πέντε;6 έξι;"
        "7 (επτά|εφτά);8 (οκτώ|οχτώ);9 (εννέα|εννιά);10 δέκα;11 έντεκα;12 δώδεκα;13 (δεκατρία|δεκατρείς);"
        "14 (δεκατέσσερα|δεκατέσσερις);15 δεκαπέντε;16 (δεκαέξι|δεκάξι);17 (δεκαεπτά|δεκαεφτά);"
        "18 (δεκαοκτώ|δεκαοχτώ);19 (δεκαεννέα|δεκαεννιά);20 είκοσι;30 τριάντα;40 σαράντα;50 πενήντα;60 εξήντα;"
        "70 εβδομήντα;80 ογδόντα;90 ενενήντα;100 εκατό, εκατόν >;200 (διακόσια|διακόσιες|διακόσιοι);"
        "300 (τριακόσια|τριακόσιες|τριακόσιοι);400 (τετρακόσια|τετρακόσιες|τετρακόσιοι);"
        "500 (πεντακόσια|πεντακόσιες|πεντακόσιοι);600 (εξακόσια|εξακόσιες|εξακόσιοι);"
        "700 (επτακόσια|εφτακόσια|επτακόσιες);800 (οκτακόσια|οχτακόσια|οκτακόσιες);"
        "900 (εννιακόσια|εννεακόσια|εννιακόσιες);1000 (χίλια|χίλιες|χίλιοι);2000 < χιλιάδες;"
        "1000000 ένα εκατομμύριο;2000000 < εκατομμύρια;1000000000 ένα δισεκατομμύριο;"
        "2000000000 < δισεκατομμύρια",
    "tr": "0 sıfır;1 bir;2 iki;3 üç;4 dört;5 beş;6 altı;7 yedi;8 sekiz;9 dokuz;10 on;20 yirmi;30 otuz;40 kırk;"
        "50 elli;60 altmış;70 yetmiş;80 seksen;90 doksan;100 yüz;200 < yüz;1000 bin;2000 < bin;"
        "1000000 < milyon;1000000000 < milyar",
    "hu": "0 nulla;1 egy;2 (kettő|két);3 három;4 négy;5 öt;6 hat;7 hét;8 nyolc;9 kilenc;10 tíz, tizen >;"
        "20 húsz, huszon >;30 harminc;40 negyven;50 ötven;60 hatvan;70 hetven;80 nyolcvan;90 kilencven;"
        "100 (száz|egy száz);200 < száz;1000 (ezer|egy ezer);2000 < ezer;1000000 egy millió;2000000 < millió;"
        "1000000000 egy milliárd;2000000000 < milliárd",
    "fi": "0 nolla;1 yksi;2 kaksi;3 kolme;4 neljä;5 viisi;6 kuusi;7 seitsemän;8 kahdeksan;9 yhdeksän;"
        "10 kymmenen, > toista;20 < kymmentä;100 sata;200 < sataa;1000 tuhat;2000 < tuhatta;1000000 miljoona;"
        "2000000 < miljoonaa",
    "th": "0 ศูนย์;1 หนึ่ง;2 สอง;3 สาม;4 สี่;5 ห้า;6 หก;7 เจ็ด;8 แปด;9 เก้า;10 สิบ;20 ยี่ สิบ;30 < สิบ;"
        "100 (หนึ่ง|) ร้อย;200 < ร้อย;1000 (หนึ่ง|) พัน;2000 < พัน;10000 (หนึ่ง|) หมื่น;20000 < หมื่น;"
        "100000 (หนึ่ง|) แสน;200000 < แสน;1000000 < ล้าน",
    "vi": "0 không;1 một;2 hai;3 ba;4 bốn;5 năm;6 sáu;7 bảy;8 tám;9 chín;10 mười;=15 mười lăm;20 < mươi;"
        "100 < trăm;1000 < (nghìn|ngàn);1000000 < triệu;1000000000 < tỷ",
    "id": "0 (nol|kosong);1 satu;2 dua;3 tiga;4 empat;5 lima;6 enam;7 tujuh;8 delapan;9 sembilan;10 sepuluh;"
        "11 sebelas;12 dua belas;13 tiga belas;14 empat belas;15 lima belas;16 enam belas;17 tujuh belas;"
        "18 delapan belas;19 sembilan belas;20 < puluh;100 seratus;200 < ratus;1000 seribu;2000 < ribu;"
        "1000000 < juta;1000000000 < miliar",
    "sw": "0 sifuri;1 (moja|mmoja);2 (mbili|wawili);3 (tatu|watatu);4 (nne|wanne);5 (tano|watano);6 sita;7 saba;"
        "8 (nane|wanane);9 tisa;10 kumi, kumi na >;20 ishirini, ishirini na >;30 thelathini, thelathini na >;"
        "40 arobaini, arobaini na >;50 hamsini, hamsini na >;60 sitini, sitini na >;70 sabini, sabini na >;"
        "80 themanini, themanini na >;90 tisini, tisini na >;100 mia (moja|), mia (moja|) (na|) >;"
        "200 mia <, mia < (na|) >;1000 elfu (moja|), elfu (moja|) (na|) >;2000 elfu <, elfu < (na|) >;"
        "1000000 milioni <",
}

JOINED = ()        # written as one word
FIX = {'th': [('สิบ หนึ่ง\\b', 'สิบ เอ็ด')],
 'el': [('\\b(ένα|ένας|μία|μια) χιλιάδες', 'μία χιλιάδες'),
        ('(τρία|τριών) χιλιάδες', 'τρεις χιλιάδες'),
        ('(τέσσερα|τεσσάρων) χιλιάδες', 'τέσσερις χιλιάδες')],
 'ca': [('\\b(una|u) (mil|milions)', 'un \\2')],
 'ro': [('\\b(doi) (sute|mii|milioane)', 'două \\2'),
        ('(zeci|zeci și \\w+|sut[ăe]) (mii|milioane)', '\\1 de \\2')],
 'vi': [('mươi năm\\b', 'mươi lăm'), ('mươi một\\b', 'mươi mốt')]}

# what is said for the decimal mark, for a sign and for a short unit after a number, and short forms
AROUND = {'nl': {'point': 'komma',
        'sign': {'%': 'procent',
                 '°': 'graden',
                 '°C': 'graden celsius',
                 '°F': 'graden fahrenheit',
                 '$': 'dollar',
                 '€': 'euro',
                 '£': 'pond'},
        'unit': {'km': 'kilometer',
                 'm': 'meter',
                 'cm': 'centimeter',
                 'mm': 'millimeter',
                 'kg': 'kilogram',
                 'g': 'gram',
                 'l': 'liter',
                 'u': 'uur',
                 'km2': 'vierkante kilometer',
                 'm2': 'vierkante meter'},
        'short': {'dhr': 'de heer',
                  'mevr': 'mevrouw',
                  'dr': 'dokter',
                  'bijv': 'bijvoorbeeld',
                  'enz': 'enzovoort',
                  'nr': 'nummer',
                  '&': 'en'}},
 'sv': {'point': 'komma',
        'sign': {'%': 'procent',
                 '°': 'grader',
                 '°C': 'grader celsius',
                 '°F': 'grader fahrenheit',
                 '$': 'dollar',
                 '€': 'euro',
                 '£': 'pund'},
        'unit': {'km': 'kilometer',
                 'm': 'meter',
                 'cm': 'centimeter',
                 'mm': 'millimeter',
                 'kg': 'kilo',
                 'g': 'gram',
                 'l': 'liter',
                 'h': 'timmen',
                 'tim': 'timmen',
                 'km2': 'kvadratkilometer',
                 'm2': 'kvadratmeter'},
        'short': {'dr': 'doktor',
                  'nr': 'nummer',
                  'kl': 'klockan',
                  'bl.a': 'bland annat',
                  't.ex': 'till exempel',
                  'osv': 'och så vidare',
                  '&': 'och'}},
 'da': {'point': 'komma',
        'sign': {'%': 'procent', '°': 'grader', '°C': 'grader', '°F': 'grader', '$': 'dollar', '€': 'euro'},
        'unit': {'km': 'kilometer',
                 'm': 'meter',
                 'cm': 'centimeter',
                 'mm': 'millimeter',
                 'kg': 'kilo',
                 'h': 'timen',
                 'km2': 'kvadrat kilometer',
                 'm2': 'kvadrat meter'},
        'short': {'&': 'og',
                  'kl': 'klokken',
                  'bl.a': 'blandt andet',
                  'f.eks': 'for eksempel',
                  'osv': 'og så videre',
                  'nr': 'nummer',
                  'dr': 'doktor'}},
 'nb': {'point': 'komma',
        'sign': {'%': 'prosent', '°': 'grader', '°C': 'grader', '°F': 'grader', '$': 'dollar', '€': 'euro'},
        'unit': {'km': 'kilometer',
                 'm': 'meter',
                 'cm': 'centimeter',
                 'mm': 'millimeter',
                 'kg': 'kilo',
                 'h': 'timen',
                 'km2': 'kvadrat kilometer',
                 'm2': 'kvadrat meter'},
        'short': {'&': 'og',
                  'kl': 'klokka',
                  'bl.a': 'blant annet',
                  'f.eks': 'for eksempel',
                  'osv': 'og så videre',
                  'nr': 'nummer',
                  'dr': 'doktor'}},
 'pl': {'point': 'przecinek',
        'sign': {'%': 'procent', '°': 'stopni', '°C': 'stopni', '°F': 'stopni', '$': 'dolarów', '€': 'euro'},
        'unit': {'km': 'kilometrów',
                 'm': 'metrów',
                 'cm': 'centymetrów',
                 'mm': 'milimetrów',
                 'kg': 'kilogramów',
                 'h': 'godzinę',
                 'km2': 'kilometrów kwadratowych',
                 'm2': 'metrów kwadratowych'},
        'short': {'&': 'i', 'dr': 'doktor', 'np': 'na przykład', 'itd': 'i tak dalej', 'nr': 'numer'}},
 'cs': {'point': 'celá',
        'sign': {'%': 'procent',
                 '°': 'stupňů',
                 '°C': 'stupňů celsia',
                 '°F': 'stupňů fahrenheita',
                 '$': 'dolarů',
                 '€': 'eur',
                 'Kč': 'korun'},
        'unit': {'km': 'kilometrů',
                 'm': 'metrů',
                 'cm': 'centimetrů',
                 'mm': 'milimetrů',
                 'kg': 'kilogramů',
                 'g': 'gramů',
                 'h': 'hodinu',
                 'km2': 'kilometrů čtverečních'},
        'short': {'&': 'a', 'č': 'číslo', 'tzv': 'takzvaný'}},
 'uk': {'point': 'кома',
        'sign': {'%': 'відсотків', '°': 'градусів', '°C': 'градусів', '°F': 'градусів', '$': 'доларів', '€': 'євро'},
        'unit': {'km': 'кілометрів',
                 'm': 'метрів',
                 'cm': 'сантиметрів',
                 'mm': 'міліметрів',
                 'kg': 'кілограмів',
                 'h': 'годину',
                 'km2': 'квадратних кілометрів',
                 'm2': 'квадратних метрів'},
        'short': {'&': 'і'}},
 'ro': {'point': 'virgulă',
        'sign': {'%': 'la sută', '°': 'grade', '°C': 'grade', '°F': 'grade', '$': 'dolari', '€': 'euro'},
        'unit': {'km': 'kilometri',
                 'm': 'metri',
                 'cm': 'centimetri',
                 'mm': 'milimetri',
                 'kg': 'kilograme',
                 'h': 'oră',
                 'km2': 'kilometri pătrați',
                 'm2': 'metri pătrați'},
        'short': {'&': 'și', 'dl': 'domnul', 'dna': 'doamna', 'dr': 'doctor', 'etc': 'etcetera', 'nr': 'numărul'}},
 'ca': {'point': 'coma',
        'sign': {'%': 'per cent', '°': 'graus', '°C': 'graus', '°F': 'graus', '$': 'dòlars', '€': 'euros'},
        'unit': {'km': 'quilòmetres',
                 'm': 'metres',
                 'cm': 'centímetres',
                 'mm': 'mil·límetres',
                 'kg': 'quilos',
                 'h': 'hora',
                 'km2': 'quilòmetres quadrats',
                 'm2': 'metres quadrats'},
        'short': {'&': 'i', 'sr': 'senyor', 'sra': 'senyora', 'dr': 'doctor', 'etc': 'etcètera'}},
 'el': {'point': 'κόμμα',
        'sign': {'%': 'τοις εκατό', '°': 'βαθμοί', '°C': 'βαθμοί', '°F': 'βαθμοί', '$': 'δολάρια', '€': 'ευρώ'},
        'unit': {'km': 'χιλιόμετρα',
                 'm': 'μέτρα',
                 'cm': 'εκατοστά',
                 'mm': 'χιλιοστά',
                 'kg': 'κιλά',
                 'h': 'ώρες',
                 'km2': 'τετραγωνικά χιλιόμετρα',
                 'm2': 'τετραγωνικά μέτρα'},
        'short': {'&': 'και',
                  'κ': 'κύριος',
                  'κα': 'κυρία',
                  'π.χ': 'παραδείγματος χάριν|προ χριστού',
                  'μ.χ': 'μετά χριστόν',
                  'κ.λπ': 'και λοιπά'}},
 'tr': {'point': 'virgül',
        'sign': {'°': 'derece',
                 '°C': 'derece',
                 '°F': 'fahrenhayt',
                 '$': 'dolar',
                 '€': 'avro',
                 '£': 'sterlin',
                 '₺': 'lira'},
        'unit': {'km': 'kilometre',
                 'm': 'metre',
                 'cm': 'santimetre',
                 'mm': 'milimetre',
                 'kg': 'kilogram',
                 'g': 'gram',
                 'km2': 'kilometrekare',
                 'm2': 'metrekare'},
        'short': {'dr': 'doktor', 'vb': 've benzeri', '&': 've'}},
 'hu': {'point': 'egész',
        'sign': {'%': 'százalék', '°': 'fok', '°C': 'fok', '°F': 'fok', '$': 'dollár', '€': 'euró'},
        'unit': {'km': 'kilométer',
                 'm': 'méter',
                 'cm': 'centiméter',
                 'mm': 'milliméter',
                 'kg': 'kilogramm',
                 'h': 'óra',
                 'km2': 'négyzet kilométer',
                 'm2': 'négyzet méter'},
        'short': {'&': 'és', 'dr': 'doktor', 'stb': 'és a többi', 'kb': 'körülbelül', 'pl': 'például'}},
 'fi': {'point': 'pilkku',
        'sign': {'%': 'prosenttia', '°': 'astetta', '°C': 'astetta', '°F': 'astetta', '$': 'dollaria', '€': 'euroa'},
        'unit': {'km': 'kilometriä',
                 'm': 'metriä',
                 'cm': 'senttimetriä',
                 'mm': 'millimetriä',
                 'kg': 'kilogrammaa',
                 'h': 'tunnissa',
                 'km2': 'neliö kilometriä',
                 'm2': 'neliö metriä'},
        'short': {'&': 'ja'}},
 'th': {'point': 'จุด',
        'sign': {'%': 'เปอร์เซ็นต์',
                 '°': 'องศา',
                 '°C': 'องศา',
                 '°F': 'องศา',
                 '$': 'ดอลลาร์',
                 '€': 'ยูโร',
                 '฿': 'บาท'},
        'unit': {'km': 'กิโลเมตร',
                 'm': 'เมตร',
                 'cm': 'เซนติเมตร',
                 'mm': 'มิลลิเมตร',
                 'kg': 'กิโลกรัม',
                 'h': 'ชั่วโมง',
                 'km2': 'ตาราง กิโลเมตร',
                 'm2': 'ตาราง เมตร'},
        'short': {'&': 'และ'}},
 'vi': {'point': 'phẩy',
        'sign': {'%': 'phần trăm', '°': 'độ', '°C': 'độ xê', '°F': 'độ ép', '$': 'đô la', '€': 'ơ rô', '£': 'bảng'},
        'unit': {'km': 'ki lô mét',
                 'm': 'mét',
                 'cm': 'xăng ti mét',
                 'mm': 'mi li mét',
                 'kg': 'ki lô gam',
                 'km2': 'ki lô mét vuông',
                 'm2': 'mét vuông',
                 'h': 'giờ'},
        'short': {'&': 'và'}},
 'id': {'point': 'koma',
        'sign': {'%': 'persen',
                 '°': 'derajat',
                 '°C': 'derajat celsius',
                 '°F': 'derajat fahrenheit',
                 '$': 'dolar',
                 'Rp': 'rupiah',
                 '€': 'euro'},
        'unit': {'km': 'kilometer',
                 'm': 'meter',
                 'cm': 'sentimeter',
                 'mm': 'milimeter',
                 'kg': 'kilogram',
                 'g': 'gram',
                 'km2': 'kilometer persegi'},
        'short': {'&': 'dan'}},
 'sw': {'point': 'nukta',
        'sign': {'%': 'asilimia', '°': 'digrii', '$': 'dola', '€': 'euro'},
        'unit': {'km': 'kilomita', 'm': 'mita', 'kg': 'kilo'},
        'short': {'&': 'na'}}}


@functools.lru_cache(maxsize=None)
def _rules(language: str) -> tuple[list[tuple[int, str, str]], dict[int, str]]:
    out, single = [], {}
    for entry in COUNT[language].split(";"):
        base, text = entry.strip().split(" ", 1)
        if base[0] == "=":
            single[int(base[1:])] = text
            continue
        exact, _, rest = text.partition(", ")
        out.append((int(base), exact, rest or (exact + (">" if language in JOINED else " >"))))
    return out, single


def _choices(text: str) -> list[str]:
    """ "a (b|c)" -> ["a b", "a c"]"""
    parts = re.split(r"\(([^)]*)\)", text)
    return _mix([p.split("|") if i % 2 else [p] for i, p in enumerate(parts)], "")


def _mix(parts: Sequence[Sequence[str]], glue: str = " ", most: int = MOST) -> list[str]:
    """Every combination of one choice per part, those nearest the front of their lists first."""
    parts = [list(dict.fromkeys(p)) for p in parts]
    out = [((), 0)]
    for p in parts:
        out = sorted(((c + (x,), rank + k) for c, rank in out for k, x in enumerate(p)), key=lambda z: z[1])[:most]
    return list(dict.fromkeys(" ".join(glue.join(c).split()) for c, _ in out))


@functools.lru_cache(maxsize=4096)
def count(n: int, language: str, most: int = 12) -> tuple[str, ...]:
    """The number in words, likeliest first."""
    rules, single = _rules(language)
    if n in single:
        return tuple(_choices(single[n]))
    base, exact, rest = max((r for r in rules if r[0] <= n), key=lambda r: r[0])
    power = 10 ** (len(str(base)) - 1)
    times, left = divmod(n, power) if base >= 100 or "<" in exact else (1, n - base)
    if language == "vi" and power in (100, 1000) and 0 < left < 100 and left < power // 10:
        rest = rest.replace(">", ("không trăm " if power == 1000 else "") + ("(linh|lẻ) >" if left < 10 else ">"))
    out = []
    for text in _choices(rest if left else exact):
        parts = [list(count(times, language, most)) if p == "<" else list(count(left, language, most)) if p == ">" else [p] for p in re.split("([<>])", text)]
        out.append(_mix(parts, "", most))
    ranked = sorted(((i + k, t) for i, o in enumerate(out) for k, t in enumerate(o)), key=lambda z: z[0])
    found = [t for _, t in ranked]
    for pattern, by in FIX.get(language, ()):
        found = [re.sub(pattern, by, t) for t in found]
    if language in JOINED:
        found = [t.replace(" ", "") for t in found]
    return tuple(dict.fromkeys(found))[:most]
