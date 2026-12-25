"""Hebrew words that are read by hand: the small words the word list gets wrong or lacks a reading of, and short forms.

A word and its readings, the usual one first, in the letters of he.py. "_" stands between the words of a short form."""

SMALL = """
כלומר=klomar,kelomar כדאי=keday,kday בפני=bifne לפני=lifne מלפני=milifne ב=be ה=ha ו=ve ל=le כ=ke מ=mi ש=$e הי=hey ביי=bay אוקי=okey אל=el כן=ken לפי=lefi כפי=kefi לכך=lexax בכך=bexax
ככל=kexol לכל=lexol,laxol בכל=bexol,baxol לבין=leven לבד=levad מלבד=milvad בלבד=bilvad לבסוף=levasof לפחות=lefaxot לפתע=lefeta לפיכך=lefixax לפניו=lefanav לפניה=lefaneha לפניהם=lifnehem דהיינו=dehayinu מאין=meayin
כגון=kegon לעולם=leolam שלך=$elxa,$elax לך=lexa,lax בך=bexa,bax ממך=mimxa,mimex עצמך=acmexa,acmex אותך=otxa,otax איתך=itxa,itax אתך=itxa,itax אליך=elexa,elayix עליך=alexa,alayix כמוך=kamoxa,kamox אתן=aten אתי=iti איתן=itan,etan
בנו=banu,bno עלי=alay,ale אלי=elay,eli בתוכן=betoxan מתוכן=mitoxan סביב=saviv די=day,de מדי=miday מידי=miyede,miday בבקשה=bevaka$a באמצע=beemca לעיל=leil לשמאל=lismol שכן=$eken,$axen שעתיים=$atayim חודשיים=xod$ayim
עשרה=esre,asara עשרות=asrot,asarot שבעים=$ivim היעדר=heeder בשנת=bi$nat לשנת=li$nat שנים=$anim,$nayim במקום=bimkom,bamakom למקום=lamakom,limkom וכו=vexule וכולי=vexule וגו=vegomer מלון=malon נמל=namal הנמל=hanamal נראה=nira,nire
קשה=ka$e החודשים=haxoda$im שמים=$amayim,samim בשמים=ba$amayim שיט=$ayit שייט=$ayit מלכתחילה=milexatxila לכו=lexu לכי=lexi לחשוב=lax$ov אניות=oniyot האם=haim,haem חול=xol,xul חוצה=xoce קן=ken
"""

SHORT = """
ע"י=al_yede ע"פ=al_pi עפ"י=al_pi ע"ש=al_$em ע"מ=al_menat אע"פ=af_al_pi ד"ר=doktor דר'=doktor פרופ'=profesor גב'=gveret עו"ד=orex_din רו"ח=roe_xe$bon יו"ר=yo$ev_ro$ ח"כ=xaver_kneset ח"כים=xakim
מנכ"ל=mankal מנכ"לית=mankalit סמנכ"ל=samankal מזכ"ל=mazkal רמטכ"ל=ramatkal רה"מ=ro$_hamem$ala היועמ"ש=hayoec_hami$pati ארה"ב=arcot_habrit או"ם=um צה"ל=cahal שב"כ=$abak מד"א=mada מג"ב=magav בג"ץ=bagac בג"צ=bagac
חו"ל=xul ת"א=tel_aviv ראשל"צ=ri$on_lecion ב"ש=beer_$eva פ"ת=petax_tikva נתב"ג=natbag קק"ל=kakal בית"ר=betar חב"ד=xabad ש"ס=$as מפא"י=mapay
ק"מ=kilometrim,kilometer ס"מ=santimeter מ"מ=milimeter מ"ר=meter_ravua קמ"ר=kilometer_ravua קמ"ש=kama$ ק"ג=kilogram,kilo מ"ל=mililiter מ"ג=miligram ש"ח=$ekel,$kalim ליש"ט=lira_$terling מע"מ=maam מט"ח=matax תל"ג=talag תמ"ג=tamag אג"ח=agax
הנ"ל=hanal כנ"ל=kanal ז"ל=zal זצ"ל=zacal שליט"א=$lita הקב"ה=hakado$_barux_hu חז"ל=xazal רמב"ם=rambam רש"י=ra$i תנ"ך=tanax אדמו"ר=admor ז"א=ze_omeret א"א=i_ef$ar
בע"מ=baam נדל"ן=nadlan דו"ח=dox דו"חות=doxot דוא"ל=doal מו"מ=masa_umatan אח"כ=axar_kax אחה"צ=axar_hacohorayim כ"כ=kol_kax בד"כ=bedex_klal בדר"כ=bederex_klal סה"כ=sax_hakol וכיו"ב=vexayoce_baze ביה"ס=bet_hasefer ביהמ"ש=bet_hami$pat
ביה"ח=bet_haxolim בי"ח=bet_xolim בי"ס=bet_sefer סופ"ש=sof_$avua יח"צ=yaxac תמ"א=tama לפנה"ס=lifne_hasfira לסה"נ=lesfirat_hanocrim אונסק"ו=unesko נאט"ו=nato נאס"א=nasa אופ"ק=opek מכ"ם=makam מזל"ט=mazlat דנ"א=di_en_ey מצ"ב=macav חמ"ל=xamal
וכו'=vexule וכו=vexule וכד'=vexadome וגו'=vegomer עמ'=amud מס'=mispar רח'=rexov שד'=$derot ר'=rabi מ'=meter ס'=samex
א=alef א'=alef ב'=bet ג=gimel ג'=gimel ד=dalet ד'=dalet ה'=he ו'=vav ז=zayin ז'=zayin ח=xet ח'=xet ט=tet ט'=tet י=yud י'=yud כ'=kaf ל'=lamed נ=nun נ'=nun ס=samex ע=ayin ע'=ayin פ=pe פ'=pe צ=cadi צ'=cadi ק=kuf ק'=kuf ר=re$ ש'=$in ת=tav ת'=tav
"""
