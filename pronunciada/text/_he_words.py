"""Words of Modern Hebrew with their vowels, for he.py: written down for this project from knowledge of the language.

Letters: ' א, ` ע, b v ב, g ג, d ד, h ה, w ו (a consonant v), z ז, H ח, T ט, y י, k x כ, l m n, s ס, p f פ, c צ, q ק, r ר, $ שׁ,
S שׂ, t ת, j ג׳, J ז׳, C צ׳. Vowels: a e i o u; i, o, u are written with י and ו, a and e are not, and a or e at the end of a word is written ה.
I O U are the same vowels where no letter is written for them, E is e written with י. The spelling follows from the sounds; where it
does not, the word is given as spelling=sounds. After a slash: the stem before an ending (gadol/gdol: gdola, gdolim); with
nothing after the slash the regular stem. A final - marks a word that is only used bound to the next one and takes no article.
"""

SMALL = """
האם=ha'im,ha'em אהה='aha אוקי='oqEy היי=hay הי=hey ביי=bay
את='et,'at של=$el על=`al או='o הוא=hu לא=lo היא=hi הם=hem הן=hen ב=be ה=ha ו=ve ל=le כ=ke מ=mi ש=$e כדי=kdE,kedE זה=ze זו=zo זאת=zot גם=gam כי=ki אם='im,'em אך='ax כל=kOl,kol הכל=hakOl,hakol הכול=hakol כמו=kmo אבל='aval אשר='a$er אל='el עם=`im,`am עד=`ad רק=raq כן=ken מן=min פה=po,pe כאן=kan שם=$am,$em שום=$um מה=ma מי=mi איזה='Eze איזו='Ezo אילו='Elu איפה='Efo היכן=hexan לאן=le'an מאין=me'ayin איך='Ex כיצד=kEcad מתי=matay למה=lama,lema מדוע=madua` כמה=kama לכן=laxen לכך=lexax לפיכך=lefixax
אני='ani אנחנו='anaHnu אנו='anu אתה='ata אתם='atem אתן='aten אלה='ele אלו='elu האלה=ha'ele האלו=ha'elu הזה=haze הזאת=hazot הזו=hazo ההוא=hahu ההיא=hahi ההם=hahem אותו='oto אותה='ota אותי='oti אותך='otxa,'otax אותנו='otanu אותם='otam אותן='otan אתכם='etxem איתו='ito איתה='ita איתי='iti איתם='itam איתנו='itanu איתך='itxa,'itax עצמו=`acmo עצמה=`acma,`ocma עצמי=`acmi עצמם=`acmam עצמך=`acmexa,`acmex עצמן=`acman עצמנו=`acmenu עצמכם=`acmexem
שלי=$eli שלך=$elxa,$elax שלו=$elo שלה=$ela שלנו=$elanu שלכם=$elaxem שלהם=$elahem שלהן=$elahen לי=li לך=lexa,lax לו=lo לה=la לנו=lanu לכם=laxem להם=lahem להן=lahen בי=bi בך=bexa,bax בו=bo בה=ba בנו=banu בכם=baxem בהם=bahem בהן=bahen ממני=mimeni ממך=mimxa,mimex ממנו=mimenu ממנה=mimena מהם=mehem מהן=mehen מכם=mikem עליו=`alav עליה=`aleha עלי=`alay עליי=`alay עליך=`alexa,`alayix עלינו=`alEnu עליהם=`alEhem עליכם=`alExem אליו='elav אליה='eleha אלי='elay אליי='elay אליך='elexa אלינו='elEnu אליהם='alEhem בינו=bEno בינה=bEna ביניהם=bEnEhem בינינו=bEnEnu ביניהן=bEnEhen לפניו=lefanav לפניה=lefaneha אחריו='aHarav אחריה='aHareha אחריהם='aHarEhem אחריהן='aHarEhen כמוהו=kmohu כמוה=kamoha כמוני=kamoni כמוך=kamoxa,kamox מתחתיו=mitaHtav סביבו=svivo סביבה=sviva אצל='ecel אצלו='eclo אצלי='ecli אצלנו='eclenu
יש=ye$ אין='En אינו='Eno אינה='Ena אינם='Enam אינן='Enan אינכם='Enxem אינך='Enxa איני='Eni ישנם=ye$nam ישנן=ye$nan ישנו=ye$no ישנה=ye$na,ya$na היה=haya הייתה=hayta היתה=hayta היו=hayu הייתי=hayiti היית=hayita,hayit היינו=hayinu הייתם=heyitem יהיה=yihye תהיה=tihye יהיו=yihyu תהיו=tihyu אהיה='ehye נהיה=nihye להיות=lihyot היות=heyot
לפני=lifnE אחרי='aHarE לאחר=le'aHar אחר='aHer,'aHar בין=bEn לבין=leven,levEn ליד=leyad מאז=me'az מול=mul תחת=taHat מתחת=mitaHat מעל=me`al מאת=me'et לפי=lefi כפי=kefi אף='af אפילו='afilu כאשר=ka'a$er כש=kxe$e כלומר=klomar דהיינו=dehayinu אולי='ulay כבר=kvar עדיין=`adayin עוד=`od מאוד=me'od מאד=me'od יותר=yoter ביותר=beyoter פחות=paHot לפחות=lefaHot כמעט=kim`aT מעט=me`aT קצת=qcat הרבה=harbe די=day,dI מדי=miday מידי=miday,midE בלי=bli מבלי=mibli ללא=lelo אלא='ela אולם='ulam ואילו=ve'ilu אילו='ilu,'Elu אז='az ואז=ve'az תמיד=tamid לעתים=le`itim לעיתים=le`itim לפעמים=lif`amim אי='i,'I כלל=klal חוץ=Huc מחוץ=miHuc בחוץ=baHuc מלבד=milvad לבד=levad בלבד=bilvad ביחד=beyaHad יחד=yaHad מחדש=meHada$ שוב=$uv עכשיו=`ax$av היום=hayom אתמול='etmol מחר=maHar כעת=ka`et כרגע=karega` כגון=kegon כך=kax ככה=kaxa הנה=hine הרי=harE פי=pi בשביל=bi$vil בגלל=biglal למען=lema`an כלפי=klapE אודות='odot לגבי=legabE עקב=`eqev מכיוון=mikEvan כיוון=kEvan לכיוון=lexivun מכיון=mikEvan משום=mi$um היטב=hETev למרות=lamrot,lemarot למעט=lema`eT פני=pnE על-פי=`alpi אגב='agav ייתכן=yitaxen יתכן=yitaxen כנראה=kanir'e לעולם=le`olam מעולם=me`olam מאחר=me'aHar מאשר=me'a$er שאינם=$e'Enam שאינו=$e'Eno שאינה=$e'Ena דרך=derex לאורך=le'orex באמצעות=be'emca`ut במהלך=bemahalax עבור=`avur לעבר=le`ever בקרב=beqerev לקראת=liqrat במשך=beme$ex נגד=neged לעומת=le`umat בעת=be`et מתוך=mitox בתוך=betox תוך=tox לתוך=letox מפני=mipnE לרוב=larov לרבות=lerabot בעד=be`ad סביב=saviv מסביב=misaviv להלן=lehalan הלאה=hal'a למעלה=lema`la למטה=lemaTa מעלה=ma`la,ma`ale מטה=maTa,maTe קדימה=qadima אחורה='aHora החוצה=haHuca פנימה=pnima הביתה=habayta כלום=klum משהו=ma$ehu מישהו=mi$ehu מישהי=mi$ehi כלשהו=kol$ehu כלשהי=kol$ehi כמובן=kamuvan בכלל=bixlal לכל=lexOl,laxOl בכל=bexOl,baxOl מכל=mikOl וכל=vexOl שכל=$ekOl,sexel כולם=kulam כולן=kulan כולנו=kulanu כולו=kulo כולה=kula וכו=vexule וכדומה=vexadome ככל=kexOl כלל=klal
תודה=toda שלום=$alom בבקשה=bevaqa$a סליחה=sliHa להתראות=lehitra'ot בסדר=beseder נכון=naxon יופי=yofi מצוין=mecuyan כאילו=ke'ilu באמת=be'emet אמת='emet רגע=rega` חבל=Haval
אחד='eHad אחת='aHat שניים=$nayim שתיים=$tayim שני=$nE,$eni שתי=$tE שלושה=$lo$a שלוש=$alo$ שלושת=$lo$et שלשה=$lo$a ארבעה='arba`a ארבע='arba` ארבעת='arba`at חמישה=Hami$a חמשה=Hami$a חמש=Hame$ חמשת=Hame$et שישה=$i$a ששה=$i$a שש=$e$ ששת=$e$et שבעה=$iv`a שמונה=$mona,$mone תשעה=ti$`a תשע=tE$a` עשרה=`asara,`eSre עשר=`eSer,`aSar עשרת=`aseret עשרים=`eSrim שלושים=$lo$im ארבעים='arba`im חמישים=Hami$im שישים=$i$im שבעים=$iv`im שמונים=$monim תשעים=ti$`im מאה=me'a מאות=me'ot מאתיים=matayim אלף='elef אלפיים='alpayim אלפים='alafim אלפי='alfE מיליארדי=milyardE אפס='efes חצי=Haci,Heci רבע=reva` שליש=$li$ אחוז='aHuz אחוזים='aHuzim פעמיים=pa`amayim שנתיים=$natayim יומיים=yomayim שבועיים=$vu`ayim חודשיים=Hod$ayim שעתיים=$`atayim
כה=ko הללו=halalu אכן='axen מר=mar דו=du,do תת=tat תלת=tlat קו=qav כדאי=keday אחרת='aHeret,'aHeret לשעבר=le$e`avar בעיקר=be`iqar בעקבות=be`iqvot בדיוק=bediyuq לחלוטין=laHaluTin בייחוד=beyiHud במגוון=bemigvan בתולדות=betoldot ברשותכם=bir$utxem בניגוד=benigud במלואן=bimlo'an במלואו=bimlo'o במלואה=bimlo'a בוודאות=bevada'ut בוודאי=bevaday בהכרח=beheHreaH בהחלט=beheHleT היעדר=he`eder הודות=hodot ברובו=berubo לראשונה=lari'$ona לכת=lexet עתה=`ata לאחור=le'aHor אזי='azay אילולא='ilule,'ilula לולא=lule טרם=Terem בטרם=beTerem לכדי=lixdE למול=lemul אי-אפשר='i'ef$ar שמא=$ema הלוא=halo הלא=halo ודאי=vaday בפרט=bifraT לרגל=leregel לשם=le$em,le$am לשמה=li$ma כמות=kamut כמותו=kmoto על-ידי=`alyedE לידי=lidE בידי=bidE ידי=yedE מידי=miyedE,miday עצמכן=`acmexen מהו=mahu מהי=mahi מיהו=mihu מיהי=mihi זהו=zehu זוהי=zohi אלי='elay,'eli עדיף=`adif די=day,di ייתכן=yitaxen אלמלא='ilmale' בערך=be`erex לכאורה=lixora לבסוף=levasof בסופו=besofo בטח=betaH מיד=miyad מייד=miyad תכף=texef תיכף=tExef לאט=le'aT לאחרונה=la'aHarona בעבר=be`avar,ba`avar לפתע=lefeta` פתאום=pit'om בעצם=be`ecem בקושי=beqo$i בכך=bexax מכך=mikax שכן=$axen,$eken אמנם='omnam אומנם='omnam הואיל=ho'il מהיכן=mehexan בטוח=baTuaH,beTuaH
ליהנות=lehanot איתכם='itxem איתן='itan,'Etan תנו=tnu שיט=$ayiT שייט=$ayiT הו=ho אנא='ana,'ana' איננו='Enenu איננה='Enena נהיית=nihyet עודנו=`odenu עודנה=`odena הלם=helem ודא=vade' וודא=vade' לוודא=levade' ודאו=vad'u יחדיו=yaHdav לעיל=le`Il ימינה=yamina שמאלה=Smola שמאל=Smol לשמאל=liSmol באמצע=be'emca` בתום=betom בחינם=beHinam בראשו=bero'$o ראשו=ro'$o ראשה=ro'$a בחשבון=beHe$bon בהשוואה=beha$va'a שיהיה=$eyihye עבורכם=`avurxem עבורי=`avuri עבורו=`avuro עבורה=`avura עבורם=`avuram עבורנו=`avurenu אחי='aHi,'aHay שק=saq זוהו=zohu זוהה=zuha הינו=hino הינה=hina הינם=hinam חמשה=Hami$a תשעת=ti$`at שמונת=$monat לקראתו=liqrato תחתיו=taHtav
שבו=$ebo,$avu שבה=$eba,$ava בתוכם=betoxam בתוכן=betoxan בתוכו=betoxo בתוכה=betoxa בתוכנו=betoxenu בתוכי=betoxi מתוכם=mitoxam מתוכן=mitoxan מתוכו=mitoxo מתוכה=mitoxa תוכו=toxo תוכם=toxam אניות='oniyot מצדו=micido מצדה=micida שניהם=$nEhem שתיהן=$tEhen שלושתם=$lo$tam דרכו=darko דרכה=darka דרכם=darkam דרכי=darkE,darki כשיו=`ax$av
נט=net הנו=hino אגב='agav לעשותו=la`asoto בשלב=be$alav מעניין=me`anyen מתישהו=matay$ehu מלכתחילה=milexatHila מבעוד=mib`od פניו=panav פניה=paneha פניהם=pnEhem שיניו=$inav מולו=mulo מולה=mula מאחוריו=me'aHorav מאחורי=me'aHorE מאחור=me'aHor סביבנו=svivenu עימו=`imo עימה=`ima עימם=`imam עמם=`imam עמו=`imo לרוע=laroa` הרחק=harHeq למרבה=lemarbe נשותיו=neSotav נשותיהם=nSotEhem
נקרא=niqra',niqre' חדשות=Hada$ot,Had$ot זהות=zehut,zehot מזמן=mizman,mezamen מבחינה=mibHina,mavHina מבחינת=mibHinat
חברה=Hevra,Havera עבד=`avad,`eved נסו=nasu,nisu לחייהם=leHayEhem בגודלו=begodlo בגודלה=begodla גודלו=godlo גודלה=godla
שמשמעו=$ema$ma`o משמעו=ma$ma`o מסביבן=misvivan מסביבם=misvivam מסביבו=misvivo מסביבה=misviva סביבם=svivam כלשהם=kol$ehem
כלשהוא=kol$ehu כלשהן=kol$ehen כמוהם=kmohem כמוהן=kmohen כמונו=kamonu בימיו=beyamav בימיה=beyameha בידיו=beyadav בידיה=beyadeha
ידיו=yadav ידיה=yadeha בינניו=bEnEnu לבוא=lavo' בוא=bo' בואו=bo'u בואי=bo'i לכו=lexu לכי=lexi תתי=tatE בע=ba`al וכולי=vexule
וגו=vegomer אבותיהם='avotEhem אבותינו='avotEnu אבותיו='avotav אביו='aviv אביה='aviha אבי='avi אחיו='aHiv אחיה='aHiha
אחותו='aHoto אחותה='aHota אחותי='aHoti אמו='imo אמה='ima אביהם='avihem אחיותיהן='aHyotEhen אפוא='efo' איפוא='efo' נא=na
עצמית=`acmit עכשוויים=`ax$aviyim עכשוויות=`ax$aviyot עכשווי=`ax$avi עכשווית=`ax$avit להיתקעות=lehitaq`ut היתקעות=hitaq`ut
פנאי=pnay הפנאי=hapnay צאן=con הצאן=hacon שוחים=SoHim שוהים=$ohim שוהה=$ohe שוהות=$ohot מקום=maqom במקום=bimqom,bamaqom
למקום=lamaqom,limqom יומיום=yomyom ביומיום=bayomyom כיום=kayom,keyom אמש='eme$ הלילה=halayla בבוקר=baboqer בערב=ba`erev
בלילה=balayla בצהריים=bacohorayim צהריים=cohorayim צהרים=cohorayim
אמר='amar אמרה='amra הנחיתה=haneHita המשיך=him$ix המשיכה=him$ixa המשיכו=him$ixu ועד=ve`ad,wa`ad תוכלו=tuxlu תוכל=tuxal
הגיע=higia` הגיעה=higi`a הגיעו=higi`u הוסט=husaT העתיקה=ha`atiqa הנשים=hana$im הגז=hagaz הפה=hape השני=ha$eni לעבור=la`avor
דיווחה=diwHa דיווחו=diwHu הספר=hasefer המערכת=hama`arexet מערכת=ma`arexet הטוב=haTov טוב=Tov חזר=Hazar חזרה=Hazra,Hazara
הוכרזה=huxreza הוכרז=huxraz הוצת=hucat הוצתה=hucta נראה=nir'a,nir'e נראית=nir'et נראים=nir'im נראו=nir'u זמניים=zmaniyim
מקצה=miqce,maqce רכב=rexev הרכב=harexev,herkev לגוון=legawen שלחו=$alHu פרטים=praTim תאפשרו=te'af$eru מטיילים=meTaylim
מטייל=meTayel העיר=ha`ir צבע=ceva` הצבע=haceva` חוק=Hoq החוק=haHoq קשה=qa$e חום=Hom,Hum החום=haHom הכמות=hakamut
כמויות=kamuyot חלק=Heleq החלק=haHeleq חלקי=HelqE,Helqi מים=mayim המים=hamayim במים=bemayim,bamayim מדינות=medinot
המדינות=hamedinot המדינה=hamedina ביקורת=biqoret תוקף=toqef לתוקף=letoqef בתוקף=betoqef נוספים=nosafim נוספות=nosafot
נוסף=nosaf בנוסף=benosaf עשרות=`aSrot,`asarot שעה=$a`a השעה=ha$a`a בשעה=be$a`a,ba$a`a שעות=$a`ot בשעות=be$a`ot לפנה=lifna
בפני=bifnE כנגד=keneged בדרך=baderex,bederex בדרכו=bedarko לדרך=laderex לרוחב=leroHav למשך=leme$ex מבין=mibEn,mevin
מרבית=marbit רוב=rov הרוב=harov ברוב=berov לערך=le`erex קרובות=qrovot במיוחד=bimyuHad בקרוב=beqarov מהר=maher אפשר='ef$ar
צריך=carix צריכה=crixa צריכים=crixim חייב=Hayav חייבים=Hayavim כדאית=keda'it אסור='asur מותר=mutar חשוב=Ha$uv ברוכים=bruxim
הבאים=haba'im ההפך=hahefex להפך=lehefex להיפך=lehefex כפול=kaful פעם=pa`am פעמים=pe`amim הפעם=hapa`am בפעם=bapa`am כשהוא=k$ehu
כשהיא=k$ehi כשהם=k$ehem בשל=be$el לכבוד=lixvod לשמצה=le$imca לשווא=la$aw לגמרי=legamrE כליל=kalil בהתאם=behet'em
בהתחשב=behitHa$ev לגביו=legabav למענם=lema`anam
שנים=$anim,$nayim השנים=ha$anim בשנת=bi$nat שנת=$nat לשנת=li$nat בצורה=becura לצורך=lecorex הים=hayam בית=bayit,bEt
הבית=habayit בבית=babayit,bevEt לבית=levEt,labayit מהבית=mehabayit לביתו=levEto קיץ=qayic הקיץ=haqayic בקיץ=baqayic חורף=Horef
בחורף=baHoref כאלה=ka'ele,ke'ele כאלו=ka'elu,ke'elu חודשים=Hoda$im החודשים=haHoda$im לחשוב=laH$ov לחלק=leHaleq הצי=haci דת=dat
הדת=hadat הפך=hafax הפכה=hafxa הפכו=hafxu דם=dam הדם=hadam גבי=gabE לאפשר=le'af$er מאפשר=me'af$er מאפשרת=me'af$eret
מאפשרים=me'af$erim מאפשרות=me'af$erot יאפשר=ye'af$er תאפשר=te'af$er אפשרו='if$eru אפשרה='if$era מכסה=mexase מלון=malon
מילון=milon נמל=namal הנמל=hanamal חלקם=Helqam חלקו=Helqo חלקה=Helqa,Halaqa חלקן=Helqan דלק=deleq הדלק=hadeleq
חמור=Hamur,Hamor ספרות=sifrut,sfarot ציד=cayid לעבד=le`abed טיפוס=Tipus,Tipes חשמל=Ha$mal לפתח=lefateaH,lepetaH ללכת=lalexet
לתת=latet לשבת=la$evet לרדת=laredet לדעת=lada`at לצאת=lacet לשאת=laSet לגשת=lage$et לקחת=laqaHat הפרת=hafarat להמשיך=leham$ix
חול=Hol,Hul רגלו=raglo רגלי=raglE,ragli בקר=baqar עזר=`azar,`ezer כוונתם=kawanatam כוונתו=kawanato באו=ba'u קן=qen
עוברים=`ovrim,`ubarim מקרי=miqrE,miqri הלכו=halxu הלך=halax הלכה=halxa,halaxa דעכה=da`axa להיותו=lihyoto להיותה=lihyota
להיותם=lihyotam צירים=cirim הצירים=hacirim העם=ha`am קרסה=qarsa עשירי=`aSiri עשירית=`aSirit מסכן=mesaken,misken לבשל=leva$el
העסקה=ha`isqa,ha`asaqa הלוך=halox תוקפים=toqfim כתבי=kitvE,katavE שפך=$efex הסוס=hasus אותר='utar ממושך=memu$ax
ממושכת=memu$exet הותר=hutar כפריים=kafriyim כיוונה=kiwna סיפרה=sipra,sifra עובדות=`uvdot,`ovdot באור=ba'or,be'or
פסק=pasaq,psaq לאסור=le'esor נסוג=nasog מלכות=malxut חוצה=Hoce חוצים=Hocim להעיר=leha`ir הרכבים=harexavim,herkevim מסרו=masru
היוו=hiwu ירצה=yirce תרצה=tirce עצה=`eca העצה=ha`eca חצים=Hicim מייצרות=meyacrot קרה=qara,qera שקרה=$eqara גנבה=ganva,gneva
שמיים=$amayim שמים=$amayim השמיים=ha$amayim השמים=ha$amayim בשמיים=ba$amayim בשמים=ba$amayim,bSamim חנות=Hanut
לחנות=laHanut,laHanot תקפה=taqfa מפותחות=mefutaHot מפותחת=mefutaHat הטיפשי=haTip$i לעין=la`ayin,le`ayen עיני=`EnE,`Eni
עונות=`onot חשבו=Ha$vu ראש=ro'$ בראש=bero'$ שנייה=$niya השנייה=ha$niya ימי=yemE בימי=bimE עליהן=`alEhen
מסים=misim מיסים=misim המסים=hamisim החברה=haHevra,haHavera שהייה=$ehiya השהייה=ha$ehiya לבקר=levaqer דווח=duwaH הגיון=higayon
היגיון=higayon כונו=kunu כונה=kuna מכונה=mexune,mexona תוכננו=tuxnenu כתובת=ktovet ארוחת='aruHat בוקר=boqer צפון=cafon
דרום=darom מזרח=mizraH מערב=ma`arav
עזות=`azot מלאו=mal'u,mil'u
"""

# Nouns and adjectives. Feminine -a -et -it, plurals -im -ot, the bound forms and the attached pronouns are found by rule.
NAMES = """
yom yamim yemE zman/zman zmanim $a`a $a`ot $ana $anim $not/$n $not $avua`/$vu` $vu`ot Hode$/Hod$ Hoda$im tqufa/tquf layla lElot boqer/bqar `erev/`arav cohorayim rega`/reg` daqa daqot $niya/$niy me'a/me'ot `ona/`on qayic Horef 'aviv stav sof/sof hatHala/hatHal 'emca/'emca` 'emca` tExef maHar `atid `avar/`avar ta'arix/ta'arix ta'arixim
'adam/'adam 'ana$im 'an$E 'i$/'i$ 'i$a/'i$ na$im yeled/yelad yalda/yald yaldut na`ar/ne`ar na`ara/ne`ar baHur baHura/baHur gever/gvar 'av 'avot 'em 'ima 'aba' horim/hor horE ben/ban banim bnE bat banot bnot 'aH/'aH 'aHot 'aHim 'aHayot saba' savta' dod doda nexed/nexad mi$paHa/mi$paH mi$pHot mi$paHot Haver/Haver Havera/Haver $axen/$xen 'oreaH/'orH melex/mlax malka/malk `am/`am `amim naSi' nSi'E nSi'ut nSi'im ro'$/ro'$ rO'$ ra'$E ra'$im ra'$i Sar Sarim SarE mem$ala/mem$al mem$elet mem$al mo$el/mo$l $ofeT/$ofT $oTer/$oTr ganav/ganav Hayal/Hayal Hayil/Hayal cava'/cv 'oyev/'oyv manhig/manhig menahel/menahl mazkir/mazkir `oved/`ovd po`el/po`al pqid/pqid rofe'/rof' Hole/Hol 'aHot more/mor mora/mor talmid/talmid talmida sTudenT/sTudenT profesor doqTor doqTor SaHqan/SaHqan meHaber/meHabr sofer/sofr sofer `itona'i/`itona' `itonay zamar/zamar naheg/nahag nahag/neheg nosea`/nos` tayar/tayar Tayas/Tayas Tabax/Tabax melcar/melcar moxer/moxr qone/qon $oter laqoaH/laqoH mad`an/mad`an Hoqer/Hoqr mumHe/mumH qorban/qorban 'asir/'asir 'ezraH/'ezraH to$av/to$av to$avim mehager/mehagr Hevra/Hevr Hevrat Hevrot qahal/qehal qehila/qehil qvuca/qvuc qvucat qvucot cewet/cwat cwatim cibur/cibur
bayit bEt batim batE dira/dir Heder/Hadar Hadarim delet/dlat dlatot Halon/Halon Halonot qir/qir qirot gag/gag gagot ricpa/ricp maTbaH/miTbaH $ulHan/$ulHan $ulHanot kise'/kis' kis'ot miTa/miT 'aron/'aron $aTiaH/$TiH mar'a/mar' menora/menor 'or/'or 'orot mafteaH/mafteH man`ul/man`ul gina/gin gan/gan ganim ganE Hacer/Hacer mirpeset/mirps madregot madrega/madreg ma`alit/ma`al sulam/sulam migdal/migdal gader/gder $a`ar/$e`ar $e`arim binyan/binyan mivne/mivn mivnim beton 'even/'avan 'avanim `ec/`ec `ecim barzel zahav kesef neHo$et matexet/matax matxot matxoti plasTiq plasTiq zxuxit nyar/nyar bad/bad `or/`or `or
`ir/`ir `arim `arE kfar/kfar kfarim rHov/rHov reHov/reHov derex/drax draxim darxE kvi$/kvi$ ge$er/g$ar g$arim kikar/kikar kikarot $xuna/$xun 'ezor/'ezor 'ezorim maqom/meqom meqomot mqomot mqomi/mqom merkaz/merkaz merkazim merkazi merkazit gvul/gvul gvulot 'erec/'arac 'arcot 'aracot medina/medin medinat medinot maHoz/meHoz birat bira/bir bira 'i/'i 'iyim 'iyE yabe$et/yaba$ yaba$ot yam/yam yamim yama 'oqyanus/'oqyanos 'agam/'agam nahar/nehar neharot naHal/neHal mayim mEmE Hof/Hof Hofim HofE har/har harim harE heharim giv`a/gv` gva`ot `emeq/`amaq midbar/midbar ya`ar/ye`ar ye`arot me`ara/me`ar mapal mapal 'adama/'adam 'admat Hol Hol sela`/sla` sla`im $amayim $eme$ yareaH/yareH koxav/koxav koxavim kadur/kadur kadurim `olam/`olam `olami/`olam `olamot Halal Teva` svivat sviva/sviv svivati 'aqlim 'aqlimi 'avir 'avir 'awir 'avira sufa/suf sufot $eleg/$lag ge$em/g$am g$amim ruaH/ruH ruHot `anan/`anan qeraH/qarH qarHon barad baraq/braq `arafel laHut Tempera Temperatura/Temperatur ma`ala/ma`al ma`alot ma`alot qor Hom HomE re`ida/re`id re`idat re`idot 'adama
cafon cfon cfoni/cfon darom drom dromi/drom mizraH mizraHi/mizraH ma`arav ma`aravi/ma`arav yamin Smol cad/cad cdadim merHaq/merHaq merHav/merHav $eTaH/$TaH $TaHim mi$TaH/mi$TaH nequda/nequd nequdat nequdot qaw/qaw qawim ma`agal/ma`agal $ura/$ur cura/cur curot me`uqav 'orex roHav roHav govah `omeq gode godel/gdal mi$qal/mi$qal kamut/kamuy kamuyot mispar/mispar misparim misparE misparI 'aHuz ma`rexet/ma`arax ma`araxot ma`rax/ma`arax reqa` mida/mid midot
kelev/klav klavim Hatul/Hatul Hatulim sus/sus para/par $or Hazir/Hazir keves/kvas `ez/`iz `izim cipor/cipor ciporim `of/`of `ofot dag/dag dagim dov/dub 'arye/'arav 'arayot namer/nmer zebra/zebr pil/pil qof/qof naHa$/neHa$ cav `axbar/`axbar Haraq/Haraq Haraqim yatu$/yatu$ dvora/dvor dvorim namel nemala/nemal `aqrav Haya/Hay Hayot Hay/Hay Hayim HayE ba`al/ba`al ba`alE ba`alat ba`alot dinozaur/dinoza'ur noca/noc nocot kanaf/knaf knafayim zanav/znav min/min minim minE cemaH/cmaH cmaHim peraH/praH praHim ceva` cva` cva`im `ale/`al `eSev/`aSav Sade/Sad Sadot zera`/zra` pri/per perot yaraq/yeraq yeraqot 'eyal/'eyal 'ayal/'ayal
guf/guf gufim ro'$ panim pnE `ayin/`En `EnE `Enayim 'ozen/'ozn 'oznayim 'af/'ap pe pe/pi $en/$in $inayim la$on/le$on Se`ar/Sa`ar cavar/cvar gav/gav beTen lev/lib libo yad/yad yadayim yadE regel/ragl raglayim ragl kaf/kap 'ecba`/'ecba` 'ecba`ot `ecem/`acam `acamot dam dam moaH/moH nefe$/nefa$ ta'/ta' ta'im $rir/$rir re'a/re' bri'ut bri'uti/bri'ut maHala/maHal maHalot Holi Hola/Hol Holim ke'ev/ke'ev trufa/truf trufot nagif/negif negifim $apa`at Hisun/Hisun Hole mavet mot 'orex Haym pci`a/pci` pci`ot paca`/pca` nituaH/nituH zihum/zihum nega` Haydaq/Haydaq Haydaqim virus/virus gen/gen genim
leHem/laHm 'oxel 'oxel mazon/mezon mezonot baSar/bSar bSarim dgan Halav gvina/gvin Hem'a bEca/bEc bEcim sukar melaH pilpel/pilpel $emen/$man qafe te te mic/mic yayin/yEn bira/bir birot $oqolad $oqolad TapuaH/TapuH tapuz/tapuz banana/banan `agvaniya/`agvaniy melafefon/melafefon tapuaH/tapuH 'orez maraq/mraq salaT/salaT `uga/`ug ti'avon 'aruHa/'aruH 'aruHat 'aruHot mis`ada/mis`ad mis`adot ma$qe/ma$q ma$qa'ot kos/kos kosot calaHat/calaH mazleg/mazleg sakin/sakin kaf Ta`am/Te`am matkon/matkon Tari/Try
beged/bgad bgadim Hulca/Hulc mixnasayim Simla/Siml na`al/na`al na`alayim kova`/kova` me`il/me`il sveder garbayim Tab`at $a`on/$e`on $e`onim tiq/tiq mizvada/mizvad mi$qafayim `ada$a/`ada$ `ada$ot
sefer/sfar sfarim sifrE sifrut sifrut sifruti/sifrut sipur/sipur sipurim maHberet/maHbar `eT/`eT `iparon/`efron milon/milon mila/mil milim Safa/Saf Safot Sfat 'ot 'otiyot mi$paT/mi$paT mi$paTim mi$paTi/mi$paT ma'amar/ma'amar `iton/`iton `itonim `itonut mixtav/mixtav Hada$ot yedi`a/yedi` yeda` mEda` mada`/mada` mada`im mada`i/mada` mada`it $i`ur/$i`ur $i`urE kita/kit 'universiTa'/'universiTa' 'universiTa'ot mivHan/mivHan $e'ela/$e'el $e'elot t$uva/t$uv t$uvot ba`aya/ba`ay ba`ayot ba`yot pitron/pitron ra`ayon/ra`ayon ra`ayonot de`a/de` de`ot 'emuna/'emun 'emunot maH$ava/maH$av Ha$iva/Ha$iv maTara/maTar maTarot siba/sib sibot toca'a/toca' toca'ot toxnit/toxn toxniyot toxna/toxn toxniyat tik tixnun/tixnun meHqar/meHqar meHqarim nisuy/nisuy nisuyim nisayon/nisyon nisyonot 'emca`im $iTa/$iT $iTot $iTat 'ofen/'ofan 'ofanim te'orya/te'ory te'oryot HoqI Hoxma/Hoxm hoxaHa/hoxaH hoxaHot re'aya/re'ay re'ayot `uvda/`uvd `uvdot dugma/dugm dugma' dugma'ot
`avoda/`avod `avodot `avodat miqcoa`/miqco` misrad/misrad misradim misradE mif`al/mif`al `eseq/`asaq `asaqim `isqi/`isq `isqa/`isq bank/bank banq/banq dolar/dolar dolarim dolar mexir/mexir mexirim `alut `aluyot mas/mis misim misuy haxnasa/haxnas haxnasot hoca'a/hoca' hoca'ot rewaH/rwaH rwaHim hefsed/hefsed $uq/$uq $waqim Hanut/Hanuy Hanuyot mocar/mocar mocarim mexira/mexir mexirot qniya/qniy qniyot misHar misHari/misHar sHora/sHor ta`aSiya/ta`aSiy ta`aSiyati kalkala kalkali/kalkal kalkalit taqciv/taqciv tarbut/tarbut tarbuyot tarbuti/tarbut 'omanut 'oman/'oman tmuna/tmun tmunot ciyur/ciyur ciyurim cilum/cilum cilumim maclema/maclem muziqa muziqali/muziqal $ir/$ir $irim $irE zemer lahaqa/lahaq lahaqat lahaqot mangina/mangin riqud/riqud Hag/Hag Hagim Hatuna/Hatun mesiba/mesib matana/matan bama/bam te'aTron/te'aTron hacaga/hacag hacagot kolnoa` qolnoa` sereT/sraT sraTim sirTon sidra/sidr Televizya Televizya Televizyoni radyo 'internet 'internet 'inTerneT 'inTerneTi maH$ev/maH$ev maH$evim Telefon/Telefon Telefonim 'atar/'atar 'atarim 'atarE max$ir/max$ir re$et/ra$at r$atot re$atot qovec/qvac do'ar do'al
dat/dat datot dati/dat datit 'elohim 'el 'elim 'ela/'el miqda$/miqda$ miqda$im knesiya/knesiy knesiyat knesiyot misgad/misgad tora/tor tanax tfila/tfil kohen/kohan rav/rabn rabanut mal'ax/mal'ax qode$ qado$/qdo$ yehudi/yehud yehudim yahadut nocri/nocr nocrim nacrut muslemi/muslem muslemim 'islam bibliya
milHama/milHam mIlHama/mIlHam milHamot mIlHamot mIlHemet qrav/qrav qravot $alom/$lom ne$eq/ne$aq kli/kl kelim klE rove/rov 'eqdaH/'eqdaH pcaca/pcac pcacot Tanq/Tanq Til/Til koaH/koH koHot HEl Hazit/Hazit nicaHon/nicHon nicHonot tvusa/tvus hagana/hagan hatqafa/hatqaf mahapexa/mahapex pe$a/pe$ cava'i/cva' mered biTaHon/biTHon Herut `acma'ut `acma'i/`acma' `acma'it demoqraTya demoqraTi/demoqraT demoqraTit poliTiqa poliTi/poliT poliTiqa'i/poliTiqa' miflaga/miflag miflagat miflagot bHira/bHir bHirot beHirot mu`amad/mu`amad qol/qol qolot hacba`a/hacba` qongres parlamenT kneset Hoq/Huq Huqim Huqi/Huq Huqit Huqa/Huq zxut/zxuy zxuyot Hova/Hov Hovot heskem/heskem heskemim hesder/hesder haxlaTa/haxlaT haxlaTot heHlaTa/heHlaT 'i$ur/'i$ur mi$Tara/mi$Tar mi$Teret kele' ma'asar/ma'asar 'asur/'asur pe$a`/p$a` p$a`im gneva/gnev recaH 'alimut 'alim/'alim `edut/`eduy `ed/`ed 'a$em/'a$em tvi`a/tvi` ha'a$ama/ha'a$am
mexonit/mexon mexoniyot 'oTobus/'oTobus rakevet rakavot maTos/meTos meTosim Tisa/Tis Tisot Tisat 'oniya/'oniy 'oniyot sfina/sfin sfinat sfinot sira/sir sirot 'ofanayim 'ofnoa` rexev/rxav masa'it/masa' monit/moniy namal/nemal taHana/taHan taHanat taHanot nemal te`ufa te`ufa sde nesi`a/nesi` nsi`a nesi`ot nsi`ot masa`/mas` masa`ot Tiyul/Tiyul Tiyulim TiyulE nahag/nehag nehiga nhiga risyon/risyon karTis/karTis karTisim karTisE darkon/darkon darkonim malon/melon melonot mlonot $dera/$der meHir mehirut/mehiruy mehiruyot taHbura tnu`a/tnu` tnu`ot tnu`at te'una/te'un te'unat te'unot 'ason/'ason qatnoa` deleq man`oa`/meno` mano manoa`/meno` 'energya 'energya Ha$mal Ha$mali/Ha$mal qiTor nefT naft gaz/gaz solela/solel solelot
ta$lum/ta$lum sporT sporTiv/sporTiv sporTa'i/sporTa' miSHaq/miSHaq miSHaqim kaduregel kadursal kadursal $iya/$iy mero meroc/meroc merocim `alifut/`alifuy 'alifut/'alifuy 'aluf/'aluf gavi`a/gvi` medalya/medaly 'olimpi/'olimp 'olimpit 'olimpyada/'olimpyad 'olimpyadat 'icTadyon/'icTadyon maslul/maslul maslulim sqi golf rogbi hoqi Tenis $Hiya qfica/qfic rica ric halixa/halix halixot qemping maHane/maHan maHanot hit`amlut
davar/dvar dvarim divrE `inyan/`inyan `inyanim `inyanE noSe'/noS' noS'im macav/macav macavim macavE miqre/miqr miqrim ma`aSe/ma`aS ma`aSim pe`ula/pe`ul pe`ulot pe`ulat pe`ilut/pe`iluy pe`iluyot 'Erua`/'Eru` 'eru`im 'eru`E tahalix/tahalix tahalixim $inuy/$inuy $inuyim hevdel/hevdel yitaron/yitron yitronot Hesaron/Hesron tkuna/txun txuna/txun txunot 'Exut/'Exuy kamut Heleq/Halaq Halaqim Helqi/Helq sax sug/sug sugim sugE rama/ram ramot ramat migvan/migvan maHlaqa/maHlaq qe$er/q$ar q$arim yaHas/yaHas yaHasim yaHasE yaHasit 'ef$arut/'ef$aruy 'ef$aruyot hizdamnut/hizdamnuy gorem/gorm gormim ha$pa`a/ha$pa` ha$pa`ot ha$ra'a hagbala/hagbal hagbalot migbala/migbal migbalot dri$a/dri$ dri$ot corex/crax craxim Ha$ivut ma$ma`ut/ma$ma`uy ma$ma`uti/ma$ma`ut hisTorya hisTori/hisTor hisTorit mora$a masoret/masor masorti/masort masorot zikaron/zixron zixronot Halom/Halom Halomot tiqwa/tiqw paHad/pHad ka`as SimHa/SimH 'ahava/'ahav Hofe$ Hof$i/Hof$ Hup$a/Hup$ Hup$ot mazal hacala/hacal haclaHa/haclaH ki$alon/ki$lon ta`ut/ta`uy Ta`ut/Ta`uy `ezra/`ezr siyua` $Erut/$Eruy $Erutim $ErutE $Erut/$Erut ciyud ciyud mumlac/mumlac hamlaca/hamlac hoda`a/hoda` hoda`ot diwuaH/diwuH diwuHim duaH/duH duH doH mismax/mismax mismaxim $em/$em $emot $mot ktovet/ktov mispar misgeret yesod/yesod yesodot yesodi/yesod basis/basis bsisim besisi/besis $lav/$lav $labim $lav maqor/meqor meqorot meqori/meqor meqorit
gadol/gdol qaTan/qTan Hada$/Hada$ ya$an/ye$an `atiq/`atiq Tov/Tov ra`/ra` yafe/yaf yafa yafot mexo`ar/mexo`ar gavoah/gvoh gvoha gvohim gvohot namux/nemux 'arox/'aruk 'aruka qacar/qcar raHav/reHav car/car `amoq/`amuq `amuqa Hazaq/Hazaq Hala$/Hala$ kaved/kved qal/qal qa$e/qa$ qa$a qa$im mahir/mehir 'iTi/'iT Ham/Ham qar/qar yave$/yeve$ raTuv/reTuv naqi/neqiy meluxlax/meluxlax male'/mele' req/rEq patuaH/ptuH sagur/sgur qarov/qrov raHoq/reHoq rI'$on/rI'$on rI'$on/rI'$on 'aHaron/'aHron 'aHaronim $eni/$niy $niya $li$i/$li$ revi`i/revi` Hami$i/Hami$ $i$i/$i$ $vi`i/$vi` $mini/$min t$i`i/t$i` `asiri/`asir rabim/rab rabot rav/rab raba $one/$on $ona $onim $onot dome/dom doma domim zehe/zeh meyuHad/meyuHad meyuHedet ragil/regil muqdam/muqdam me'uHar/me'uHar naxon/nexon yadua`/yedu` yedu`a mefursam/mefursam pa$uT/p$uT murkav/murkav barur/brur Ha$uv/Ha$uv `iqari/`iqar `iqari/`iqar ra$i/ra$ ra'$i/ra'$ klali/klal praTi/praT ciburi/cibur ri$mi/ri$m le'umi/le'um le'umit bEnle'umi/bEnle'um bEnle'umit 'amiti/'amit 'ef$ari/'ef$ar bilti 'ef$ar muxan/muxan mesugal/mesugal `asuy/`asuy `aSuy/`aSuy `alul/`alul yaxol/yexol yexola carix/crix Hayav/Hayav racuy/recuy kday pa`il/pe`il mesukan/mesukan mesukenet baTuaH/beTuH bari'/bri' met/met Hayuni/Hayun Tiv`i/Tiv` Tiv`it mlaxuti/mlaxut melaxuti/melaxut moderni/modern poTencya nadir/nadir nafoc/nefoc roman romanTi/romanT male meHuda$/meHuda$ nosaf/nosaf qayam/qayam qavua`/qvu` zamin/zamin mat'im/mat'im mam$i/mama$ mama$i/mama$ mama$ yaqar/yeqar zol/zol `a$ir/`a$ir `ani/`aniy Tipe$/Tip$ Haxam/Haxam ca`ir/ce`ir zaqen/zqen mevugar/mevugar boded/boded $aqet/$qet $eqeT SameaH/SmeH `acuv/`acuv `ayef/`ayef ra`ev/re`ev came'/cme' 'afor/'afor lavan/levan levana $aHor/$Hor 'adom/'adum 'aduma 'adumim kaHol/kHul yaroq/yeruq yeruqa cahov/cehub cehuba katom/ktum varod/vrud Hum/Hum sagol/sgul
$gi'a/$gi' qurs/qurs sTaTisTiqa 'arxeologya psixologya fiziqa kimya biologya geografya geografi/geograf maTemaTiqa Texnologya/Texnology Texnologi/Texnolog filosofya 'eqonomi/'eqonom demografi/demograf 'eleqTroni/'eleqTron 'eleqTronit digiTali/digiTal proTon/proTon 'aTom/'aTom 'aTomim 'eleqTron/'eleqTron moleq mEman Hamcan qrina/qrin qrinot Halqiq/Halqiq layzer pulsar 'or HaSifa/HaSif Texniqa/Texniq
'ameriqa 'ameriqa'i/'ameriqa' 'ameriqani/'ameriqan 'ameriqa'it 'Eropa 'Eropa'i/'Eropa' 'Eropit 'asya 'afriqa 'afriqa'i/'afriqa' 'avsTralya yiSra'el yiSra'eli/yiSra'el yeru$alayim tel 'aviv Hefa nEgev micrayim micri/micr yarden levanon suriya `iraq 'iran Turqya Turqi/Turq yavan yewani/yewan romi/rom roma' 'iTalya 'iTalqi/'iTalq carfat carfati/carfat germanya germani/german sfarad sfaradi/sfarad 'angliya 'angli/'angl 'anglit briTanya briTi/briT rusya rusi/rus polin polani/polan hodu hodi/hod sin sini/sin yapan yapani/yapan qanada qanadi/qanad brazil meqsiqo 'argenTina $wedya norwegya denmarq finland holand belgya $wEc 'osTriya 'uqrayna `aravi/`arav `aravit `aravim sovyeTi/sovyeT balTi/balT 'aTlanTi/'aTlanT laTini/laTin laTinit
mo`aca/mo`ac mo`acot mo`ecet va`ad wa`ada/wa`ad wa`adat 'irgun/'irgun 'irgunim r$ut/r$uy r$uyot ra$ut/ra$uy hanhala/hanhal minhal/minhal nihul/nihul mem$alti/mem$alt soxnut/soxnuy soxen/soxn soxnim $liTa/$liT $ilTon/$ilTon $ilTonot Hacer melon ca`ad/ce`ad ce`adim mivca`/mivca` mivca`im kawana/kawan maga`/maga` `emda/`emd `emdot taHarut/taHaruy matHare/matHar Haqira/Haqir to`elet nezeq/nezaq nzaqim nezaqim pacua`/pcu` pcu`im harug/harug hafgana/hafgan hafganot meHa'a/meHa' meHa'ot haclaHa bniya bnya haqama/haqam haqamat hitraHavut hitpatHut/hitpatHuy hitqadmut `aliya/`aliy yerida/yerid knisa/knis knisot yeci'a/yeci' yeci'at hagira/hagir hagirat biqur/biqur biqurim biqoret biqorot $eHrur $imu$/$imu$ $imu$im limud/limud limudim lemida ktiva/ktiv qri'a/qri' dibur/dibur diyun/diyun sixsux/sixsux qi$ur/qi$ur piTuaH/piTuH hafsaqa/hafsaq hitnagdut hitnahagut/hitnahaguy ma$ber/ma$ber sikun/sikun sikunim sakana/sakan sakanot 'azhara/'azhar 'azharat 'azharot pele' pesel/psal pislE piramida/piramid piramidot par`o/par`o qever/qvar qvarim $ulTan qesar/qEsar qEsar/qEsar 'imperya/'impery $o$elet/$o$al `atiqot muze'on/muze'on muze'onim giTara/giTar psanTer/psanTer
'aHer/'aHer 'aHeret/'aHer 'aHerim 'aHerot rov/rub brit/brit brit pa`am/pa`am pe`amim maspiq/maspiq yaHid/yeHid yeHida/yeHid yeHidot yeHidat mana/man manat manot cewet/cwat cewet/cwat `elyon/`elyon mezeg tor/tor tiq$oret qodem/qodm qodemet 'Erua`/'Eru` $ayiT qaron/qron qronot pereq/praq praqim savir/svir nirHav/nirHav mevusas/mevusas mevuseset ya$ir/ye$ir tixon/tikon tixoni/tixon benayim dover/dovr brit $Erut/$Erut colelet/colel colalot mit`an/mit`an miT`an/miT`an ycira/ycir yecira/yecir yecirat yecirot Hawaya/Haway Hawayot zar/zar hit`alelut/hit`aleluy medubar/medubar din/din taHum/tHum taHum tHumim tHumE Ta`ana/Ta`an Te`ana Ta`anot tHila to'ar/to'ar to'ar ribua`/ribu` cafuy/cfuy pliTa/pliT pEru$/pEru$ populari/popular `acma'ut `anaq/`anaq `anaf/`anf `anaqit `oteq/`otaq nativ/netiv ne$ima/ne$im nikar/nikar nagua`/negu` meduyaq/meduyaq kavod/kvod TvaH TwaH yaciv/yeciv Hamur/Hamur Hamura Hamurim HErum Hinux Hinuxi/Hinux Homer/Homar Had/Had Hadim Havit/Haviy Haviyot zrima/zrim wiza/wiz refu'i/refu' refu'a/refu' qoTev/qTav hafra`a/hafra` mofa`/mofa` mofa`im wa`ad/wa`ad 'uklusiya/'uklusiy 'uklosiya/'uklosiy 'uklosiyat golmi/golm qace/qc qcE pa`ar/pe`ar pe`arim ye$iva/ye$iv hachara/hachar hacharat 'emun/'emun 'ot/'otot 'otot 'ocar/'ocr ta$lil/ta$lil targum/targum tirgum/targum ta`avura/ta`avur ta`avurat tnay/tna' tna'im tna'E talul/tlul taluy/tluy tlula tofa`a/tofa` tofa`ot tguva/tguv tguvot $tiya/$tiy $efa` $alwa $ituf/$ituf $ituf $vil/$vil $'ar $e'ar qrum krum mizraHa cafona daroma ma`arava ci/ci ciyim cunami/cunam pariT/priT priT/priT priTim priTE pas/pas pasim pnimi/pnim fizi/fiz fizit poleT/polT `aSor/`aSor `aSorim `oreq/`orq `orqim `ocma/`ocm `ocmat `ocmot `oyen/`oyn `oyenet natun/netun netunim netunE noxeHut noaH/noH noHut noHiyut noga nehedar/nehedar nehederet metaH/mtaH mi$qa` mi$qa`/mi$qa` mi$qa`im me$utaf/me$utaf merHaq meruHaq/meruHaq mequwan/mequwan maHmad mutar/mutar mawet/mot moto mota moreset more$et moqed/moqd munaH/munaH munaHim muvan/muvan mediniyut/mediniyuy mediniyuyot me'afyen/me'afyen mniya/mniy meni`a/meni` mni`a mni`at yater/yeter yeter ya`ad/ya`ad ya`adim ya`adE yiHudi/yiHud Ho$e$/Ha$a$ Ha$a$/Ha$a$ Ha$a$ot Haqla'ut Haqla'i/Haqla' Hiyuvi/Hiyuv Hoser/Hosr Had$ani/Had$an za`ir/ze`ir zum zug/zug zugot $amrani/$amran $i'/$i' $i'im $i'E hacba`a/hacba` haca`a/haca` haca`at haca`ot pere' pli$a/pli$ ha`anaqa/ha`anaq seqer/sqar sqarim neHita/neHit nHita neHitat mafqeaH/mafqeH mefaqeaH/mefaqH mapal/mapal mapalim mapalE ma`acar/ma`acar mesila/mesil mesilot memuqam/memuqam memuqemet mo`adon/mo`adon he'ara/he'ar lahav/lehav watiq/watiq va`ada diyur gar`in/gar`in gar`ini/gar`in ga`a$ har 'alefbEt 'i$um/'i$um 'i$umim daf/dap dapim dovrE galgal/galgal gi$a/gi$ gi$ot gi$at gdud/gdud qecev/qicb `aruc/`aruc signon/signon nesiba/nesib nesibot moral mored/mord baxir/bxir bxirim biluy/biluy zehirut zhirut zahir/zehir hEqef/hEqep hEqefim gil/gil gilE gila'im 'a$ray/'a$ra' 'e$/'i$ 'amanut 'omanuti/'omanut 'amur/'amur 'amura 'amurim 'aHra'i/'aHra' 'aHrayut 'avTaHa/'avTaH tSumat tSumet tarmil/tarmil tarmila'ut tacpit/tacpiy tecuga/tecug tcuga tafqid/tafqid ta`arif/ta`arif ta`arovet te`ala/te`al te`alot te`alat toxnit taxnit/taxniy tzuna tosefet/tosaf tosafot taw/taw tawim tawE tovana/tovan tovanot tehuda tigboret tavlin/tavlin te'oreTi/te'oreT Srefa/Sref SrEfa SirTuT/SirTuT SirTon/SirTon $alem/$lem $lema $lemim $lili/$lil $imur/$imur $oHad $iwyon $eveT/$ivT $vaTim $aviT/$aviT recef/rcaf recini/recin ra`am/re`am ra`il/re`il rexes/rixs rax/rak rica/ric ricat roman/roman romanim rova`/rov`a rova`/reva` ravua`/rvu` ra'uy/re'uy ra'uya qa$iaH/q$iH qarqa`/qarqa` qarqa`ot qecef qanyon/qanyon qen/qin qipul/qipul qeTa`/qTa` qTa`im qTa`E cafuf/cfuf cfifut cel/cl clalim cayid cdadi/cdad pi$pe$/pi$pe$ pi$pe$im pluma/plum piquaH/piquH pigum/pigum paHman pumbi/pumb `et/`it `itim `arixa/`arix `iqvi/`iqv `iqviyut `aqvi/`aqv `aqev/`aqb `aqevim `iqev/`iqv `acira/`acir `acab/`acab `acabim `acabi/`acab `amimut `amid/`amid `iwaron `idan/`idan `iwer/`iwr `iwrim sapaq/sapaq sfaqim sapaqE snif/snif sam/sam samim sxum/sxum sipun/sipun siman/siman simanim simanE sukart sukarti/sukart seder/sdar sidrE sagsoget/sagsog savlanut savlani/savlan nefec nifnuf ne`ara niSu'im nisu'in nayad/nayad neTila/neTil nTila neTiya/neTiy nof/nof nofim no`ar nozel/nozl nozlim nahug/nehug mitnadev/mitnadv to$av/to$av ma`aTafa/ma`aTaf meser/msar msarim masax/masak masakim masakE mexarsem/mexarsem mi$or/mi$or maHzor/maHzor maHzori/maHzor meHwa/meHw mizran/mizran mizron/mizron mezahem/mezahm mezahamim musag/musag musagim mo$av/mo$av moqe$/moq$ mucaq/mucaq mo`amadut/mo`amaduy mo`amaduyot mo`amad/mo`amad mo`ed/mo`ad moT/moT mahuti/mahut mahut mehadeq/mehadq midron/midron madbeqa/madbeq madbeqet magaf/magap magafayim megurim meguwan/meguwan migvan megahec/megahec 'orxim 'oreaH/'orH me'areaH/me'arH
qiyum/qiyum SiHa/SiH SiHot SiHat Saxar Sar takliT/takliT halva'a/halva' ribit $lixa/$lix $aliaH/$liH $liHut $liHa hitnag$ut/hitnag$uy $aHar zriHa/zriH $qi`a/$qi` cofe/cof cofim qore'/qor' qor'im 'ohed/'ohad 'ohadim macbi`/macbi` macbia`/macbi` maqom ma`avar/ma`avar ma`avarim ma`avada/ma`abad ma`abada/ma`abad ma`abadat ma`abadot ma`aqav maHsor/maHsor maHsom/maHsom maHane mizug/mizug mecula$/mecula$ me$ula$/me$ula$ 'ofna/'ofn 'ofnat 'ofnati/'ofnat 'opera/'oper 'operot kore/kor kiwun/kiwun kiwunim kfor karTis kfafa/kfaf lmida levu$/levu$ laHac/lHac lHacim laHmaniya/laHmaniy lahiT/lehiT liga/lig liwa/liw luaH/luH luHot loHem/loHm loHama/loHam likud mevaqer/mevaqr meri nasix/nsix nsixa nsixut nixbad/nixbad ne'um/ne'um ne'umim nohal/nohal nehalim nigun/nigun nisuy 'afela 'axifa/'axif 'axzari/'axzar 'aluf 'omed 'umdan/'umdan 'osef/'osap 'osafim 'aruc
`aSarot `aSrot me`orav/me`orav moda`a/moda` daq/daq tHila/tHil perot/perot pErot `ez/`iz meHir/meHir ko$er/ko$r he'ara/he'ar wa`ada hofa`a/hofa` tut/tut toxniyot taxnit/taxniy $eveT/$ivT ma'azan/ma'azan ma'azen rexi$a/rexi$ rxi$a/rxi$ qaTin/qTin laqut/liqu qabala/qabal qabalat lel lEl Tova/Tov Hanqan Hiluc/Hiluc zira/zir zihuy/zihuy lawyan/lawyan hi$tatfut/hi$tatfuy har$a`a/har$a` dirug/dirug geza`/giz` kafri/kafr kibuy/kibuy `ivri/`ivr ye`ilut yore$/yor$ yuqrati/yuqrat yoneq/yonq yonqim yomi/yom yomyomi/yomyom yedidutI yediduti/yedidut yaba$ti/yaba$t yabe$et Tare$et Teref Tofes/Tofs Hefec/Hafac Haser/Hasr Hamcan Helbon/Helbon Hicon/Hicon Hiconi/Hicon Hor/Hor Humca/Humc HuT/HuT Had$anut Havila/Havil zaquq/zequq zaquf/zequf hitnag$ut hitmayenut tmuta 'axzariyut $eleT/$ilT $laTim ribonut qarHon/qarHon ca`ar calam/calam calul/clul cinor/cinor cinorot para$/para$ hafala/hafal picuc/picuc hafHata/hafHat hafuk/hafux `atidi/`atid ha`araxa/ha`arax `iqaron/`eqron `eqronot `agala/`agal stam hasmaxa/hasmax sikuy/sikuy sikuyim saHar nexes/nixs nxasim noxeHi/noxeH nevet matmid/matmid mi$mar/mi$mar ma$'av/ma$'ab ma$'abim merkaziyut hamca'a/hamca' mimca'/mimca' mamlaxa/mamlax maxria`/maxri` mexes/mixs maxon/mexon miqum/miqum muca`/muca` medurag/medurag mivcar/mivcar leHima/leHim loa`/lo` kari$/kri$ hexana/haxan haxana/haxan haxla'a/haxla' kevel/kabl yeri/yer yecur/yecur yecurim yalid/yelid yore/yor hebeT/hebeT hEbeT/hEbeT Haqiqa/Haqiq Hevrati/Hevrat hora'a/hora' hon haga`a/haga` giluy/giluy hegyoni/hegyon berex/birk birkayim birkE bos/bos boleT/bolT 'a$uri/'a$ur 'eno$ut 'eno$i/'eno$ 'elohi/'eloh 'ukaf/'ukap 'ahuv/'ahub 'ahuva de$e' deqel/diql diqduq dfus/dfus dlifa/dlif diyuq/diyuq daHus/dHus dor/dor dorot girsa/girsa' garua`/gru` galuy/gluy gihuc giz`i/giz` gur/gur gufani/gufan guma/gum gavi$/gvi$ gavi$im ge'ut taHtit taHton/taHton taHtoni/taHton $eten $ilhE racon/recon bar baqbuq/baqbuq pras/pras piqud/piqud mifrac/mifrac bEti/bEt bEnoni/bEnon biTuy/biTuy biyuv He$bon/He$bon Ho$ex bor/bor boger/bogr dmama dlilut bidud 'efroaH/'efroH 'afiya 'aspaqa/'aspaq 'amana/'aman 'oman 'omanit 'alHuTi/'alHuT 'izun/'izun 'iHsun 'orex/'ork 'ovdan 'avHun ta$tit/ta$tiy tarnegol/tarnegol tarmit targil/targil tirgul/tirgul tiqra/tiqr taqef/tqef taqana/taqan taqanon taqin/teqin tqufati/tqufat tifqud/tifqud tfisa/tfis tfuqa/tfuq ta`atua`/ta`atu` ta`aruxa/ta`arux ta`anug/ta`anug te`uda/te`ud tasmin/tasmin tismonet tasmonet tiskul/tiskul tanin/tanin tanur/tanur tnuHa/tnuH tamlil tmixa/tmix tmidi/tmid tluna/tlun taxuf/txuf tiras tinoq/tinoq tinoqot tibul te'ur/te'ur taHtoni taHaruti/taHarut tHiya/tHiy tHu$a/tHu$ taHbir tizmoret/tizmor toqpani/toqpan tofet toses/toss tuki/tuki toda`a/toda` to'em/to'am tahaluxa/tahalux tadir/tedir tigbur/tigbur tav$il/tav$il tavnit/tavniy te'ura/te'ur ta'agid/ta'agid $ar$eret/$ar$ar Sarid/Srid SridE $aqed/$qed Saq/Saq $a`a$ua`/$a`a$u` $a`aruriya/$a`aruriy $a`ar $astom/$astom $nati/$nat Smixa/Smix hefre$/hefre$ me'uban/me'uban $il$ul $alal $lila/$lil $axrut $xena/$xen $en/$in $imua`/$imu` $ikor/$ikor $ayax/$ayax $ayexet $iTafon/$iTfon $idur/$idur $ibu$/$ibu$ $Tar/$Tar $aTuaH/$TuH $aHaq/$Haq $aHefet $aHafot Hayzar/Hayzar $iHzur/$iHzur zan/zan $utaf/$utap $utafut/$utafuy $ore$/$or$ $um$um $owe/$ow $oded/$oded hitnasut/hitnasuy txula/txul hat'ama/hat'am ha$zara/ha$zar calban/calban simun/simun solan/solan sugya/sugy ne'e$am/ne'e$am Tabla/Tabl Tavla/Tavla' Tavla'ot Ha$ud/Ha$ud haTava/haTav hagiya/hagiy goral/goral $adrug/$idrug $idrug $igrati/$igrat $agrirut $agrir/$agrir $aguy/$guy $igra/$igr mosad/mosd mosad/mosad mosdot $vita/$vit $vav/$vav $e'ifa/$e'if $'ifa/$'if $a'aga/$a'ag ra$lani/ra$lan re`ala/re`al ra`al ra`ya/ra`ay rexina/rexin rexu$ ri$ayon/ri$yon rI$yonot rEq/rEq riq/rEq rimon/rimon rEHani/rEHan reaH/rEH rEaH/rEH rEHot rihuT ribuy raHfan/raHfan rofef/rofef roma'i/roma' roma'it ruHani/ruHan ruHaniyut
qiconi/qicon sulya/suly miTbaH $evaH/$vaH $vaHim yocer/yocr yocrim pa`il/pe`il pe`ila harisa/haris harisot harisat 'uma/'um 'umot 'umat qadum/qdum rexiva/rexiv rxiva meyumanut/meyumanuy meyuman/meyuman marbit re$ima/re$im re$imot re$imat me$i Tohara/Tohar mecuyan/mecuyan mecuyanut qTi`a/qTi` qaTya haqafa/haqaf haqafat qurs/qurs qursim finansi/finans pinansi/pinans kehe/keh kehim piTriya/piTriy piTriyot haxlala/haxlal haxlalat $iTHi/$iTH $iTHit $iTHE neyTrali/neyTral neyTraliyut hasdara/hasdar qane/qan qanim miqcav/miqcab miqcabim mci'ut meci'ut meci'uti/meci'ut nicul/nicul masnen/masnen `odpim `odef/`odp `odefet mavHin/mavHin maTbea`/maTbe` maTbe`ot moHi moHot moaH/moH haskama/haskam haskamat Haver/Haver sibuv/sibub ha`ala/ha`al miluy/miluy hanHaya/hanHay hanHayot haf`ala/haf`al hafaca/hafac hafacat hav`ara/hav`ar haTala/haTal hazmana/hazman hazmanot hasbara/hasbar hastara/hastar haxana/haxan ha$qa`a/ha$qa` ha$qa`ot ha$va'a/ha$va' haqrava/haqrav hafHada/hafHad hafrada/hafrad hafsaqat 
$ulHan sapa/sap Hatula/Hatul 'arnav/'arnav 'arnavim parpar/parpar cav/cab kivsa/kivs tarnegolet qof qofim dubi/dub gamal/gmal gmalim Hamor/Hamor ze'ev/ze'ev ze'evim $u`al/$u`al tuki 'axila Hem'a dva$ bEca bacal/bcal $um gezer/gizr Hasa/Has qi$u'/qi$u' tiras tut limon/limon 'avaTiaH/'avaTiH melon `anavim `enav glida `ugiya/`ugiy `ugiyot tered peTruziliya mic maHavat sir/sir sirim magevet/magav sabon mivre$et mi$xa/mi$x mar'e/mar'
katef/ktef ktefayim berex birkayim 'ecba` cavar 'af lexi/lex Haze/Haz yaroq mix$ol/mix$ol maHsan/maHsan maHsanim mirpeset ga$um/g$um 'afuna/'afun `oged
nexda/nexd neked nexed savta/savt gis/gis gisa/gis Hatan/Hatan kala/kal kalot Hama Ham tinoqet ganenet morim kita $abat/$abat $abatot $abaton pesaH purim Hanuka sukot sHiya/sHiy brexa/brex brexat brexot masTiq/masTiq `iparon maHaq maHeq sargel yalquT/yalquT tarmil 'i$i/'i$ me`il garbayim magaf Halifa/Halif Halifot mi$qafayim Hagora/Hagor maTriya/maTriy Halon delet mazgan/mazgan meqarer/meqarr tanur mexona/mexon mexonot mexonat
$Erut/$Eruy $ErutE tixnit/tixniy toxniyot taxniyot `aruba/`arub macor/mecor mapa/map mapat mapot masa/mas ma'ayit hista`aglut hit'aqlemut HamcanI Hamcani/Hamcan hit'axzerut hi$tam$ut harari/harar masiq/masiq mataxti/mataxt kaspi/kasp kesef/ksap ksafim kaspE miSrad/miSrad miSradim bayit bEto bEta bEtam bEtenu bEti tfisa tluna tlunotav tzunati/tzunat tzuna tvuna/tvun tvuni/tvun $iryon/$iryon $iryonim Sarid/Srid $irbuT/$irbuT $pirit/$piriy me`unyan/me`unyan me`unyenet $axen/$xen $xena $xenut yaqir/yaqir $omem/$omm nacig/necig necigim nefaH qalqar picul/picul $hut $ehut $hiya/$hiy $adrug misgeret/misgar racin ragi$/regi$ ragua`/regu` pi$uT $av/$av qere$/qra$ qra$im qarpada/qarpad qariyera/qariyer qriTi/qriT qakao qacefet qec qapdani/qapdan qapdanit qesem/qism qismi/qism qnas/qnas qenes/qens qnasot qanibal/qanibal qalcyum qalpi qlala/qlal qilelat qlipa/qlip qlip qlasi/qlas qlasit qlasiyim qayaq/qayaq qiduaH/qiduH qibolet qaTanTan/qTanTan qTanTana qTanTanot qaTlani/qaTlan qaTlanit qo$i/q$ay qofsa/qufsa' qufsa/qufs qufsa'ot qufsat qosem/qosm qomec qoTer/qoTr qod/qod qodim qubiya/qubiy caw/caw cawim cafiya/cafiy cfiya cenzura cimHiya/cimHiy camud/cmud cmuda clila/clil calil/clil caluy/cluy caluya cimer/cimer cimerim cuq/cuq cuqim cura/cur co`ani/co`an conen/conn codeq/codq cava'/cva' cva'ot ce'eca'/ce'eca' co'n peteq/ptaq ptaqim petaH/pitH pitHE pa$Tut par`o praqliT/praqliT praqTiqa/praqTiq pirsum pirsomet/pirsum pirsumot parnasa/parnas priHa/priH prida/prid pruTa/pruT parwar/parwar parwarim parwa/parw pere' pir'i/pir' par'i/par' pa`amon/pa`amon psolet pisga/pisg pisgat panter/panter pnay plili/plil pelili/plil plada peleg/palg pisa/pis pisat pisuq/pisuq pinati/pinat pinuy/pinuy filosof/filosof filosofi/filosof piquaH piHut/piHut pigua`/pigu` pigu`im pigu`E paTent/paTent peHam poreT/porT forum/forum pal$ani/pal$an pal$anut pol$anut pab/pab pabim `arsal/`arsal `erani/`eran `armon/`armon `arema/`arem `aqrav/`aqrab `aqrabim `acum/`acum `acuma `acumim `amit/`amit `amitim `amus/`amus `amusE `amum/`amum `amud/`amud `axbero$/`axbero$ `aqifa/`aqif `ikul/`ikul `ikuv/`ikuv `ayiT/`ayT `ibuy `aziva/`aziv `o$er `ocmati/`ocmat `onati/`onat `onatiyim `one$/`on$ `omes/`oms `ovi `avera/`aver `averot sarTan/sarTan sarTanim scena/scen se`ara/sa`ar se`if/se`if se`uda/se`ud slida simTa/simT sika/sik sayif siyur/siyur siyurim sidan sibolet saHlav/saHlab sHiTa/sHiT soter/sotr sulTan/sulTan sedeq/sdaq sdaqim sadir/sdir sdirut sdura/sdur sgan/sgan sgregacya
ni$leT/ni$laT naSuy/neSuy neSu'a nesi'a/nesi' neSi'a/neSi' neSi'ot neqama/niqm nqama niqmat neqi$a/neqi$ neqeva/neqev neqevot naci/nac nacim nifla'/nifla' nifla'ot nefila/nefil nistar/nistar nimus/nimus niHoaH/niHoH nigud/nigud nigudi/nigud nibuy/nibuy neTi$a/neTi$ neTiya/neTiy naTu$/neTu$ naTul/neTul naHu$/neHu$ neHi$ut neHu$a naHuc/neHuc neHucim normali/normal nora'i/nora' nora'/nora' nuq$e/nuq$ nofe$ nosea`/nos` nusaH/nusH nusHa/nusH nawad/nawad nawadim nugdan/nugdan nadiv/nediv nedivut nedava/nedav nagi$/negi$ negi$ut naci matematiqa'i/matematiqa' maTemaTi/maTemaT maTemaTiqa'i/maTemaTiqa' tamcit tamciti/tamcit matun/metun metuna metuHkam/metuHkam metubal/metubal mitboded/mitboded mi$qafa/mi$qaf mi$qefet/mi$qaf ma$qif/ma$qif mi$paTan/mi$peTan mi$paHti/mi$paHt mi$paHtit ma$kanta/ma$kanta' me$ubaH/me$ubaH meruqa'i/meruqa' miqre/miqr miqco`i/miqco` miqco`iyut maqsimali/maqsimal meqorav/meqorab maqbil/maqbil maqbila maca` mecoraf/mecorap macoq/mecuq macuq miflecet/miflac miflactiyut miflas/miflas miflagti/miflagt mifga$/mifga$ mifga$im mefager/mefagr ma`aqe/ma`aq me`acben/me`acben me`ayim me`uqal/me`uqal me`uTar/me`uTar masoq/masoq masoqim soHer/soHr soHarim mesubax/mesubak minzar/minzar nazir/nezir manoa` memuna/memun memutag/memutag mutag/mutag mutagim ma'agar/ma'agar ma'agarim li$ka/li$k li$kat malkodet/malkod malkodot milyarder/milyarder malaH/malaH malaHim mela'xuti/mela'xut mela'xutit mela'xutiyot kis/kis merucim miqrogal/miqrogal miqrosqop/miqrosqop mipuy/mipuy mi`uT/mi`uT misyon/misyon misTi/misT mineral/mineral mineralim miniyut minibus/minibus memad/memad mEmad/memad mEtabi/mEtab meyu$an/meyu$an meyo`ar/meyo`ar mitpaHat/mitpaH miTpaHat/miTpaH meToraf/meTorap meTupa$/meTup$ maHaT/meHaT maHaza'i/maHaza' meHusan/meHusan maziq/maziq mizHelet/mizHal mezoham/mezoham mutax/mutak muqaf/muqap mucpan/mucpan muclaH/muclaH mucav/mucab mufta`/mufta` mofet/moft mufraz/mufraz mu`aT/mu`aT mu`adaf/mu`adap musar musari/musar musmax/musmax moledet/molad muTma`/muTma` muzar/muzar muzarim model/model modelim modi`in mud'ag/mud'ag muvTal/muvTal muvHan/muvHan mu'ar/mu'ar mehandes/mehands miqTa`/miqTa` mamTera/mamTer hon mehuma/mehum mehumot ha$`ara/ha$`ar ha$`arot hergel/hergel hergelim hamon/hamon hamonE hinduizm gulgolet/gulgol 'ofi dafdefan/dafdefan medyum/medyum medusa/medus madhim/madhim mad'ig migra$/migra$ magla$/magla$ magla$ayim megohac/megohac bimuy mevu$al/mevu$al mevucar/mevucar mevuyat/mevuyat mevuTa/mevuTa' 'etgar/'etgar 'etgarim ma'axal/ma'axal ma'axalim 'ofyan me'ulac/me'ulac me'uxlas/me'uxlas 'ohel/'ohal 'ohalim tEva/tEv tEvot thila tehila taglit/tagliy tagliyot $aliT/$aliT $iqum/$iqum $ipuT/$ipuT $inua` $iHrur la$on le$oni/le$on $'aftani/$'aftan $a'aftan/$a'aftan rewaHa ro`e/ro` ra`a$ qi$uT/qi$uT qicuc/qicuc qonsola/qonsol cafar/capar caparim cedeq pe$ara/p$ar p$ara
"""

# Verbs. Strong verbs of the active simple stem by their past (~a: a in the future), the other stems by their past alone;
# irregular ones in full, with colons: past, present, future, infinitive.
VERBS = """
katav qara'~a lamad~a Hazar:Hozer:yaHzor:laHzor `avad:`oved:ya`avod:la`avod `amad:`omed:ya`amod:la`amod `azar:`ozer:ya`azor:la`azor `acar:`ocer:ya`acor:la`acor `azav:`ozev:ya`azov:la`azov `avar:`over:ya`avor:la`avor `ana:`one:ya`ane:la`anot `ala:`ole:ya`ale:la`alot `aSa:`oSe:ya`aSe:la`aSot haras:hores:yaharos:laharos harag:horeg:yaharog:laharog hafax:hofex:yahafox:lahafox Ha$av:Ho$ev:yaH$ov:laH$ov Hatam:Hotem:yaHtom:laHtom Hatax:Hotex:yaHtox:laHtox Haya:Hay:yiHye:liHyot Halam:Holem:yaHalom:laHalom Haqar:Hoqer:yaHqor:laHqor Hafar:Hofer:yaHpor:laHpor Haca:Hoce:yeHece:laHacot Hala:Hole:yeHele:laHalot
'amar:'omer:yo'mar:lomar 'axal:'oxel:yo'xal:le'exol 'ahav:'ohev:yo'hav:le'ehov 'asaf:'osef:ye'esof:le'esof 'asar:'oser:ye'esor:le'esor 'avad:'oved:yo'vad:le'evod
halax:holex:yelex:lalexet ya$av:yo$ev:ye$ev:la$evet yarad:yored:yered:laredet yaca':yoce':yece':lace't yada`:yodea`:yeda`:lada`at yalad:yoled:yeled:laledet ya$an:ya$en:yi$an:li$on yacar:yocer:yicor:licor yara':yare':yira':liro' yaxol::yuxal: nasa`:nosea`:yisa`:linsoa` natan:noten:yiten:latet nafal:nofel:yipol:lipol naga`:nogea`:yiga`:laga`at naSa':noSe':yiSa':laSet naHat:noHet:yinHat:linHot nahag:noheg:yinhag:linhog na`al:no`el:yin`al:lin`ol naqaT:noqeT:yinqoT:linqoT laqaH:loqeH:yiqaH:laqaHat
qam:qam:yaqum:laqum ba':ba':yavo':lavo' $am:$am:ya$im:la$im Sam:Sam:yaSim:laSim $ar:$ar:ya$ir:la$ir gar:gar:yagur:lagur rac:rac:yaruc:laruc zaz:zaz:yazuz:lazuz met:met:yamut:lamut Tas:Tas:yaTus:laTus $av:$av:ya$uv:la$uv naH:naH:yanuaH:lanuaH dan:dan:yadun:ladun $aT:$aT:ya$uT:la$uT cad:cad:yacud:lacud nad:nad:yanud:lanud
raca:roce:yirce:lircot ra'a:ro'e:yir'e:lir'ot qana:qone:yiqne:liqnot bana:bone:yivne:livnot $ata:$ote:yi$te:li$tot qara:qore:yiqre:liqrot pana:pone:yifne:lifnot baxa:boxe:yivke:livkot ta`a:to`e:yit`e:lit`ot saHa:soHe:yiSHe:liSHot naTa:noTe:yiTe:linTot gava:gove:yigbe:ligbot zaxa:zoxe:yizke:lizkot cafa:cofe:yicpe:licpot tala:tole:yitle:litlot dama:dome:yidme:lidmot
$ama`~a pataH~a sagar $amar zaxar $axaH~a $alaH~a caHaq~a qafac gamar $avar barax:boreaH:yivraH:livroaH baraH~a qara`~a ca`ad~a ca`aq~a safar $axav~a lava$~a raxav~a baHar~a baHan~a maca'~a Sana'~a paga`~a paga$ patar $alaT maxar ma$ax $axan $afax saraq saxar safag sagad racaH~a ra$am raqad qavar qava`~a qaTaf qalaT qa$ar gadal~a gavar~a gala$ gazar garam dara$ daHaf~a dafaq dalaq darax baTaH~a badaq balam bala`~a kava$ kalal paHad~a parac pasaq pasal pa`al~a pasa`~a para$ paTar tamax taqaf tafas taram samax saval laHac~a ramaz radaf raHac~a zaraH~a zaraq $axar $a'al~a $a'av~a carax camaH~a cavar `arax:`orex:ya`arox:la`arox `aqav:`oqev:ya`aqov:la`aqov qaTal Hadar:Hoder:yaHdor:laHdor Hasam:Hosem:yaHsom:laHsom Hasax:Hosex:yaHsox:laHsox $afaT $aqal $aqa` ma$al
diber siper $ilem limed biqe$ Sixeq SiHeq biqer kibed Hibeq HipeS Hipes Hika Hiber Hileq Hizeq Hide$ $ider $ina $iper $ibeaH $ixnea` $iqer $ilev gidel gila tiqen tixnen te'er Tipel Tiyel Tipes ciyer cilem cilcel cipa ciyen bi$el biTel biTe' biTeaH bice` bicea` bidel dimyen 'irgen 'ibed 'if$er 'i$er 'ixzev 'iyem 'imen 'imec 'iHed `icev `ibed `irev `iqev `oded `orer nihel niqa niceaH nisa niSeq niteaH niHe$ niteq sibev sibex siyem siyeaH sider siken sikem sixsex sipeq qibel qiyem qidem kiven kisa kila qicer qilqel piteaH pina pizer pireq pirsem rige$ rixez ripe' mile' mina mimen mime$ mizeg viter ziha yi`ec yice' yiceg yibe' yised yi$em yiHes yiHes giyes te'em
hitHil higia` hisbir hizmin hirgi$ hiclia hicliaH hexin:mexin:yaxin:lehaxin hevi':mevi':yavi':lehavi' heqim:meqim:yaqim:lehaqim hevin:mevin:yavin:lehavin he$iv:me$iv:ya$iv:leha$iv hecia` hicia` hici hicig:macig:yacig:lehacig hicil:macil:yacil:lehacil hikir:makir:yakir:lehakir higi$:magi$:yagi$:lehagi$ hipil:mapil:yapil:lehapil hibiT:mabiT:yabiT:lehabiT hisig:maSig:yaSig:lehaSig hiSig:maSig:yaSig:lehaSig hisi`:masia`:yasia`:lehasia` hodia`:modia`:yodia`:lehodia` hoci':moci':yoci':lehoci' horid:morid:yorid:lehorid hosif:mosif:yosif:lehosif hovil:movil:yovil:lehovil hofia`:mofia`:yofia`:lehofia` hoda:mode:yode:lehodot hora:more:yore:lehorot ho$iv:mo$iv:yo$iv:leho$iv hoxiaH:moxiaH:yoxiaH:lehoxiaH ho`il:mo`il:yo`il:leho`il heTis:meTis:yaTis:lehaTis he`ir:me`ir:ya`ir:leha`ir he'ic:me'ic:ya'ic:leha'ic heziz:meziz:yaziz:lehaziz
hir'a:mar'e:yar'e:lehar'ot hi$qa:ma$qe:ya$qe:leha$qot he`ela:ma`ale:ya`ale:leha`alot hika:make:yake:lehakot hifsiq hifsid hifHid hifri` hifria` hifrid hifcic hif`il hiqdim hiq$iv hiqlid hiqliT hiqTin hiqrin hiqriv hiqcia` higdil higdir higbil higbir hidgim hidgi$ hidliq hidrix hi$pia` hi$lim hi$lix hi$mid hi$mia` hi$qia` hi$va:ma$ve:ya$ve:leha$vot hi$'ir himlic him$ix himci' himHi$ hinhig hinmix hinciaH hiskim hismix histir hirviaH hirHiv hirHiq hirkiv hir$a:mar$e:yar$e:lehar$ot hir$im hixnis hixHi$ hixpil hixriz hixriaH hexil:mexil:yaxil:lehaxil hitqin hitria` hidpis hiTbia` hiTric hivTiaH hivdil hivri' hivriaH hivHin hizhir hizkir hecic:mecic:yacic:lehacic he`edif:ma`adif:ya`adif:leha`adif he`evir:ma`avir:ya`avir:leha`avir he`esiq:ma`asiq:ya`asiq:leha`asiq he`erix:ma`arix:ya`arix:leha`arix he`eniq:ma`aniq:ya`aniq:leha`aniq he`emid:ma`amid:ya`amid:leha`amid he'emin:ma'amin:ya'amin:leha'amin he'erix:ma'arix:ya'arix:leha'arix he'e$im:ma'a$im:ya'a$im:leha'a$im heHliT:maHliT:yaHliT:lehaHliT heHlif:maHlif:yaHlif:lehaHlif heHziq:maHziq:yaHziq:lehaHziq heHzir:maHzir:yaHzir:lehaHzir heHel:meHel:yaHel:lehaHel
hitqa$er hitrakez hitmaqed hitlabe$ hitqadem hitpateaH hitqarev hitraHeq hitHaten hitHaber hitHazeq hitmoded:mitmoded:yitmoded:lehitmoded hitxonen:mitxonen:yitxonen:lehitxonen hitpocec:mitpocec:yitpocec:lehitpocec hitbonen:mitbonen:yitbonen:lehitbonen hit`orer:mit`orer:yit`orer:lehit`orer hi$tame$:mi$tame$:yi$tame$:lehi$tame$ hi$tatef:mi$tatef:yi$tatef:lehi$tatef hi$tana:mi$tane:yi$tane:lehi$tanot hi$taper:mi$taper:yi$taper:lehi$taper hi$talem:mi$talem:yi$talem:lehi$talem histakel:mistakel:yistakel:lehistakel histader:mistader:yistader:lehistader histayem:mistayem:yistayem:lehistayem hicTaref:micTaref:yicTaref:lehicTaref hizdamen:mizdamen:yizdamen:lehizdamen hit`alem hit`amel hit`aqe$ hit`aseq hit`ayef hitga`gea` hitgala:mitgale:yitgale:lehitgalot hitgaber hitgayes hitnaged hitnahag hitnacel hitpalel hitparec hitparsem hitpaTer hitpa$eT hitpa`el hitqabel hitqayem hitqaleaH hitqarer hitra'ayen hitragel hitrage$ hitraHe$ hitraHev hitraseq hitbases hitbaTe' hitbager hitlonen:mitlonen:yitlonen:lehitlonen hitmale' hitmame$ hityaHes hityaded hitya$ev hitya`ec hit'aHed hit'amen hit'ahev hit'amec hit'a$pez hit'areaH hitkatev hitkawen hitkanes hitHamem hitHalef hitHaleq hitHapes
nixnas:nixnas:yikanes:lehikanes nir'a:nir'e:yera'e:lehera'ot nimca':nimca':yimace':lehimace' ni$'ar:ni$'ar:yi$a'er:lehi$a'er nifga$:nifga$:yipage$:lehipage$ nifga`:nifga`:yipaga`:lehipaga` niftaH:niftaH:yipataH:lehipatEaH nigmar:nigmar:yigamer:lehigamer nilHam:nilHam:yilaHem:lehilaHem ni$bar:ni$bar:yi$aver:lehi$aver nivna:nivne:yibane:lehibanot nivHar:nivHar:yibaHer:lehibaHer nivdaq:nivdaq:yibadeq:lehibadeq nigram:nigram:yigarem:lehigarem niqra':niqra':yiqare':lehiqare' niqba`:niqba`:yiqava`:lehiqava` ni$ma`:ni$ma`:yi$ama`:lehi$ama` nizkar:nizkar:yizaxer:lehizaxer nir$am:nir$am:yira$em:lehira$em nimna`:nimna`:yimana`:lehimana` nimkar:nimkar:yimaxer:lehimaxer nimsar:nimsar:yimaser:lehimaser nim$ax:nim$ax:yima$ex:lehima$ex nolad:nolad:yivaled:lehivaled noda`:noda`:yivada`:lehivada` nocar:nocar:yivacer:lehivacer nosaf:nosaf:yivasef:lehivasef nosad:nosad:yivased:lehivased notar:notar:yivater:lehivater ne`elam:ne`elam:ye`alem:lehe`alem ne`ecar:ne`ecar:ye`acer:lehe`acer ne`eSa:na`aSe:ye`aSe:lehe`aSot ne'elac:ne'elac:ye'alec:lehe'alec ne'emar:ne'emar:ye'amer:lehe'amer neherag:neherag:yehareg:lehehareg neheras:neheras:yehares:lehehares nehene:nehene:yehane:lehanot nehefax:nehefax:yehafex:lehehafex neHca:neHce:yeHace:leheHacot neH$av:neH$av:yeHa$ev:leheHa$ev nix$al:nix$al:yika$el:lehika$el nixtav:nixtav:yikatev:lehikatev nicpa:nicpe:yicape:lehicapot nitan:nitan:yinaten:lehinaten nitqal:nitqal:yitaqel:lehitaqel nitfas:nitfas:yitafes:lehitafes nidra$:nidra$:yidare$:lehidare$ nidbaq:nidbaq:yidabeq:lehidabeq nic nicmad:nicmad:yicamed:lehicamed nirga`:nirga`:yeraga`:leheraga` nirdam:nirdam:yeradem:leheradem nirTav:nirTav:yeraTev:leheraTev nifrad:nifrad:yipared:lehipared nifsaq:nifsaq:yipaseq:lehipaseq nifTar:nifTar:yipaTer:lehipaTer
supar $ulam qubal buTal cuyan culam Hulaq tukan duwaH $una $upar $uxpal $ulav tuqan guda gudal 'urgan 'u$ar nuhal suyam sudar qucar qudam puzar pursam Hubar Huda$ kusa $uHrar $iHrer yucar yu`ad yusad Tupal buca` $udar duva
huzman huqam hugbal hugdar hu$lam hu$pa` hu$lax huTal hufcac hucag hur$a hurxav hurHav hu`avar hu`anaq hu`arax hu'a$am huHlaT huHlaf huHzar huHzaq hufsaq hufa`al hunhag huqla huqlaT huqda$ hudgam hudga$ hudpas hukar hukraz huxraz huxan hutqan hustar huvTaH huva'
nidun:nidon:yidon:lehidon higia`:magia`:yagia`:lehagia` nisa:menase:yenase:lenasot sirev yucag huca:muca':yuca': hefiq:mefiq:yafiq:lehafiq hegiv:megiv:yagiv:lehagiv hiciv:maciv:yaciv:lehaciv nimlaT:nimlaT:yimaleT:lehimaleT nizhar:nizhar:yizaher:lehizaher Ta`an:To`en:yiT`an:liT`on raxa$:roxe$:yirko$:lirko$ siya`:mesayea`:yesayea`:lesayea` siyea`:mesayea`:yesayea`:lesayea` na`:na`:yanua`:lanua` hinia`:menia`:yania`:lehania` henia`:menia`:yania`:lehania` nehena:nehene:yehane:lehanot hitgorer:mitgorer:yitgorer:lehitgorer hiwa:mehawe:yehawe:lehawot qiwa:meqawe:yeqawe:leqawot kina:mexane:yexane:lexanot cimcem `arax ne`erax:ne`erax:ye`arex:lehe`arex nu`ad:no`ad:yiva`ed:lehiva`ed no`ad:no`ad:yiva`ed:lehiva`ed `asaq:`oseq:ya`asoq:la`asoq hu`asaq:mu`asaq:yu`asaq: hitma$ex:mitma$ex:yitma$ex:lehitma$ex hiStara`:miStarea`:yiStarea`:lehiStarea` hicTarex:micTarex:yicTarex:lehicTarex histagel:mistagel:yistagel:lehistagel Hawa:Howe:yaHwe:laHwot pala$ 'Era`:me'ara`:ye'era`: 'ereaH:me'areaH:ye'areaH:le'areaH $arad~o $itef $ime$ he`id:me`id:ya`id:leha`id $iHrer:me$aHrer:ye$aHrer:le$aHrer puTar:mefuTar:yefuTar: nisgar:nisgar:yisager:lehisager nimna:nimne:yimane:lehimanot nilqaH:nilqaH:yilaqaH:lehilaqaH nixHad:nixHad:yikaHed:lehikaHed neHqar:neHqar:yeHaqer:leheHaqer nidHa:nidHe:yidaHe:lehidaHot hitqa$a:mitqa$e:yitqa$e:lehitqa$ot tifqed:metafqed:yetafqed:letafqed hitnateq hitnadev hitmaHa:mitmaHe:yitmaHe:lehitmaHot hitmazeg hifgin hirhiv:marhiv:yarhiv:leharhiv hugdal `iqev hictaber:mictaber:yictaber:lehictaber hizdahem:mizdahem:yizdahem:lehizdahem hi$taHrer:mi$taHrer:yi$taHrer:lehi$taHrer hi$talev:mi$talev:yi$talev:lehi$talev hi$taleT:mi$taleT:yi$taleT:lehi$taleT histayeg:mistayeg:yistayeg:lehistayeg histamex:mistamex:yistamex:lehistamex
`urav hivqia` hibia`:mabia`:yabia`:lehabia` cuyar `udkan tuyag tu`ad huga$ hisig:maSig:yaSig:lehaSig tirgem mataH~a Haga:Hogeg:yaHgog:laHgog Hagag:Hogeg:yaHgog:laHgog Haza:Hoze:yeHeze:laHazot niTrel qipel vide':mevade':yevade':levade' hiqdi$ histovev:mistovev:yistovev:lehistovev hezin:mezin:yazin:lehazin hidbiq hut'am haga:hoge:yehge:lahagot niga$:niga$:yiga$:lage$et konen Ha$af~o hicig:macig:yacig:lehacig hichir hirHiq hiqpid hefer:mefer:yafer:lehafer tuxnan `ucav huSag tava`~a tizlez:mezalzel:yezalzel:lezalzel zilzel nigen hit'ada:mit'ade:yit'ade:lehit'adot hitbadeaH hitbacea`:mitbacea`:yitbacea`:lehitbacea` hitpazer $ibe$ taqa`~a $oTeT:me$oTeT:ye$oTeT:le$oTeT qa$ar niqlaT:niqlaT:yiqaleT:lehiqaleT niqla`:niqla`:yiqala`:lehiqala` niqbar:niqbar:yiqaver:lehiqaver nifca`:nifca`:yipaca`:lehipaca` ninTa$:ninTa$:yinaTe$:lehinaTe$ nexTam:neHtam:yeHatem:leheHatem neHqaq:neHqaq:yeHaqeq:leheHaqeq nizraq:nizraq:yizareq:lehizareq nizqaq:nizqaq:yizaqeq:lehizaqeq nadad~o nigzar:nigzar:yigazer:lehigazer nava`~a hitpatel hitna$e':mitna$e':yitna$e':lehitna$e' hitba$el hiqif:maqif:yaqif:lehaqif hiftia` heciv:meciv:yaciv:lehaciv Himem hizdaha:mizdahe:yizdahe:lehizdahot he`ela hed'ig:mad'ig:yad'ig:lehad'ig kuna supaq yazam:yozem:yizom:lizom $eret:me$aret:ye$aret:le$aret HavaT:HoveT:yaHvoT:laHboT Halaf:Holef:yaHalof:laHalof Harag:Horeg:yaHrog:laHrog $ukan $aTaf~o $uHzar $iHzer:me$aHzer:ye$aHzer:le$aHzer $oHeaH:me$oHeaH:ye$oHeaH:le$oHeaH hitpogeg higer hu$aq hur$a` hunpaq hux$ar huxaH hudaH higi$ $igseg $ig$eg garar:gorer:yigror:ligror hitbaher
yicer mana`:monea`:yimna`:limnoa` 'aHaz:'oHez:yo'Haz:le'eHoz `azar `aSan:`o$en:ya`a$en: `i$en SiHeq cilcel zaram~o daHa:doHe:yidHe:lidHot maca' 'iHer 'ibed Hiyex Hipes $ina hitlabe$ hitqa$er hitraHec hitqaleaH hitrage$ hit'aHer hit`acben:mit`acben:yit`acben:lehit`acben hitparec hidliq hirkiv hizmin hizhir hixnis hifsiq higdil 'afa:'ofe:yo'fe:le'efot cava`~a qam:qam:yaqum:laqum sider nigen niga$ hirgi$ halax niqa:menaqe:yenaqe:lenaqot kibes kiba:mexabe:yexabe:lexabot niceaH:menaceaH:yenaceaH:lenaceaH tafar~o Saraf~o yaraq:yoreq:yiraq:liroq hitgaleaH hiciv
hicbia` hirgia` hicdiq niSraf:niSraf:yiSaref:lehiSaref ni$pax:ni$pax:yi$afex:lehi$afex ni$`an:ni$`an:yi$a`en:lehi$a`en ni$mar:ni$mar:yi$amer:lehi$amer ni$laT:ni$laT:yi$aleT: ni$laH:ni$laH:yi$alaH:lehi$alaH niSkar:niSkar:yiSaxer:lehiSaxer ni$ba`:ni$ba`:yi$ava`:lehi$ava` ni$dad:ni$dad:yi$aded:lehi$aded nircaH:nircaH:yeracaH:leheracaH nirka$:nirka$:yeraxe$:leheraxe$ nafal nifnef nicel ne`edar:ne`edar:ye`ader:lehe`ader nisog:nasog:yisog:lasoget nimHaq:nimHaq:yimaHeq:lehimaHeq nixla':nixla':yikale':lehikale' naxaH~a nixba$:nixba$:yikave$:lehikave$ niSa':niSa':yinaSe':lehinaSe' nicat:nicat:yucat:lehicit nicav:nicav:yityacev:lehityacev nizoq:nizoq:yinazeq:lehinazeq nizon:nizon:yizon:lizon naTa$~o niTma`:niTma`:yiTama`:lehiTama` neHsax:neHsax:yeHasex:leheHasex neHla$ neHlaq:neHlaq:yeHaleq:leheHaleq neHgag:neHgag:yeHageg:leheHageg na$af~o na$am~o nicnec hitnadned:mitnadned:yitnadned:lehitnadned hitnaqa:mitnaqe:yitnaqe:lehitnaqot hitqapel hitmoTeT:mitmoTeT:yitmoTeT:lehitmoTeT hitgalgel hit'o$e$:mit'o$e$:yit'o$e$:lehit'o$e$ hit'abeq hit'abed hi$tolel:mi$tolel:yi$tolel:lehi$tolel $uyax $uHaq hirtia` riteq piTem himci' himHi$ hisdir hinpiq nimeq hiniaH:maniaH:yaniaH:lehaniaH nutav:menutav:yenutav: nuqad nucaH nofef:menofef:yenofef:lenofef nugad himric hityater:mityater:yityater:lehityater hiTrid TilTel TupaH heHmir:maHmir:yaHmir:lehaHmir Hunax Holel zerez huqaf:muqaf:yuqaf: huclaH hufta`:mufta`:yufta`: hugbal maHaq~a huzan:muzan:yuzan: hitkawec hucat hixriz dimem hidhim dibev guhac hivliT bilbel bizbez tiq$er Sarar:Sorer:yiSror:liSror $ager:me$ager:ye$ager:le$ager $iger $a'af:$o'ef:yi$'af:li$'of $a'av riseq risen raxas~o qilef tu'ar $ibe$ 
hicia`:macia`:yacia`:lehacia` hitkavec
qara' $ama` ra'a yaca':yoce':yece':lacet nata`:noTea`:yiTa`:laTa`at laqaH:loqeaH:yiqaH:laqaHat bana qana Sam~i $ar~i qam
nam:nam:yanum:lanum nax:nax:yanuaH:lanuaH Caq cam:cam:yacum:lacum Hazar $ar kam mat:met:yamut:lamut naf:naf:yanuf:lanuf
caf:caf:yacuf:lacuf pag:pag:yapug:lapug 'axal:'oxel:yoxal:le'exol 'amar:'omer:yomar:lomar 'ahav:'ohev:yohav:le'ehov
'araz:'orez:ye'eroz:le'eroz 'afa:'ofe:yofe:le'efot 'arav:'orev:ye'erov:le'erov 'ibed:me'abed:ye'abed:le'abed
'irgen:me'argen:ye'argen:le'argen 'iyem:me'ayem:ye'ayem:le'ayem 'imec:me'amec:ye'amec:le'amec 'i$er:me'a$er:ye'a$er:le'a$er
'imen:me'amen:ye'amen:le'amen 'iHer:me'aHer:ye'aHer:le'aHer 'iTer:me'aTer:ye'aTer:le'aTer 'izen:me'azen:ye'azen:le'azen
'if$er:me'af$er:ye'af$er:le'af$er 'ilec:me'alec:ye'alec:le'alec 'iHed:me'aHed:ye'aHed:le'aHed 'iyer:me'ayer:ye'ayer:le'ayer
'ireaH:me'areaH:ye'areaH:le'areaH 'ikel:me'akel:ye'akel:le'akel 'iter:me'ater:ye'ater:le'ater 'iHel:me'aHel:ye'aHel:le'aHel
'imet:me'amet:ye'amet:le'amet 'ivHen:me'avHen:ye'avHen:le'avHen 'ixzev:me'axzev:ye'axzev:le'axzev
'iyec:me'ayec:ye'ayec:le'ayec 'i$pez:me'a$pez:ye'a$pez:le'a$pez daHaf raHac $aTaf nagav:nogev:yenagev:lenagev saraf $av
nagas:noges:yigos:ligos nasag:nosag:yisog:lisog nadad:noded:yindod:lindod navat:novet:yinbot:linbot na$ax:no$ex:yi$ox:lin$ox
na$am:no$em:yin$om:lin$om na$av:no$ev:yi$ov:lin$ov na$aq:no$eq:yi$aq:lin$oq naval:novel:yibol:linbol nahar:noher:yinhar:linhor
nazal:nozel:yizal:linzol naqat:noqet:yinqot:linqot naqam:noqem:yinqom:linqom nacar:nocer:yincor:lincor
Hika:meHake:yeHake:leHakot HipeS:meHapeS:yeHapeS:leHapeS Hileq:meHaleq:yeHaleq:leHaleq Hisel:meHasel:yeHasel:leHasel
Hided:meHaded:yeHaded:leHaded Hizeq:meHazeq:yeHazeq:leHazeq Hi$ev:meHa$ev:yeHa$ev:leHa$ev Hiyex:meHayex:yeHayex:leHayex
Hiyev:meHayev:yeHayev:leHayev Hiber:meHaber:yeHaber:leHaber Hibeq:meHabeq:yeHabeq:leHabeq Hide$:meHade$:yeHade$:leHade$
Himem:meHamem:yeHamem:leHamem Hinex:meHanex:yeHanex:leHanex Hilec:meHalec:yeHalec:leHalec Hibel:meHabel:yeHabel:leHabel
Hisen:meHasen:yeHasen:leHasen Hiser:meHaser:yeHaser:leHaser Hiqa:meHaqe:yeHaqe:leHaqot Hizer:meHazer:yeHazer:leHazer
HaSaf:HoSef:yaHSof:laHSof Halam:Holem:yaHlom:laHlom Halaf:Holef:yaHlof:laHlof Halaq:Holeq:yaHloq:laHloq
HaSax:HoSex:yaHSox:laHSox Hacav:Hocev:yaHcov:laHcov Hafaf:Hofef:yaHpof:laHpof Ha$ad:Ho$ed:yaH$od:laH$od
Ha$a$:Ho$e$:yaH$o$:laH$o$ Hava$:Hove$:yaHbo$:laHbo$ Hanaq:Honeq:yaHnoq:laHnoq Hana:Hone:yaHane:laHanot Haca
HaTaf:HoTef:yaHTof:laHTof HaTa':HoTe':yeHTa':laHTo' Hatar:Hoter:yaHtor:laHtor Haza:Hoze:yeHze:laHazot
`aqaf:`oqef:ya`aqof:la`aqof `aTaf:`oTef:ya`aTof:la`aTof `aqar:`oqer:ya`aqor:la`aqor `agan:`ogen:ya`agon:la`agon
`anad:`oned:ya`anod:la`anod `amal:`amel:ya`amol:la`amol `ala `af:`af:ya`uf:la`uf `i$en:me`a$en:ye`a$en:le`a$en
`icev:me`acev:ye`acev:le`acev `ikev:me`akev:ye`akev:le`akev `ibed:me`abed:ye`abed:le`abed `oded:me`oded:ye`oded:le`oded
`orer:me`orer:ye`orer:le`orer `idken:me`adken:ye`adken:le`adken `irbev:me`arbev:ye`arbev:le`arbev
`ir`er:me`ar`er:ye`ar`er:le`ar`er `inyen:me`anyen:ye`anyen:le`anyen `iyen:me`ayen:ye`ayen:le`ayen
`ivet:me`avet:ye`avet:le`avet `ikel:me`akel:ye`akel:le`akel `ina:me`ane:ye`ane:le`anot `imet:me`amet:ye`amet:le`amet
yazam:yozem:yazom:lizom yara:yore:yire:lirot yara$:yore$:yira$:lare$et yised:meyased:yeyased:leyased
yicer:meyacer:yeyacer:leyacer yice':meyace':yeyace':leyace' yiceg:meyaceg:yeyaceg:leyaceg yicev:meyacev:yeyacev:leyacev
yiHes:meyaHes:yeyaHes:leyaHes yipa:meyape:yeyape:leyapot yive':meyabe':yeyabe':leyabe' yi$em:meya$em:yeya$em:leya$em
yi$ev:meya$ev:yeya$ev:leya$ev yi$er:meya$er:yeya$er:leya$er yibe$:meyabe$:yeyabe$:leyabe$ yi`ec:meya`ec:yeya`ec:leya`ec
yi`el:meya`el:yeya`el:leya`el rikez $i`er:me$a`er:ye$a`er:le$a`er $iqem $iqef $ilaH:me$aleaH:ye$alaH:le$aleaH
$ibeaH:me$abeaH:ye$abeaH:le$abeaH $idreg:me$adreg:ye$adreg:le$adreg $i`mem:me$a`mem:ye$a`mem:le$a`mem
$ixne`a:me$axnea`:ye$axnea`:le$axnea` $iteq:me$ateq:ye$ateq:le$ateq $iyex:me$ayex:ye$ayex:le$ayex
$iyeT:me$ayeT:ye$ayeT:le$ayeT siyem:mesayem:yesayem:lesayem siye`a:mesayea`:yesayea`:lesayea` siyer:mesayer:yesayer:lesayer
sinen sirev:mesarev:yesarev:lesarev simen sileq siqer soveb:mesovev:yesovev:lesovev sovev:mesovev:yesovev:lesovev ni$eq
niteaH:menateaH:yenateaH:lenateaH niwet nipec:menapec:yenapec:lenapec ni`er:mena`er:yena`er:lena`er
niHe$:menaHe$:yenaHe$:lenaHe$ niHem:menaHem:yenaHem:lenaHem nisaH:menaseaH:yenaseaH:lenaseaH bicea`:mevacea`:yevacea`:levacea`
bicer bided bider bila:mevale:yevale:levalot biTe':mevaTe':yevaTe':levaTe' biTeaH:mevaTeaH:yevaTeaH:levaTeaH biSer
biye$:mevaye$:yevaye$:levaye$ birer:mevarer:yevarer:levarer giber gileaH:megaleaH:yegaleaH:legaleaH gimgem
gere$:megare$:yegare$:legare$ gera:megare:yegare:legarot gihec giwen gibe$ giHex:megaHex:yegaHex:legaHex diyeq
diwaH:medaweaH:yedaweaH:ledaweaH digdeg dima:medame:yedame:ledamot dileg diqdeq dike':medake':yedake':ledake' dirben
dereg:medareg:yedareg:ledareg zike:mezake:yezake:lezakot zimen zihem ziha:mezahe:yezahe:lezahot ziyef
zi`zea`:meza`zea`:yeza`zea`:leza`zea` zineq zirez:mezarez:yezarez:lezarez Tigen Tiher Tilfen TipeaH:meTapeaH:yeTapeaH:leTapeaH
Tiftef Tirped kives kines kisa:mexase:yexase:lexasot kila:mexale:yexale:lexalot kihen kiwen kineH:mexane:yexane:lexanot
kisex:mexasex:yexasex:lexasex liwa:melawe:yelawe:lelawot lixlex lixed ligleg liqeT liqeq liked liTef
mile':memale':yemale':lemale' mina:memane:yemane:lemanot miher migen miger mised mica:memace:yemace:lemacot miqed miqem miteg
miten micec mi$e$ mirkez piteaH:mefateaH:yefateaH:lefateaH pite:mefate:yefate:lefatot pita:mefate:yefate:lefatot
pina:mefane:yefane:lefanot pineq pereq:mefareq:yefareq:lefareq pere$:mefare$:yefare$:lefare$ pereT:mefareT:yefareT:lefareT
pizem picec pica:meface:yeface:lefacot piceaH:mefaceaH:yefaceaH:lefaceaH piqeaH:mefaqeaH:yefaqeaH:lefaqeaH piqed pileg
pileaH:mefaleaH:yefaleaH:lefaleaH piHed:mefaHed:yefaHed:lefaHed piter pi$er pisel pispes piTpeT piTer
cipa:mecape:yecape:lecapot ciTeT ciwa:mecawe:yecawe:lecawot cinen ceref:mecaref:yecaref:lecaref
ciHceaH:mecaHceaH:yecaHceaH:lecaHceaH ciyed qide$ qicec qilel qimeT qine:meqane:yeqane:leqanot qina:meqane:yeqane:leqanot
qineaH:meqaneaH:yeqaneaH:leqaneaH qipeaH:meqapeaH:yeqapeaH:leqapeaH qipec qirer qerer:meqarer:yeqarer:leqarer
qerev:meqarev:yeqarev:leqarev qi$er qi$eT qi$qe$ qiTleg qiTer rigel riheT riHef:meraHef:yeraHef:leraHef
riHem:meraHem:yeraHem:leraHem rikex rimez rima:merame:yerame:leramot rises ripe':merape':yerape':lerape' riped
rice:merace:yerace:leracot rica:merace:yerace:leracot riqen ri$el ri`nen:mera`nen:yera`nen:lera`nen tixnet tirgel tidleq ti'em
ti'er te'er:meta'er:yeta'er:leta'er ti`ed ti`edef ti`el ti$el timron timren timcet tizmen tiyeg tiyer tiwex tafa$ hisgir
hirwiaH hi$liT hi$qif hi$vit hi$vaH hi$ma'il hicig hicil hicit hicmid hicpin hicriax hibriaH hibHin hibhir hibTiaH
hizniaH hizriq hizdaqen hiklil hiknis hikir hixtiv hixtir hix$il hix$ir hix`is hixlil higi` higniv higzim hifcir hifqid hifqir
hifriz hifxid hifHit hifTir hiflig hifli' hiflil hipil hifiq himrid himtin himtiq himHiz himsir him`iT him$il himlix himliT
hiniaH hinia` hin$im hisiq hisig hisir hisia` hislim histayem hismiq hisriT hisriaH hispid hishir he`if:me`if:ya`if:leha`if
heqim heqic hevi' hevis hevix hevin hesir hesit heHmic:maHmic:yaHmic:lehaHmic heHlid:maHlid:yaHlid:lehaHlid
heHlim:maHlim:yaHlim:lehaHlim heHliq:maHliq:yaHliq:lehaHliq heHriv:maHriv:yaHriv:lehaHriv heHrim:maHrim:yaHrim:lehaHrim
heH$iv:maH$iv:yaH$iv:lehaH$iv heHtim:maHtim:yaHtim:lehaHtim heHdir:maHdir:yaHdir:lehaHdir heHTi':maHTi':yaHTi':lehaHTi'
heHbi':maHbi':yaHbi':lehaHbi' heHya:meHaye:yeHaye:lehaHayot he`eric:ma`aric:ya`aric:leha`aric
he`eciv:ma`aciv:ya`aciv:leha`aciv he`evid:ma`avid:ya`avid:leha`avid he`emis:ma`amis:ya`amis:leha`amis
he`elim:ma`alim:ya`alim:leha`alim he`eni$:ma`ani$:ya`ani$:leha`ani$ he`etiq:ma`atiq:ya`atiq:leha`atiq
he`ecim:ma`acim:ya`acim:leha`acim he`emiq:ma`amiq:ya`amiq:leha`amiq he'ezin:ma'azin:ya'azin:leha'azin
he'exil:ma'axil:ya'axil:leha'axil he'iT:me'iT:ya'iT:leha'iT he'edim:ma'adim:ya'adim:leha'adim
he'ecil:ma'acil:ya'acil:leha'acil he'ir:me'ir:ya'ir:leha'ir her'a:mar'e:yar'e:lehar'ot hexin hexil hegif hegiv hegiaH hezin
heziz hefic hefiq hefir heric heriaH herim he$iv he$iT he$id hetiz hetiv heniaH:meniaH:yaniaH:lehaniaH
heni`:meni`a:yani`a:lehani`a henif hemir hemit heTil heTis helin hodia` hoci' holid holix horid hori$ hosif ho$iv ho$it ho$ia`
hofia` ho`il hotir hoqia` hoxiaH heTiv:meTiv:yeTiv:lehETiv hiqa:make:yake:lehakot hiT`im hiT`a:maT`e:yaT`e:lehaT`ot hi$qa
hi$wa:ma$we:ya$we:leha$wot hifna:mafne:yafne:lehafnot hirca:marce:yarce:leharcot hirba:marbe:yarbe:leharbot
hiqna:maqne:yaqne:lehaqnot hiqca:maqce:yaqce:lehaqcot hiqri' hiqpi' hiqciv hiqcif hiqsim hiq$a:maq$e:yaq$e:lehaq$ot
hitna:matne:yatne:lehatnot hilbi$ hilHim hilHin hilHic hilwa:malwe:yalwe:lehalwot hilqa:malqe:yalqe:lehalqot hilhiv hirgiz
hirgil hirdim hirhiv hirTiv hirci' hirpa:marpe:yarpe:leharpot hir$ia` hirtiaH hir`id hir`i$ hir`il
hiSkir:maSkir:yaSkir:lehaSkir hi$tiq hi$til hi$tin hi$ra:ma$re:ya$re:leha$rot hi$ri$ hi$ha:ma$he:ya$he:leha$hot hi$Hir hi$Hiz
hi$Hit hi$giaH hi$kiv hi$kim hi$kiaH hi$pil hidHiq hi$xir hitkin hitqif hit'im hitmid hitsis hitir hiti$ hitix hitiz hiclil
hicHiq hicnia` hicniaH hicTanen hit`orer hit`aneg hit`agel hit`amec hit`alef hit`aTe$ hit`aTef hit`acben hit`anyen hit`arev
hit`amet hit`adken hit`acem hit`akev hit`aqel hit`aleS hit`ala hit'argen hit'axzev hit'aqlem hit'aveq hitbaded hitbalbel
hitbaleT hitbaye$ hitbacer hitbonen hitboded hitbolel hitbarer hitbarex hitga'a hitgabe$ hitgala
hitgaleaH:mitgaleaH:yitgaleaH:lehitgaleaH hitgale$ hitganev hitganen hitgare$
hitga`agea`:mitga`agea`:yitga`agea`:lehitga`agea` hitgolel hitgonen hitgorer hitgo$e$ hitga$em hitHabe'
hitHabe':mitHabe':yitHabe':lehitHabe' hitHabeq hitHade$ hitHaTen hitHayev hitHanen hitHanex hitHapeS hitHareT hitHa$ev
hitHa$ev:mitHa$ev:yitHa$ev:lehitHa$ev hitHaqa:mitHaqe:yitHaqe:lehitHaqot hitHolel hitHameq hitya'e$ hitya`el hityaqer hitya$er
hityabe$ hityacev hitkabed hitkaven hitkasa hitkarbel hitkate$ hitkaHe$ hitkofef hitkonen hitlabeT hitlahev hitlonen hitlocec
hitlawa hitlamed hitlaHe$ hitlaked hitlaqa:mitlaqe:yitlaqe:lehitlaqot hitlax hitlaxlex
hitmaqeaH:mitmaqeaH:yitmaqeaH:lehitmaqeaH hitmaqem hitmaker hitmale':mitmale':yitmale':lehitmale' hitmana hitmaser hitmaca'
hitmace':mitmace':yitmace':lehitmace' hitmaHa hitma$ex hitmoded hitmoTeT hitmarmer hitmaten hitma`eT hitnage$
hitnageaH:mitnageaH:yitnageaH:lehitnageaH hitnaheg hitnahel hitnaHel hitnazer hitnakel hitnaker hitnase'
hitnasa:mitnase:yitnase:lehitnasot hitna$e' hitna$eq hitna$em hitnaceaH:mitnaceaH:yitnaceaH:lehitnaceaH hitna`er
hitnapeaH:mitnapeaH:yitnapeaH:lehitnapeaH hitnapel hitnapec hitnaqem hitnaqa hitnofef hitnoses hitparek hitpareq hitpares
hitparnes hitparea`:mitparea`:yitparea`:lehitparea` hitpateaH:mitpateaH:yitpateaH:lehitpateaH
hitpata:mitpate:yitpate:lehitpatot hitpaleg hitpale':mitpale':yitpale':lehitpale' hitpana:mitpane:yitpane:lehitpanot hitpaneq
hitpa'er hitpa`em hitpacel hitpocec hitporer hitpaqed hitpaqea`:mitpaqea`:yitpaqea`:lehitpaqea` hitpa$er hitqabec hitqader
hitqalqel hitqaleaH:mitqaleaH:yitqaleaH:lehitqaleaH hitqalef hitqamet hitqacer hitqa$eT hitqoTeT hitqomem hitqotet
hitra'a:mitra'e:yitra'e:lehitra'ot hitragez hitraxex hitrasek hitragea`:mitragea`:yitragea`:lehitragea`
hitrape':mitrape':yitrape':lehitrape' hitraca:mitrace:yitrace:lehitracot hitra$em hitra$el hitromem hitroqen hitrocec
hitra`nen hitraba:mitrabe:yitrabe:lehitrabot hitga'a:mitga'e:yitga'e:lehitga'ot hitgawen hitgared
hitgara:mitgare:yitgare:lehitgarot hi$tadel hi$taha:mi$tahe:yi$tahe:lehi$tahot hi$tawa:mi$tawe:yi$tawe:lehi$tawot hi$taHrer
hi$tawec hi$taTeaH:mi$taTeaH:yi$taTeaH:lehi$taTeaH hi$tayex hi$taken hi$taleT hi$talev hi$talem hi$tamer hi$tana hi$ta`amem
hi$ta`el hi$tafer hi$tapec hi$tapex hi$taper hi$taqef hi$taqem hi$taqea`:mi$taqea`:yi$taqea`:lehi$taqea` hi$tatef hi$tateq
hi$toqeq hi$tolel hi$tomem hi$tazef hi$tagea`:mi$tagea`:yi$tagea`:lehi$tagea` hi$tadreg histabex histaber histader histagel
histager histaken histakel histaleq histamex histamen histanen histayeg histayea`:mistayea`:yistayea`:lehistayea` hista`er
histapeq histaper histareq histater histovev histobev hizdaher hizdaweg hizdaqef hizdarez hizdamen hizda`eq hizdaqeq
hizda`azea`:mizda`azea`:yizda`azea`:lehizda`azea` hicTaref hicTarex hicTayen hicTayer hicTamcem hicTadeq hicTalev hicTalem
hicTofef hicTa`er hicTayed nixnas nifga$ nigmar nignav nigrar nigram nigzar nigba nivdaq nivdal nivhal niv`aT nivHan nivHar
nivla`:nivla`:yibala`:lehibala` nivlam nivna nivra' nifsaq nifca` nifga` nifgam nifrad nifra`:nifra`:yipara`:lehipara` nifraS
nifrac nifras nifsal nifTar niftaH:niftaH:yipataH:lehipataH niftar niflaT nif`al nifqad nifqaH nidHaf nidHa nidlaq nidbaq
nidfas nidgam nidra$ nidham nidqar nizkar nizhar nizraq nizra` nixlal nixba$ nixbal nixna`:nixna`:yikana`:lehikana` nixra`
nixrax nixrat nix$al nixtav nixHad nixzav nilmad nilkad nilba$ nilHac nimlaT nimdad nimna nimsar nimkar nimHaq nimHac nim$ax
nim$al nimtaH:nimtaH:yimataH:lehimataH nisgar nislaH:nislaH:yisalaH:lehisalaH nismax nispag nisfag nispar nisraq nistam nistar
nisdaq nisHaf nisHar niskar nisraf niSraf ni$'al:ni$'al:yi$a'el:lehi$a'el ni$ba`:ni$ba`:yi$ba`:lehi$ava` ni$dad ni$Hat ni$Haq
ni$Taf ni$lal ni$lam ni$laf ni$maT ni$mar ni$na:ni$ne:yi$ane:lehi$anot ni$paT ni$pax ni$qal ni$qaf
ni$kaH:ni$kaH:yi$akaH:lehi$akaH ni$kav ni$bar ni$tal ni$zaf ni$HaT nir$am nirTav nirdam nirdaf nirka$ nirkav nirgam nirHac
nircaH:nircaH:yeraceaH:leheraceaH nirpa':nirpa':yerape':leherape' nirqam nirta`:nirta`:yerata`:leherata`
nir`ad:nir`ad:yera`ed:lehera`ed niqra:niqre:yiqare:lehiqarot niqTal niqTaf niqba$ niqbar niqlaT niqna
niqra`:niqra`:yiqara`:lehiqara` niqrav niq$ar niqTa`:niqTa`:yiqaTa`:lehiqaTa` niqnas niqcar niqcac niclav niclal nicmad nicpa
nicba` nicrax nicrav nicfa nitpas nitqal nitqa`:nitqa`:yitaqa`:lehitaqa` nitla nitram niTba` niTman niT`an niT`am niTraf
niTrad nitmax nitba` nitfar ne'exal:ne'exal:ye'axel:lehe'axel ne'esar:ne'esar:ye'aser:lehe'aser
ne'esaf:ne'esaf:ye'asef:lehe'asef ne'evaq:ne'evaq:ye'aveq:lehe'aveq ne'evad:ne'evad:ye'aved:lehe'aved
ne'eHaz:ne'eHaz:ye'aHez:lehe'aHez ne'enas:ne'enas:ye'anes:lehe'anes ne'enaH:ne'enaH:ye'anaH:lehe'anaH
ne'eman:ne'eman:ye'amen:lehe'amen ne`elav:ne`elav:ye`alev:lehe`alev ne`ezar:ne`ezar:ye`azer:lehe`azer
ne`ezav:ne`ezav:ye`azev:lehe`azev ne`emad:ne`emad:ye`amed:lehe`amed ne`ena:na`ane:ye`ane:lehe`anot
ne`ecav:ne`ecav:ye`acev:lehe`acev ne`ena$:ne`ena$:ye`ane$:lehe`ane$ ne`eqar:ne`eqar:ye`aqer:lehe`aqer
ne`etar:ne`etar:ye`ater:lehe`ater neHla$:neHla$:yeHale$:leheHale$ neH$af:neH$af:yeHa$ef:leheHa$ef
neHtax:neHtax:yeHatex:leheHatex neHtam:neHtam:yeHatem:leheHatem neHTaf:neHTaf:yeHaTef:leheHaTef
neHrav:neHrav:yeHarev:leheHarev neHcav:neHcav:yeHacev:leheHacev neHbal:neHbal:yeHavel:leheHavel
neHsam:neHsam:yeHasem:leheHasem neHpaz:neHpaz:yeHafez:leheHafez neHelac:neHelac:yeHalec:leheHalec
neHenaq:neHenaq:yeHaneq:leheHaneq neheras:neheras:yehares:leheheres nehena:nehene:yehane:lehehanot nogad
nolad:nolad:yiwaled:lehiwaled noda`:noda`:yiwada`:lehiwada` nosad:nosad:yiwased:lehiwased nosaf:nosaf:yiwasef:lehiwasef
no$a`:no$a`:yiwa$a`:lehiwa$a` notar:notar:yiwater:lehiwater nocar:nocar:yiwacer:lehiwacer nora:nore:yiyare:lehiyarot
no`ad:no`ad:yiwa`ed:lehiwa`ed no`ac:no`ac:yiwa`ec:lehiwa`ec naHat naTa nasog:nasog:yisog:lehisog nadon:nadon:yidon:lehidon
namog:namog:yimog:lehimog nafoc:nafoc:yafuc: hufna hufqad hufqar hufrad hufHat hufHad hufTar hufTa` hufla' huflal huflag
huqdam huqpa' huqrav huqran huqra' huqca huqcav huqTan huqna` husar husav husaT husbar husdar husgar husHat huskam huslam
husmax husraT husa` hu$'al hu$ar hu$av hu$aT hu$ba` hu$bat hu$Har hu$Haz hu$Hat hu$laT hu$mad hu$maT hu$ma` hu$pal hu$qa`
hu$qa hu$va hu$tal hu$taT hu$wa huxar huxna` huxnas huxpal huxTar hux$al huxtav huxtar huka hulba$ hulam humca' humHa$ humlac
humlax humsar hum$al hum$ax humTar humtaq humat humar hunaH huncaH hun$am hunaf huna` hurad huram hur'a hurgal hurga$ hurHaq
hurkav hurca huTas huTba` huTman huTrad huvraH huvhar huvas huval huvan huvca` huvlaT hudlaq hudbaq hudrax hugbar hugzam huca
huca' huca`:muca`:yuca`: hucal hucpan hucrax hucmad hucna` hucdaq hucfan hu`avar:mu`avar:yu`avar: hu`adaf:mu`adaf:yu`adaf:
hu`anaq:mu`anaq:yu`anaq: hu`arac:mu`arac:yu`arac: hu`amad:mu`amad:yu`amad: hu`ala:mu`ale:yu`ale: hu'ac:mu'ac:yu'ac:
hu'ar:mu'ar:yu'ar: hu'arax:mu'arax:yu'arax: huHrav huHram huH$av huHmac huHmar huHdar budad bulbal bu$al buSar gulaH gula
guba$ guyas gura$ duka' dubar dura zuha zuham zuka' zuman zuyaf Hudad Husal Husan Huyav Tufal Tuhar yuca' yuba' yuca` yucav
yuHas yu`ac yu$am yu$av yu$ar kubad kuwan kunas luwa lukad lumad mula' muman muma$ muna muqad muqam mutag mutan nusa nucal
nutaH nutaq nuqa nupac sukal sukam sukan sunan suva suwag `ukav `ubad `urbav `ur`ar 'umac 'uyam 'ulac 'uman 'uHad 'uHsan
'uxlas 'ux 'uxzav 'uTar 'uf$ar 'uyar 'uvHan 'ubad puTar puna pura$ puraq pucal puca putaH pulag puqaH cumcam cuyad cuwa curaf
cuTaT cupa quda$ quyam qulaf qulqal qumaT qucac qu$aT qu$ar qurav quTa` ruhaT rusan rupa' rukaz ruqan $ubac $uva$ $udrag $ulaH
$uHad $umar $ufar $upac $uqam $uqaf $u`ar $u`bad $utaf $utaq $ubaH tu'am tudlaq turgam turgal tu`al tumrac tus tuskal
masar qaras hi$iq hithapex hispiq naqat caraH pacaH paqad haya::yihye:lihyot
"""

FOREIGN = """
א='alef ג=gimel ד=dalet ח=Het ט=TeT י=yud נ=nun ס=samex ע=`ayin צ=cadi ק=quf ר=rE$ ת=tav ם=mem ן=nun ץ=cadi ף=pe ך=kaf
דני=dani דנה=dana יוסי=yosi משה=mo$e רונית=ronit רון=ron גיל=gil טל=Tal ליאור=li'or מיכל=mixal יעל=ya`el איתן='Etan אורי='uri,'ori עדי=`adi שירה=$ira מאיה=maya נועם=no`am גדעון=gid`on בנימין=binyamin ראובן=re'uven לוי=levi דבורה=dvora צבי=cvi עמית=`amit ניר=nir רמי=rami סמי=sami
ניו=nyu יורק=york לונדון=london פריז=pariz ברלין=berlin רומא=roma מוסקבה=mosqva טוקיו=Toqyo וושינגטון=vo$ingTon קליפורניה=qaliforniya טקסס=Teqsas פלורידה=florida שיקגו=$iqago בוסטון=bosTon סן=san פרנסיסקו=fransisqo לוס=los אנג׳לס='anjeles אנג'לס='anjeles הוואי=hava'i אלסקה='alasqa ג'ורג'יה=jorjya ג׳ורג׳יה=jorjya אוסטרליה='osTralya זילנד=ziland ניו-זילנד=nyuziland גרינלנד=grinland איסלנד='island אירלנד='irland סקוטלנד=sqoTland אנגליה='angliya בריטניה=briTanya צ'ילה=Cile צ׳ילה=Cile ארגנטינה='argenTina ברזיל=brazil פרו=peru קובה=quba סינגפור=singapur וייטנאם=vyeTnam טייוואן=Tayvan הונג=hong קונג=qong קוריאה=qore'a אינדונזיה='indonezya פקיסטן=paqisTan אפגניסטן='afganisTan גאורגיה=ge'orgya מולדובה=moldova אוקראינה='uqra'ina אוקראינה='uqra'ina רוסיה=rusya פולין=polin הונגריה=hungarya רומניה=romanya בולגריה=bulgarya צ'כיה=Cexya שוודיה=$vedya שבדיה=$vedya נורווגיה=norvegya דנמרק=denmarq פינלנד=finland הולנד=holand בלגיה=belgya שווייץ=$vEc שוויץ=$vEc אוסטריה='osTriya ספרד=sfarad פורטוגל=porTugal איטליה='iTalya יוון=yavan טורקיה=Turqya מרוקו=maroqo אלג'יריה='aljirya תוניסיה=tunisya לוב=luv קניה=qenya אתיופיה='eTyopya דרא"פ=drap ארה"ב='arhab ארהב='arhab ארה='arhab ארצות='arcot וידאו=vide'o וידיאו=vide'o סטודיו=sTudyo אפל='epel גוגל=gugel פייסבוק=fEsbuq ויקיפדיה=viqipedya מטר=meTer מטרים=meTrim קילומטר=qilomeTer קילומטרים=qilomeTrim ק"מ=qilomeTer קמ=qilomeTer ס"מ=senTimeTer סנטימטר=senTimeTer מ"מ=milimeTer מילימטר=milimeTer ק"ג=qilogram קילוגרם=qilogram גרם=gram קילו=qilo טון=Ton טונות=Tonot מייל=mayl מיילים=maylim אינץ'='inC אינץ='inC ליטר=liTer ד"ר=doqTor דוקטור=doqTor פרופ'=profesor פרופסור=profesor מנכ"ל=mankal צה"ל=cahal דו"ח=duaH ד"ש=da$ חו"ל=Hul תנ"ך=tanax או"ם='um ג'ון=jon ג׳ון=jon ג'ורג'=jorj ג'יימס=jEms ג'ק=jeq ג'ו=jo ג'ז=jez ג'ינס=jins ג'ונגל=jungel ג'ונסון=jonson צ'רלס=Carls צ'רצ'יל=CerCil צ'ק=Ceq סנדוויץ'=sendviC דוד=david,dod דויד=david משה=mo$e אברהם='avraham יעקב=ya`aqov יצחק=yicHaq רבקה=rivqa רחל=raHel לאה=le'a יוסף=yosef שמואל=$mu'el דניאל=dani'el מיכאל=mixa'el יהושע=yeho$ua` שלמה=$lomo אליהו='eliyahu מרים=miryam חנה=Hana אסתר='esTer נועה=no`a תמר=tamar יונתן=yonatan עומר=`omer איתי='itay טום=Tom מייקל=mayqel רוברט=roberT דיוויד=dEvid ויליאם=vilyam אליזבת='elizabeT פיטר=piTer מרטין=marTin טראמפ=Tramp קלינטון=qlinTon אובמה='obama בוש=bu$ פוטין=puTin היטלר=hiTler
קורונה=qorona וירוס=virus הוריקן=huriqan הוריקנים=huriqanim טורנדו=Tornado אוקיינוס='oqyanus צונאמי=cunami מוזיקה=muziqa פופולרי=populari פופולרית=popularit פופולריות=populariyut דיפלומטי=diplomaTi רפובליקה=republiqa פדרלי=federali פדרלית=federalit גרפיטי=grafiTi בלוגים=blogim בלוג=blog קמפינג=qemping קאמפינג=qemping טנגו=Tango יוגה=yoga רוק=roq ג'אז=jez פיצה=pica פסטה=pasTa סושי=su$i המבורגר=hamburger אולימפי='olimpi האולימפיים=ha'olimpiyim אולימפית='olimpit פיזית=fizit פיזי=fizi כימי=kimi כימית=kimit אופציה='opcya קונצרט=qoncerT מנדט=mandaT פסטיבל=fesTival תיאטרון=te'aTron תאטרון=te'aTron תיאוריה=te'orya תיאוריות=te'oryot תיאום=te'um תאום=te'om תיירות=tayarut תיירותי=tayaruti תיירותית=tayarutit
אוניברסיטת='universiTaT אוניברסיטה='universiTa אוניברסיטאות='universiTa'ot טלוויזיה=Televizya טלויזיה=Televizya טלוויזיות=Televizyot אוגוסט='ogusT יולי=yuli יוני=yuni ינואר=yanu'ar פברואר=febru'ar מרץ=merc מארס=mars אפריל='april מאי=may ספטמבר=sepTember אוקטובר='oqTober נובמבר=november דצמבר=december ראשון=ri'$on שני=$eni שבת=$abat פאונד=pa'und פארק=parq פארקים=parqim אולימפיאדת='olimpyadat אולימפיאדה='olimpyada אולימפיים='olimpiyim אירופי='Eropi אירופים='Eropim אירופית='Eropit אירופה='Eropa אירופאי='Eropa'i ריד=rid קנג'ר=qanjer סונדרבאנס=sundarbans גינגריץ'=gingriC גינגריץ=gingriC שניידר=$nayder קרוליינה=qarolayna קזבלנקה=qazablanqa קוסטלו=qosTelo צ'ינג=Cing פרגוואי=paragvay פיצ'ו=piCu פטרסבורג=peTersburg ספארי=safari סימפסון=simpson סימינוף=siminof סטארק=sTarq נורת'רן=norTern טמפרטורות=TemperaTurot טמפרטורת=TemperaTurat טמפרטורה=TemperaTura לאס=las וירטואליים=virTu'aliyim וירטואלי=virTu'ali וירטואלית=virTu'alit קתולית=qatolit קתולי=qatoli קתולים=qatolim קפסולה=qapsula פסחא=pasHa פדרליות=federaliyot פדרליים=federaliyim ותיקן=vatiqan וותיקן=vatiqan ברזילאי=brazila'i גנרל=general גאולוגי=ge'ologi גיאולוגי=ge'ologi האנגי=hangi גריניץ'=griniC גריניץ=griniC גיזה=giza ג'וניור=junyor ג'והן=jon סנט=senaT,senT הסנאט=hasenaT סנאט=senaT מירוץ=meroc בהוטן=buTan בומרנג=bumerang איראן='iran אריאס='aryas אנה='ana,'ana אלפיני='alpini אלמנטים='elemenTim אלמנט='elemenT אלכסנדר='aleqsander אלכוהול='alkohol אלכוהוליים='alkoholiyim אלונסו='alonso אטרקציה='aTraqcya אטרקציות='aTraqcyot אוקלנד='oqland אוייפוק='uyapoq שינחואה=$inhu'a שומאכר=$umaxer רקס=reqs רלוונטיות=relevanTiyot רלוונטי=relevanTi ריצ'רד=riCard ריינבו=rEnbo ריינבוו=rEnbo רזולוציה=rezolucya רזולוציית=rezolucyat רוס=ros רומני=romani ראג'ו=raju קאנטרי=qanTri קארי=qari קטרינה=qaTrina קטלאנית=qaTalanit קמפיין=qampEn קודבק=qodaq צ'מברס=CEmbers צ'ארלס=Carls ציוויליזציה=civilizacya ציוויליזציות=civilizacyot פרנק=franq פרננדו=fernando פרטיזן=parTizan פרויקט=proyeqT פרויקטים=proyeqTim פרויקטי=proyeqTE פרד=fred פנסילבניה=pensilvanya פיטמן=piTman פורמלית=formalit פורמלי=formali פוטנציאל=poTencyal פוטנציאלי=poTencyali פוטנציאלית=poTencyalit פוטון=foTon פוטונים=foTonim פטרוס=peTros עיראק=`iraq סרנגטי=serengeTi ספציפי=specifi ספציפית=specifit ספציפיות=specifiyot ספציפיים=specifiyim סנסקריט=sansqriT סטראוטיפ=sTere'oTip סטנפורד=sTanford סטנדרט=sTandarT סטנדרטים=sTandarTim סטנדרטי=sTandarTi סטנדרטית=sTandarTit סטיוארט=sTyuarT סוציאליזציה=socyalizacya סוציאלי=socyali סוציאלית=socyalit סאונד=sa'und ניוט=nyuT נורת'=norT נובל=nobel נדאל=nadal מיסטיקה=misTiqa מינימלי=minimali מילר=miler מיזורי=mizuri מונטווידאו=monTevide'o מוטיבציה=moTivacya מוטציות=muTacyot מוטציה=muTacya מדיה=medya מגנטית=magneTit מגנטי=magneTi מאצ'ו=maCu מנדוזה=mendoza לונה=luna מלזיה=malezya נפאל=nepal טיבט=TibeT הימלאיה=himalaya אנדים='andim קריביים=qaribiyim קריבי=qaribi פלסטינים=falasTinim פלסטיני=falasTini פלסטינית=falasTinit רציונלי=racyonali בינלאומי=bEnle'umi בינלאומית=bEnle'umit בינלאומיים=bEnle'umiyim בינלאומיות=bEnle'umiyot מיקרוסקופ=miqrosqop דמוקרטים=demoqraTim רפובליקני=republiqani רפובליקנים=republiqanim רפובליקנית=republiqanit מלמין=melamin
ויזה=viza גרין=grin שרלוט=$arloT רידינג=riding רוסבי=rosbi קרוס=qros קנדלוואל=qandelval קירשנר=qir$ner קוקוס=qoqus קוק=quq קונדליני=qundalini קארד=qard ציאנורית=cyanurit פרובנזנו=provencano פנום=pnom פארו=paro פאגו=pago סגיטריוס=sagiTaryus סאפ=sap נגולטרום=nagelTrom נגוואנג=ngavang מרטלי=marTeli מרוצ'ידורה=maruCidura מארי=mari,meri קמבודיה=qambodya פרימטים=primaTim לייטון=layTon ליווינגסטון=livingsTon ליגינס=ligins חברון=Hevron לורד=lord לוקסמבורג=luqsemburg לואיס=lu'is,luis כריסטופר=qrisTofer ישו=ye$u יארד=yard יארדים=yardim יאכטה=yaxTa יאכטות=yaxTot טרנס=Trans טראומה=Tra'uma טקסט=TeqsT טקסטים=TeqsTim טסמניה=Tasmanya טימבוקטו=TimbuqTu טורניר=Turnir טורנירים=Turnirim טומי=Tomi חרושצ'וב=xru$Cov זימבבואה=zimbabve וריאציות=varyacyot וריאציה=varyacya צ'ייס=CEs פרייס=prays פלזמה=plazma סנובורד=snobord סטראוטיפים=sTere'oTipim ויקטוריה=viqTorya ויילס=vEls וידל=vidal טרור=Teror רפובליקאית=republiqa'it רפובליקאי=republiqa'i הרווארד=harvard קולוניאלי=qolonyali קולוניאלית=qolonyalit קואליציה=qo'alicya ציקלון=ciqlon ציקלונים=ciqlonim פריבילגיה=privilegya פקיסטנית=paqisTanit פוליסה=polisa פוליסת=polisat פולו=polo ספקטרום=speqTrum ספינקס=sfinqs סאמי=sami המוריורי=moryori מוריורי=moryori מוסאשי=musa$i טריטוריה=TeriTorya טריטוריות=TeriToryot טרופי=Tropi טרופית=Tropit טרופיים=Tropiyim טלסקופ=Telesqop טלסקופים=Telesqopim טייפון=Tayfun טיגריס=Tigris הונגרי=hungari הגורו=haguru גורו=guru גיוני=gyoni ארכיפלג='arxipelag ארבור='arbor האמזונס='amazonas אינדוס='indus אופטי='opTi דרוקגייל=druqgEl דרווין=darvin דנלאפ=danlap דמאדיאן=damadyan דיפלומטים=diplomaTim דיפלומט=diplomaT דיסני=disni דינמיות=dinamiyut,dinamiyot דינמי=dinami דינמית=dinamit דייבי=dEvi דטרמיניזם=deTerminizm גנטית=geneTit גנטי=geneTi גנטיים=geneTiyim גלקסיית=galaqsyat גלקסיה=galaqsya גלקסיות=galaqsyot גלונים=galonim גלון=galon גוסלינג=gosling גאולוגית=ge'ologit גאוגרפיות=ge'ografiyot גאוגרפי=ge'ografi גאוגרפית=ge'ografit גאוגרפיה=ge'ografya גיאוגרפיה=ge'ografya ג'רי=jeri ג'י=ji ג'ורדיין=jordEn קטגוריה=qaTegorya קטגוריות=qaTegoryot סוואנה=savana סוואנות=savanot בישקק=bi$qeq בייג'ין=bEjin בולוניה=bolonya בובק=bobeq גרנד=grand אתני='eTni אתנית='eTnit אתניות='eTniyot אתניים='eTniyim ארתור='arTur ארמניה='armenya אריסטו='arisTo אקזוטיות='eqzoTiyot אקזוטי='eqzoTi אקזוטית='eqzoTit אקוודור='eqvador אפריקני='afriqani אפליקציות='apliqacyot אפליקציה='apliqacya אפולו='apolo אנרגיית='energyat אנרגיות='energyot אנקלדוס='encelados אנטרקטיקה='anTarqTiqa אנטארקטיקה='anTarqTiqa אלסוורת='elsvorT אלן='alen אינפרה='infra אינטראקטיבי='inTer'aqTivi אימייל='imEl אימיילים='imElim איירליינס='Erlayns איירווייז='ErvEz אותנטית='oTenTit אותנטי='oTenTi אוריגמי='origami אורגניזמים='organizmim אורגניזם='organizm אוצלוטים='oceloTim אוסטרלי='osTrali אונסק"ו='unesqo אוניון='union אונגה='onega אוטומטית='oTomaTit אוטומטי='oTomaTi אובצ'קין='oveCqin אדיסון='edison תומסון=Tomson תומאס=Tomas תאולוגיים=te'ologiyim קרולין=qarolin פורטוגזית=porTugezit סנקציות=sanqcyot סנקציה=sanqcya מולקולות=molequlot מולקולה=molequla שיוואג'י=$ivaji שיאופינג=$a'oping טריליונים=Trilyonim טריליון=Trilyon שטלנד=$eTland וינפרי=vinfri ווינפרי=vinfri שוורצנגר=$varceneger בדבונפורט=devonporT ריימונד=rEmond רייגן=rEgan ריגה=riga ריאן=rayan רונלס=ronals רונלד=ronald רומליה=rumelya רולר=roler רולנדו=rolando רוטציה=roTacya רודריגו=rodrigo רוג'רס=rojers רוברטס=roberTs רוברטו=roberTo רובין=robin רובוט=roboT רובוטים=roboTim דמוגרפיה=demografya ביולוגיים=biyologiyim ביולוגי=biyologi ביולוגית=biyologit
נאטאל=naTal קווהזולו=qvazulu קוואזולו=qvazulu טונלה=Tonela קונאמי=qonami אורומצ'י='urumCi אלג'יר='aljir אבולוציה='evolucya פרופורציות=proporcyot פרופורציה=proporcya מניפולציות=manipulacyot אגרגטורים='agregaTorim אפגנים='afganim גירוסקופ=jirosqop מינואית=mino'it מינואי=mino'i מינואיות=mino'iyot מינימלית=minimalit מינימום=minimum מקסימום=maqsimum סופר=sofer,super
ארה"ב='arhab רומאנים=romanim רובאי=roba'i רו=ru קומן=qoman סאיטו=sayTo דניוס=danyus דזונג=dzong תראקיה=Traqya שאנסו=$ansu שארל=$arl רפובליקת=republiqat רלוונטיים=relevanTiyim ריומג'ורה=ryomajore רוקה=roqa רדיואקטיביים=radyo'aqTiviyim קראון=qra'un קפוצ'ינו=qapuCino קנאביס=qanabis קמפ=qemp קלרה=qlara קלאודיה=qla'udya קייפ=qEp קיימברידג'=qEmbrij קורידור=qoridor קוריאני=qore'ani קורטיס=qurTis קופרניקוס=qoperniqus קונצרטים=qoncerTim קונצנזוס=qoncenzus קונוטציה=qonoTacya קונבנציונלי=qonvencyonali קומוניסטית=qomunisTit קומוניסטי=qomunisTi קומוניסטים=qomunisTim צלזיוס=celzyus צזיום=cezyum צ'יטות=CiTot צ'יטה=CiTa צ'אנדריאן=Candriyan פתולוגיה=paTologya פתוגן=paTogen פריקית=frikit פרימיטיביים=primiTiviyim פרופילים=profilim פרנהייט=farenhayT פסטיבלים=fesTivalim פסטיבלי=fesTivalE פינגווין=pingvin פינגווינים=pingvinim פליקס=feliqs פליאונתולוגים=pale'onTologim פלויד=floyd פלוג'ה=faluja פלאש=fle$ פיתגורס=piTagoras פיראטים=piraTim פיראטיות=piraTiyut פיקה=fiqa פילוסופיים=filosofiyim פוקלנד=foqland פולקלנד=folqland פוטוסינתזה=foTosinTeza פודקאסטים=podqasTim סקפטי=sqepTi סקנדינבית=sqandinavit סקייפ=sqayp סקוטיה=sqoTya סקווש=sqvo$ סנטרל=senTral סנטינל=senTinel סנטימטרים=senTimeTrim סירנה=sirena סיקס=siqs סינג=sing סימפטומטי=simpTomaTi סייסמית=sEsmit סיטי=siTi סטריט=sTriT סטנלי=sTanli סטיישן=sTE$n סטופ=sTop סטון=sTon סטאר=sTar סזן=suzan סופרמרקטים=supermarqeTim סופוקלס=sofoqles סויוז=soyuz סובטרופי=subTropi סאנס=sans סאנג'ו=sanju נרגילות=nargilot ניקולס=niqolas נינטנדו=ninTendo ניטשה=niCe ניוטרונים=nyuTronim ניוז=nyuz נורווגי=norvegi נורבגים=norvegim נאס=nas נאס"א=nasa מרתה=marTa מרשל=mar$al מריאנה=maryana ממיאמי=mimayami מנצ'סטר=menCesTer מיק=miq מיקס=miqs מייק=mayq מיס=mis מינסוטה=minesoTa מיליציה=milicya מיטשל=miCel מטרו=meTro מורפין=morfyum מונטזומה=monTezuma מולקולרי=molequlari מוסוליני=musolini מוסקו=mosqo מוניטור=moniTor מדיטציה=mediTacya מאסאי=masay
גז=gaz סיפון=sifon,sipun אופרה='opera וולט=volT קאפקייק=qapqEq קיאק=qayaq קיאקים=qayaqim קמומיל=qamomil קניונינג=qanyoning
קניונירינג=qanyonering צ'יקן=Ciqen צ'טראפטי=CaTrapaTi פרינססה=prinsesa פרוקסי=proqsi פרודיה=parodya פרודי=parodi פנטון=penTon
פנוטיפית=fenoTipit פיורד=fyord פיורדים=fyordim פטנט=paTenT פרובינציה=provincya פאב=pab פאבים=pabim קקטוס=qaqTus
פולימורפיים=polimorfiyim סינכרומטית=sinxromaTit מניפולציה=manipulacya נויטרון=neyTron נויטרונים=neyTronim ניטרון=neyTron
נוירוביולוגיים=neyrobiyologiyim מתנול=meTanol מתמטיקאי=maTemaTiqay מתמטיקאים=maTemaTiqa'im מתמטית=maTemaTit מתמטיקה=maTemaTiqa
מליארד=milyard מליארדי=milyardE מיליארד=milyard מיליארדים=milyardim מיליון=milyon מיליוני=milyonE מיליונים=milyonim
מיקרוסקופיסט=miqrosqopisT מיסטיק=misTiq מינוריות=minoriyot טיטניום=TiTanyum מדוזה=meduza מדוזות=meduzot מגהביט=megabiT
פורמט=formaT פורמטים=formaTim מטרופולין=meTropolin ליניאריות=line'ariyut לייק=layq לייקים=layqim ונדליזם=vandalizm
לוגיקה=logiqa אנטילופה='anTilopa אנטילופות='anTilopot אונקיה='unqya אובייקט='obyeqT אובייקטים='obyeqTim איסלאם='islam
כלוריד=xlorid אטריום='aTryum יוניון=yunyon טרנסג'נדר=Transjender טרנסג'נדרים=Transjenderim טרמפ=Tremp טרמפים=Trempim
טרמפיסט=TrempisT טרמפיסטים=TrempisTim טרמיט=TermiT טרמיטים=TermiTim טריצרטופס=TriceraTops טרייצרטופסים=TriceraTopsim
טריליוני=Trilyonim טריביון=Tribyun טלפוטו=TelefoTo טאבלט=TableT טאג'ינים=Tajinim זיגוראט=ziguraT זיגוראטים=ziguraTim
תיאוריית=te'oryat סלקציה=seleqcya סופטבול=sofTbol מגזין=magazin מגזינים=magazinim קטסטרופה=qaTasTrofa ויקינג=viqing
ויקינגים=viqingim ויקינגי=viqingi היפראקטיביות=hiperaqTiviyut יגואר=yagu'ar יגוארים=yagu'arim אודיסיאה='odise'a
אסרטיבית='aserTivit אסרטיבי='aserTivi אטלס='aTlas שימפנזה=$impanza שימפנזות=$impanzot ריינג'ר=rEnjer ריינג'רים=rEnjerim
רגימנט=regimenT קרוז=qruz קרוזים=qruzim קלאסי=qlasi קלאסיים=qlasiyim קלאסית=qlasit קטסטרופיזציה=qaTasTrofizacya
קטלונית=qaTalonit קוסמונאוטים=qosmona'uTim קוסמונאוט=qosmona'uT פלונטר=plonTer פוטוספירה=foTosfera פוטוגני=foTogeni פאג=pag
פוסט=posT פוסטים=posTim סלאלום=slalom סיקיזם=siqizm סיקיות=siqiyot מוריורים=moryorim מונותאיסטיות=monoTe'isTiyot
היפיקפוניה=hipoqapnya היפותרמיה=hipoTermya הוסטל=hosTel הוסטלים=hosTelim הומינידים=hominidim הומו=homo ולוצירפטור=velocirapTor
וולוצירפטור=velocirapTor הומאוסטזיס=home'osTazis אוזון='ozon ג'ודו=judo ג'ודוקה=judoqa ז'רגון=Jargon ז'אנר=Janer ז'קט=JaqeT
גרג'=garaJ מסאז'=masaJ בז'=beJ אקטיביסט='aqTivisT אסיסט='asisT אסיסטים='asisTim אינטרנטית='inTerneTit אינטרנט='inTerneT
אינדיבידואלית='individu'alit אינדיבידואלי='individu'ali אימפריאליזם='imperyalizm אוגורית='uygurit אופנישדות='upani$adot
אטמוספירה='aTmosfera אטמוספריים='aTmosferiyim דלוקס=delaqs דיוויזיה=divizya דיווה=diva דייטינג=dETing דייט=dET דייטים=dETim
גורואים=guru'im גראס=gras גובה=govah בייסבול=bEsbol בינאריים=binariyim ביוריתמוס=biyoriTmus ביוטי=byuTi איטריה='iTriya
אתיקה='eTiqa אקורדיון='aqordyon אקספוננציאלי='eqsponencyali אקספו='eqspo אקסו='eqso אסקימואים='esqimo'im אסקימואי='esqimo'i
אסטרו='asTro אנטארקטיים='anTarqTiyim אינטריגה='inTriga אינטראקטיבית='inTeraqTivit אינטראקטיביים='inTeraqTiviyim
אינואיטים='inu'iTim אייתוללה='ayaTola אייפודים='aypodim אייפוד='aypod אורנגאוטן='orangu'Tan אורנגאוטנים='orangu'Tanim
אוסטרלופיתקוס='osTralopiTequs אודישן='odi$en אוברול='overol אדיוקיישן='edyuqE$en רדיוס=radyus רדאר=radar ראדאר=radar
רובוטיקה=roboTiqa רומן=roman רומנטי=romanTi רומנטית=romanTit בנזין=benzin בננה=banana ברביקיו=barbiqyu ברוקולי=broqoli
ברמן=barmen בר=bar גארלי=garli ג'יפ=jip ג'ירפה=jirafa ג'וק=juq ג'ל=jel ג'ט=jeT דיאטה=dyeTa דיגיטלי=digiTali דיגיטלית=digiTalit
דינמיקה=dinamiqa דיסקו=disqo דלפין=delfin דרמטי=dramaTi הובי=hobi היסטריה=hisTerya היפופוטם=hipopoTam הליקופטר=heliqopTer
הרמוניה=harmonya הורמון=hormon ויטמין=viTamin ויטמינים=viTaminim וטרינר=veTerinar ואט=vaT וופל=vafel וודקה=vodqa טוסט=TosT
טונה=Tuna טופו=Tofu טכניקה=Texniqa טכני=Texni טכנית=Texnit טכנאי=Texnay טמפון=Tampon טניס=Tenis טנק=Tanq טקטיקה=TaqTiqa
טקסי=Taqsi טראקטור=TraqTor טרקטור=TraqTor טרנד=Trend טריק=Triq טרמינל=Terminal יוגורט=yogurT כרוניקה=xroniqa
כרונולוגיה=xronologya כלור=xlor כימיה=kimya כימיקל=kemiqal כימיקלים=kemiqalim כולסטרול=qolesTerol לזניה=lazanya לייזר=lEzer
לימונדה=limonada ליגה=liga ליקר=liqer מגנט=magneT מדאם=madam מונולוג=monolog מודל=model מודם=modem מודעה=moda`a מוטור=moTor
מטאור=meTe'or מטאוריט=meTe'oriT מטאוריטים=meTe'oriTim מיליונר=milyoner מיקרו=miqro מיקרוגל=miqrogal מיקסר=miqser מנטרה=manTra
מנטלי=menTali מנטלית=menTalit מסקרה=masqara מסטיק=masTiq מרגרינה=margarina מרתון=maraTon מרקר=marqer נאצי=naci נאצים=nacim
נאצית=nacit נוטריון=noTaryon ניקוטין=niqoTin ניילון=naylon נרקוטי=narqoTi נרקומן=narqoman סאגה=saga סאונה=sa'una סדיסט=sadisT
סויה=soya סוודר=sveder סולו=solo סולרי=solari סוכרזית=suqrazit סולידריות=solidariyut סולידי=solidi סופרמרקט=supermarqeT
סטייק=sTEq סטאז'=sTaJ סטטוס=sTaTus סטטי=sTaTi סטטיסטיקה=sTaTisTiqa סטטיסטי=sTaTisTi סטריאו=sTere'o סטרילי=sTerili
סיגריה=sigarya סיגריות=sigaryot סיגר=sigar סימטריה=simeTrya סימפטום=simpTom סימפטומים=simpTomim סימפטיה=simpaTya סינור=sinar
סינית=sinit סלון=salon סלט=salaT סלולר=selular סלפי=selfi סלוגן=slogan סמינר=seminar סמסטר=semesTer סמל=semel סנגור=sanegor
סנדל=sandal סנדלים=sandalim ספא=spa ספגטי=spageTi ספונטני=sponTani ספונסר=sponser ספורט=sporT ספירלה=spirala ספם=spam
ספרינט=sprinT סצנה=scena סקי=sqi סקס=seqs סקסי=seqsi סקנדינביה=sqandinavya סקופ=squp סקיצה=sqica סרדין=sardin סרדינים=sardinim
סריאלי=seryali סרטיפיקט=serTifiqaT פאזל=pazel פאניקה=paniqa פאנל=panel פאנק=panq פודינג=puding פודרה=pudra פוליטיקה=poliTiqa
פוליטי=poliTi פוליטית=poliTit פוליטיים=poliTiyim פוליטיקאי=poliTiqay פוליטיקאים=poliTiqa'im פולקלור=folqlor פופ=pop
פופקורן=popqorn פוקוס=foqus פוקר=poqer פורום=forum פורומים=forumim פורמולה=formula פורנו=porno פוטושופ=foTo$op פיאנו=pyano
פיג'מה=pijama פיגמנט=pigmenT פיקניק=piqniq פיקסל=piqsel פיצריה=piceriya פירמידה=piramida פירמידות=piramidot פירמידת=piramidat
פלאפל=falafel פלאפון=pelefon פלטפורמה=plaTforma פלסטיק=plasTiq פלסטי=plasTi פנטזיה=fanTazya פנסיה=pensya פנסיון=pensyon
פסיכולוג=psixolog פסיכולוגי=psixologi פסיכולוגית=psixologit פסיכולוגיה=psixologya פסיכולוגים=psixologim פסימי=pesimi
פקולטה=faqulTa פקס=faqs פרוטוקול=proToqol פרוטון=proTon פרוטונים=proTonim פרובלמה=problema פרופיל=profil פרופסורים=profesorim
פרוצדורה=procedura פרוז'קטור=proJeqTor פרמטר=parameTer פרמטרים=parameTrim פריים=praym פרימיטיבי=primiTivi
פרימיטיבית=primiTivit פרינט=prinT פרספקטיבה=perspeqTiva פסטורלי=pasTorali פסימיות=pesimiyut פלנטה=planeTa פלורסנט=flu'oresenT
פלמנקו=flamenqo פלירט=flirT צ'אט=CaT צ'יפס=Cips צ'ילי=Cili צ'לו=Celo צלופן=celofan צנזורה=cenzura צנטרום=cenTrum ציני=cini
קאמבק=qambeq קבב=qebab קברט=qabareT קוד=qod קודקוד=qodqod קוביה=qubiya קואופרטיב=qo'operaTiv קוהרנטי=qoherenTi קוורץ=qvarc
קוקאין=qoqa'in קוקטייל=qoqTEl קוקה=qoqa קולה=qola קולג'=qolej קולגה=qolega קולגות=qolegot קוליט=qoliT קולקטיב=qoleqTiv
קולקטיבי=qoleqTivi קולקציה=qoleqcya קומבינציה=qombinacya קומדיה=qomedya קומיקס=qomiqs קומי=qomi קומפוזיציה=qompozicya
קומפקטי=qompaqTi קומפלקט=qompleqT קונגרס=qongres קונדום=qondom קונדיטוריה=qondiTorya קונוס=qonus קונסטרוקציה=qonsTruqcya
קונסול=qonsul קונסולת=qonsolat קונספירציה=qonspiracya קונסרבטיבי=qonservaTivi קונספט=qonsepT קונקרטי=qonqreTi קופון=qupon
קורבן=qorban קוראן=qur'an קורס=qurs קורסים=qursim קוסמי=qosmi קוסמטיקה=qosmeTiqa קורקט=qoreqT קזינו=qazino קזואל=qezu'al
קיבוץ=qibuc קיבוצים=qibucim קייטרינג=qETering קילומטרז'=qilomeTraJ קיוסק=qyosq קיטש=qiT$ קינוח=qinuaH קלוריה=qalorya
קלוריות=qaloryot קלינאית=qlina'it קלישאה=qli$a'a קלמנטינה=qlemenTina קליפ=qlip קמפוס=qampus קנביס=qanabis קנטינה=qanTina
קנון=qanon קסטה=qaseTa קסדה=qasda קסטל=qasTel קצ'ופ=qeCop קפה=qafe קפיטליזם=qapiTalizm קפיטליסטי=qapiTalisTi קצב=qecev
קרדיט=qrediT קריירה=qaryera קריטריון=qriTeryon קריטריונים=qriTeryonim קריסטל=qrisTal קריקט=qriqeT קריקטורה=qariqaTura
קרטה=qaraTe קרם=qrem קרמיקה=qeramiqa קרנבל=qarnaval קרנבלים=qarnavalim קרמל=qaramel ראיון=re'ayon ראלי=rali רגאיי=regE
רגבי=ragbi רדיקלי=radiqali רדיקלים=radiqalim רדיו=radyo רדיואקטיבי=radyo'aqTivi רדיואקטיבית=radyo'aqTivit רובל=rubel
רולטה=ruleTa רומנטיקה=romanTiqa רוקט=roqeT רוטינה=ruTina רטוריקה=reToriqa רטרו=reTro ריאלי=re'ali ריאליטי=riyaliTi
ריאליזם=re'alizm ריאקטור=re'aqTor ריטואל=riTu'al ריבית=ribit רילוקיישן=riloqE$en ריקושט=riqo$eT רלוונטית=relevanTit
רנטגן=renTgen רספקט=respeqT רפורמות=reformot רפרטואר=reperTu'ar רצפט=recepT רציונל=racyonal ריתמוס=riTmus שוקולד=$oqolad
שמפו=$ampo שמפניה=$ampanya שניצל=$nicel שף=$ef שרימפס=$rimps שופינג=$oping שייק=$Eq שלאגר=$lager שיק=$iq שאנטי=$anTi
תרמיל=tarmil תרמוס=Termos תמה=Tema תמות=Temot תרפיה=Terapya תרפיסט=TerapisT תיק=tiq תה=te תאוריה=te'orya תאוריות=te'oryot
תזה=Teza תאולוגיה=Te'ologya אבסורד='absurd אבסורדי='absurdi אבסולוטי='absoluTi אבוקדו='avoqado אוטו='oTo אוטובוס='oTobus
אוטובוסים='oTobusim אוטוסטרדה='oTosTrada אוטיזם='oTizm אוטיסט='oTisT אופטימי='opTimi אופטימית='opTimit אופטימיות='opTimiyut
אופציונלי='opcyonali אופוזיציה='opozicya אוקיי='oqEy אורגזמה='orgazma אורגיה='orgya אוריינטציה='oryenTacya אורקל='oraqel
אורתודוקסי='orTodoqsi אורתודוקסים='orTodoqsim אורתופד='orTopod אותנטיות='oTenTiyut אזוב='ezov איגלו='iglu אידיאל='ide'al
אידיאולוגיה='ide'ologya אידיאולוגית='ide'ologit אידיאליסט='ide'alisT אידיוט='idyoT אידיוטי='idyoTi אינדקס='indeqs
אינטגרציה='inTegracya אינטגרלי='inTegrali אינטואיציה='inTu'icya אינטימי='inTimi אינטימית='inTimit אינטלקטואל='inTeleqTu'al
אינטליגנציה='inTeligencya אינטליגנטי='inTeligenTi אינטנסיבי='inTensivi אינטנסיבית='inTensivit אינטראקציה='inTeraqcya
אינטראקציות='inTeraqcyot אינטרס='inTeres אינטרסים='inTeresim אינסטינקט='insTinqT אינסטלטור='insTalaTor אינסטגרם='insTagram
אינפורמציה='informacya אינפקציה='infeqcya אינפלציה='inflacya אינקובטור='inqubaTor אינדיקטור='indiqaTor אירוניה='ironya
אירוני='ironi איי-פי='aypi אימונולוגי='imunologi אימפולס='impuls אימפקט='impaqT אלגברה='algebra אלגוריתם='algoriTm
אלגוריתמים='algoriTmim אלטרנטיבה='alTernaTiva אלטרנטיבי='alTernaTivi אלטרנטיבית='alTernaTivit אלגנטי='eleganTi
אלגנטית='eleganTit אלכוהוליסט='alqoholisT אלמוגים='almogim אלקטרוני='eleqTroni אלקטרונית='eleqTronit אלקטרוניים='eleqTroniyim
אלקטרון='eleqTron אלקטרונים='eleqTronim אלקטרוניקה='eleqTroniqa אמביציה='ambicya אמבולנס='ambulans אמבולנסים='ambulansim
אמוציה='emocya אמוציונלי='emocyonali אמפתיה='empaTya אמריקאי='ameriqa'i אמריקאית='ameriqa'it אמריקאים='ameriqa'im
אמריקאיים='ameriqa'iyim אמריקני='ameriqani אמריקנית='ameriqanit אנגלי='angli אנגלים='anglim אנונימי='anonimi
אנונימית='anonimit אנושי='eno$i אנטיביוטיקה='anTibyoTiqa אנטישמיות='anTi$emiyut אנטישמי='anTi$emi אנטי='anTi אנטומיה='anaTomya
אנציקלופדיה='enciqlopedya אנקדוטה='aneqdoTa אנרכיה='anarxya אסוציאציה='asocyacya אסטמה='asTma אסטרולוגיה='asTrologya
אסטרונאוט='asTrona'uT אסטרונאוטים='asTrona'uTim אסתטי='esTeTi אסתטיקה='esTeTiqa אספלט='asfalT אספירין='aspirin
אפוקליפסה='apoqalipsa אפיזודה='epizoda אפידמיה='epidemya אפרוח='efroaH אפקט='efeqT אפקטיבי='efeqTivi אקדח='eqdaH
אקולוגיה='eqologya אקוסטי='aqusTi אקלים='aqlim אקסטרים='eqsTrim אקסצנטרי='eqscenTri אקראי='aqra'i אקרובטיקה='aqrobaTiqa
אקרילי='aqrili ארגונומי='ergonomi ארומה='aroma אריסטוקרטיה='arisToqraTya ארכיאולוגיה='arxe'ologya ארכיאולוגית='arxe'ologit
ארכאולוגי='arxe'ologi ארכיאולוגי='arxe'ologi ארכיאולוג='arxe'olog ארכיאולוגים='arxe'ologim ארכיון='arxiyon אתאיסט='aTe'isT
אתר='atar אתגר='etgar אתגרים='etgarim בולשיט=bul$iT בונוס=bonus בטון=beTon בקטריה=baqTerya בקטריאלי=baqTeryali
ביוגרפיה=biyografya ביולוגיה=biyologya ביופסיה=byopsya ביטחוני=biTHoni ביוכימיה=biyokimya ביסקוויט=bisqviT ביקיני=biqini
בירוקרטיה=byuroqraTya בלון=balon בלונים=balonim בלט=baleT בלשן=bal$an בנדנה=bandana בנקאי=banqa'i באפר=bafer ברונזה=bronza
ברז=berez ברוטאלי=bruTali ברומטר=baromeTer ברלינאי=berlina'i ברוקר=broqer גזים=gazim גיטרה=giTara גיאומטריה=ge'omeTrya
גיאולוגיה=ge'ologya גנגסטר=gangsTer גנטיקה=geneTiqa גנרטור=generaTor גל=gal גליקוגן=gliqogen גלובוס=globus גלוטן=gluTen
גלוקוז=gluqoza גלידה=glida גמבה=gamba גראפים=grafim גרף=graf גרפיקה=grafiqa גרפי=grafi גרנולה=granola גריל=gril
גרוטסקי=groTesqi דואר=do'ar דוגמטי=dogmaTi דוגמנית=dugmanit דוקטורט=doqToraT דוקטרינה=doqTrina דוקומנטרי=doqumenTari
דטרגנט=deTergenT דיאגנוזה=dyagnoza דיאגרמה=dyagrama דיאלוג=dyalog דיאלקט=dyaleqT דילמה=dilema דימוי=dimuy דינוזאור=dinoza'ur
דינוזאורים=dinoza'urim דינמיט=dinamiT דיפלומה=diploma דיפלומטיה=diplomaTya דיפלומטית=diplomaTit דמגוגיה=demagogya
דמוקרטיה=demoqraTya דמוקרטי=demoqraTi דמוקרטית=demoqraTit דמוקרטיים=demoqraTiyim דמוקרטיות=demoqraTiyot דפוס=dfus
דקורציה=deqoracya דרגש=darga$ אגזוז='egzoz אגוז='egoz אגוזים='egozim אלבום='album אלבומים='albumim אלגוריה='alegorya
אלוף='aluf דיל=dil דילים=dilim שייקים=$Eqim דילן=dilan ורסיה=versya גרסה=girsa,garsa
"""

# Names of places and people, months and days: they take no article.
PLACES = """
מתן=matan קיסינג'ר=qisinjer קירבי=qirbi קייסי=qEsi קינגסווי=qingsvEy קייחון=qEHun קונסטנטינופול=qonsTanTinopol
איסטנבול='isTanbul קולבר=qolber קאבולטור=qabulTur קאסאס=qasas קאפוצו=qapuco צ'אודרי=Caudri צ'טהאם=CaTam צ'אטהאם=CaTam
צ'יאו=Ciao צ'אקו=Caqo פרנקס=frenqs פרנצ'ישק=franCi$eq פרסל=parsel פיורלנד=fyorland פונסקה=fonseqa פונדיי=fandi פונג'אב=panjab
פוהאמבה=puhamba פוג'יאן=fujyan פדרילו=pedrilo פאתיח=fatiaH פארקי=parqi פאלאוואן=palavan פאלמייראס=palmEras פאטוס=paTos
פורמוזה=formoza פליפה=felipe פיקט=piqeT סרוג'ה=saruja סקוט=sqoT סנטורום=senTorum סמירנה=smirna סלאניה=slaniya סירק=sireq
סיינט=sEnT סידני=sidni סטרנס=sTerns סטראבו=sTrabo סטירנס=sTirns סטופאן=sTopan סטארמר=sTarmer סטארדאסט=sTardasT סול=se'ul
סאול=sa'ul סווריג'ס=saverijs סאקיס=saqis סאליבן=salivan סאטורו=saToru סאו=sa'o נסאר=nasar ניקלאס=niqolas ניקולאס=niqolas
ניקול=niqol נובה=nova נדיה=nadya נגורונגורו=ngorongoro נגאסאקי=nagasaqi הירושימה=hiro$ima נאנאק=nanaq מקסלו=maqselo
מקמורדו=meqmerdo מקבת=maqbeT פראג=prag פולינזיה=polinezya סנטיאגו=sanTyago סנטו=sanTo סומליה=somalya סביליה=sevilya
מוראקוט=moraqoT מוצ'נגה=mocenga מוסקוקה=musqoqa מוסאק=musaq ונקובר=vanquver וונקובר=vanquver בייג'ינג=bEjing אאודי='a'udi
דנקירק=danqerq מאנארולה=manarola מאסלו=maslo שקאר=$aqar קטאר=qaTar פניקה=feniqa פיירבנקס=ferbanqs פוארטו=pu'erTo ריקו=riqo
ליגוריה=ligurya סנטה=sanTa סלי=sali סיאם=siyam סטוצ'י=sTuCi נורמנדי=normandi לינגואה=lingva ליונסגייט=layonzgET לידיה=lidya
ליאונה=le'ona טרנטון=TrenTon טהיטי=TahiTi לטביה=laTviya ליטא=liTa אסטוניה='esTonya לוקווד=loqvud לופטהנזה=lufThanza
לודין=ludin הודו=hodu דיסנילנד=disnilend דיסניוורלד=disnivorld דילון=dilon בלייק=blEq בוטסואנה=boTsvana בארדיה=bardiya
באפלו=bafalo אלבקרקי='albeqerqi אירקוטסק='irquTsq אזרבייג'ן='azerbayjan אזרבייג'אן='azerbayjan אולדסמוביל='oldzmobil
יארומיר=yaromir יאגר=yager יואינג=yu'ing יוטה=yuTa טרפלגר=Trafalgar טרנסניסטריה=TransnisTriya טריניטי=TriniTi טרייסי=TrEsi
טרויה=Troya טסלה=Tesla טיילר=TEler טייבה=TEba טיטאן=TiTan טיוטה=ToyoTa טורקיש=Tarqi$ טופר=Toper טוני=Toni טונגה=Tonga
טוטו=ToTo טוויסט=TvisT טאמאקי=Tamaqi טאלין=Talin טאיוואן=Tayvan טאון=Ta'un טאג=Tag חאבייר=Havyer ח'אמנאי=Hamene'i חאן=Han
זפאטרו=zapaTero זאייט=zayT רנאצה=renaca רמן=raman ורדה=varda קלאלק=qlaleq פייאגואה=payagva פונאקה=fonaqa סקו=sqo ונוס=venus
מריו=maryo מיקרוסופט=mayqrosofT מייקרוסופט=mayqrosofT מונטרוסו=monTeroso מוסלום=muslum וילנה=vilna ורשה=var$a
וירג'יניה=virjinya וירג'ין=virjin וירג'ן=verjen וינה=vina ויסלר=visler וילסון=vilson וייס=vEs וייטהול=vayThol ווייטהול=vayThol
ויוטה=yuTa יאיר=ya'ir וורלד=vorld ווסט=vesT ווטייה=vaTya וואיטמאטה=vayTemaTa אורדו='urdu ולדיסלב=vladislav ולינגטון=velingTon
וולינגטון=velingTon ויקישיתוף=viqi$ituf ויקיחדשות=viqiHada$ot גלזגו=glazgo קינגס=qings סנטוריני=sanTorini בוואריה=bavarya
אריסטופנס='arisTofanes איידהו='Edaho איטוטאקי='ayTuTaqi אדינבורו='edinburo אדוארד='edvard הרצברג=hercberg הנוקוק=hanuquq
ניאגרה=nyagara נאמי=nami המילטון=hamilTon המבורג=hamburg מאורי=ma'ori מאורים=ma'orim הליארס=hilyars לואר=lu'ar
הלדרסוויק=heldersviq היספניולה=hispanyola היטושי=hiTo$i הורוקס=horoqs הומרוס=homeros הולבורן=holborn וולגה=volga הנגי=hangi
הנגול=hangul דנובה=danuba גרדיאן=gardyan גלאפגוס=galapagos גלפגוס=galapagos גלאפאגוס=galapagos בלקן=balqan האריס=haris
ארטיבוניט='arTiboniT האסטינגס=hEsTings איליושין='ilyu$in איליאדה='ilyada אייפון='ayfon אייפד='ayped הווארד=havard
האוורד=havard האווארד=havard אוורד='avard דרימר=drimer דרייב=drayv דאעש=da`e$ דלהי=delhi דלהאוזי=dalhuzi דוקסברי=daqsberi
דומינגו=domingo דבונפורט=davenporT דאסטין=dasTin דאונינג=da'uning גרסיה=garsiya גרנט=granT גראנט=granT גרנוויל=grenvil
גרנדה=granada גרילי=grili גרידלי=gridli גראנד=grend גלין=glin גלילאו=galile'o גלורי=glori גילארד=gilyard גייטס=gETs גייט=gET
גורמאט=gormaT גורדי=gordi גורדון=gordon גומולקה=gomulqa גולדאסט=goldasT גאמה=gama ג'רמיה=jeremaya ג'פרסון=jeferson ג'ף=jef
ג'מייקה=jamEqa ג'וסון=joson ג'וני=joni ג'ונגום=jongom ג'וליה=julya ג'ובס=jobs ג'ובאני=jovani ג'סטין=jasTin ג'סיקה=jesiqa
ג'ניפר=jenifer ג'ייסון=jEson ג'ואן=jo'an ג'נבה=jeneva ז'נבה=Jeneva ג'קרטה=jaqarTa ג'יבוטי=jibuTi תלור=Talor שארלוט=$arloT
ריו=riyo ברנסון=brenson ברמר=bremer ברלינר=berliner בריסביין=brizbEn ברטולומה=barTolome ברוקס=bruqs ברוסטנברג=brusTenberg
ברוגלנד=brugland קרייסטצ'רץ'=qraysTCerC קרייסטצ'רץ=qraysTCerC קנדהאר=qandahar קהיר=qahir פלרמו=palermo פיטסבורג=piTsburg
סאני=sani ניירובי=nayrobi מרילנד=merilend מלטה=malTa מיניאפוליס=minyapolis מומביי=mumbay מאווי=ma'ui בלגרד=belgrad בלאק=bleq
בלאקס=bleqs כרתים=kretim בירמינגהאם=birmingham יוהנסבורג=yohanesburg בטצ'לור=beTCelor טנזניה=Tanzanya טורונטו=ToronTo
טוברוק=Tobruq זגרב=zagreb ז'אנגג'יאקו=Janjyaqo בורסלינו=borselino בוקרשט=buqare$T בוטהא=boTa ורסאי=versay וורסאי=versay
ווסטמינסטר=vesTminsTer וומבלי=vembli בוב=bob הליפקס=halifaqs דבלין=dablin גיאנה=gayana גזיבו=gazibo בורנאו=borne'o
אתונה='atuna אפסוס='efesos אנגולה='angola אליס='alis אוסקה='osaqa אוהיו='ohayo אואהו='o'ahu אתלרד='eTelred ארקטוס='arqTus
ארטמיס='arTemis אספאו='aspa'o אסטורוי='osToroy אנטוליה='anaTolya אנגקור='angqor אמירטס='emirETs אלסנדרו='alesandro
אלכסיו='aleqsyo אלכס='aleqs אליזבתי='elizabeTi אלונזו='alonzo אלדן='eldan אלדוויץ'='aldviC אלברט='alberT אלברטו='alberTo
איתר='iter איתיחאד='itiHad אישיקאווה='i$iqava אינדיאנפוליס='indyanapolis איליה='ilya איירליינז='ErlEnz איימי='Emi איימז='Emz
איזמיר='izmir איוולסקי='ivelsqi איביי='ibEy אורלנדו='orlando אוקטלנד='oqTland אוקה='oqa אופיס='ofis אונטריו='onTeryo
אולמן='ulman אולאף='olaf אולף='ulf אוואנג'לוס='evangelos אוגוסטוס='ogusTus אובאנאזאווא='obanazava או'פלין='oflin אהוד='ehud
אדגר='edgar אבו='abu אלבניה='albanya אנדורה='andora אוזבקיסטן='uzbeqisTan אוגנדה='uganda אורוגוואי='urugvay אריתריאה='eriTre'a
בהאמה=bahama בחריין=baHrEn בוליביה=bolivya בורמה=burma מיאנמר=myanmar בלארוס=belarus בנגלדש=bangalde$ גאנה=gana
גואטמלה=gvaTemala גינאה=ginE'a גיברלטר=gibralTar האיטי=ha'iTi הונדורס=honduras זנזיבר=zanzibar טוגו=Togo טג'יקיסטן=TajiqisTan
טורקמניסטן=TurqmenisTan ירדן=yarden ישראל=yiSra'el כווית=kuvEt לאוס=la'os לבנון=levanon ליבריה=liberya ליכטנשטיין=liHTen$TEn
מאוריטניה=ma'uriTanya מאוריציוס=ma'uricyus מדגסקר=madagasqar מוזמביק=mozambiq מונגוליה=mongolya מונקו=monaqo
מונטנגרו=monTenegro מלאווי=malavi מאלי=mali מצרים=micrayim מקדוניה=maqedonya ניגריה=nigerya ניז'ר=niJer ניקרגואה=niqaragva
נמיביה=namibya סודן=sudan סוריה=surya סין=sin סלובניה=slovenya סלובקיה=slovaqya סנגל=senegal סעודיה=sa`udya סרביה=serbya
סרילנקה=srilanqa לנקה=lanqa עומאן=`oman פנמה=panama פלסטין=falesTin פיליפינים=pilipinim צרפת=carfat קולומביה=qolombya
קונגו=qongo קוסובו=qosovo קוסטה=qosTa ריקה=riqa קזחסטן=qazaHsTan קירגיזסטן=qirgizsTan קמרון=qamerun קנדה=qanada
קפריסין=qafrisin קרואטיה=qro'aTya רואנדה=ru'anda תימן=tEman תורכיה=turqya יפן=yapan גרמניה=germanya אפריקה='afriqa אסיה='asya
אמריקה='ameriqa ספרטה=sparTa בבל=bavel כנען=kna`an בוסניה=bosnya הרצגובינה=hercegovina צ'אד=Cad דובאי=dubay אמירויות='emiruyot
סלבדור=salvador ונצואלה=venecu'ela טרינידד=Trinidad ברבדוס=barbados פיג'י=fiji סמואה=samo'a ירושלים=yeru$alayim תל=tel
אביב='aviv תל-אביב=tel'aviv חיפה=Hefa אילת='Elat אשדוד='a$dod אשקלון='a$qelon טבריה=Tverya צפת=cfat עכו=`ako נצרת=nacrat
נתניה=netanya הרצליה=hercliya רעננה=ra`anana רחובות=reHovot חולון=Holon יפו=yafo בית-לחם=betleHem יריחו=yeriHo רמאללה=ramala
רפיח=rafiaH עזה=`aza גליל=galil נגב=negev גולן=golan כנרת=kineret חרמון=Hermon יהודה=yehuda שומרון=$omron לוד=lod רמלה=ramla
מודיעין=modi`in אריאל='ari'el סיני=sinay דימונה=dimona באר=be'er שבע=$eva` פתח=petaH תקווה=tiqva גבעתיים=giv`atayim
אמסטרדם='amsTerdam אנקרה='anqara בגדד=bagdad בואנוס=bu'enos איירס='Eres בודפשט=budape$T בירות=bErut בריסל=brisel
ברצלונה=barcelona דמשק=dameseq האג=hag הוואנה=havana הלסינקי=helsinqi ונציה=venecya טהרן=Teheran טריפולי=Tripoli לוצרן=lucern
ליברפול=liverpul לייפציג=lEpcig לימה=lima ליסבון=lisbon מדריד=madrid מיאמי=mayami מילאנו=milano מינכן=minHen מנילה=manila
מרסיי=marsEy נאפולי=napoli סופיה=sofya סיאול=se'ul פירנצה=firence פקין=peqin פרנקפורט=franqfurT ציריך=ciriH קאבול=qabul
קופנהגן=qopenhagen קייב=qiyev קייפטאון=qEpTa'un קולקטה=qolqaTa קראצ'י=qaraCi ריאד=riyad שטוקהולם=$Toqholm שנחאי=$anHay
בנגקוק=bangqoq האנוי=hanoy מלבורן=melbern אוקספורד='oqsford מנהטן=manheTen ברוקלין=bruqlin הוליווד=holivud סיאטל=si'eTel
דטרויט=deTroyT דאלאס=dalas יוסטון=yusTon פילדלפיה=filadelfya קולורדו=qolorado אילינוי='ilinoy מישיגן=mi$igen אריזונה='arizona
נבדה=nevada לואיזיאנה=lu'izyana מיסיסיפי=misisipi טנסי=Tenesi קנטקי=qenTaqi מסצ'וסטס=masaCuseTs אורגון='oregon מונטנה=monTana
ויסקונסין=visqonsin אינדיאנה='indyana ג'רזי=jerzi מקסיקו=meqsiqo קוויבק=qvibeq אלברטה='alberTa מונטריאול=monTre'ol
אהרון='aharon אהרן='aharon אליעזר='eli`ezer אלון='alon אסף='asaf אילן='ilan אילנה='ilana איל='eyal אייל='eyal אביגיל='avigayil
אורית='orit אורלי='orli אפרים='efrayim ארז='erez אמנון='amnon אמיר='amir אלעד='el`ad אופיר='ofir איילת='ayelet איריס='iris
בועז=bo`az ברק=baraq ברוך=barux גלית=galit גילה=gila גבריאל=gavri'el דליה=dalya דפנה=dafna דורון=doron דינה=dina הדס=hadas
הלל=hilel זאב=ze'ev זכריה=zexarya חזקיה=Hizqiya יהונתן=yehonatan יואב=yo'av יואל=yo'el יובל=yuval ירון=yaron ישעיהו=ye$a`yahu
ירמיהו=yirmeyahu יחזקאל=yeHezqel יונה=yona כרמל=karmel כרמית=karmit לילך=lilax לימור=limor מנחם=menaHem מרדכי=mordexay
נחום=naHum נחמיה=neHemya נתן=natan נתניהו=netanyahu נפתלי=naftali נדב=nadav ניצן=nican סיגל=sigal סיון=sivan עודד=`oded
עופר=`ofer עוזי=`uzi עמוס=`amos עמנואל=`imanu'el עינת=`Enat ענת=`anat ענבל=`inbal עידו=`ido עידן=`idan פנחס=pinHas צחי=caHi
קרן=qeren רותי=ruti רינה=rina רועי=ro`i רפאל=rafa'el שאול=$a'ul שלומי=$lomi שמעון=$im`on שמשון=$im$on שושנה=$o$ana
שולמית=$ulamit שרון=$aron תומר=tomer תומס=Tomas הרצל=hercel בגין=begin רבין=rabin אולמרט='olmerT גוריון=guryon ויצמן=vaycman
רמון=ramon איינשטיין='EnsTEn פרויד=froyd מרקס=marqs לנין=lenin סטלין=sTalin נפוליאון=napole'on צ'ה=Ce קסטרו=qasTro גנדי=gandi
מנדלה=mandela מוצרט=mocarT בטהובן=beThoven באך=baH שקספיר=$eqspir ביידן=bayden נלסון=nelson וויליאם=vilyam ויקטור=viqTor
הנרי=henri אנדרו='endru אלכסנדרה='aleqsandra אדם='adam קיילי=qEli לינדה=linda לורה=lora לינקולן=linqoln מריה=marya מרק=marq
מתיו=meTyu סטיב=sTiv סטיבן=sTiven סטפן=sTefan פאולו=pa'ulo פדרו=pedro קרל=qarl קרלוס=qarlos קלאוס=qla'us פרנסיס=frensis
אנדריאה='andre'a אנטוניו='anTonyo חוסיין=husEn סדאם=sadam אחמד='aHmad מוחמד=muHamad מחמוד=maHmud עבאס=`abas ערפאת=`arafaT
אסד='asad מובארק=mubaraq אבראהים='ibrahim תשרי=ti$rE חשוון=He$van כסלו=kislev טבת=Tevet אדר='adar ניסן=nisan אייר='iyar
סיוון=sivan תמוז=tamuz אלול='elul פסח=pesaH חנוכה=Hanuka פורים=purim סוכות=sukot שבועות=$avu`ot כיפור=kipur השנה=ha$ana
קריסמס=qrismas ראש-השנה=ro$ha$ana אברדין='aberdin אדלייד='adelEd אוסלו='oslo אוטווה='oTava אודסה='odesa אטלנטה='aTlanTa
אינסברוק='insbruq אנטוורפן='anTverpen אנטליה='anTalya אקרה='aqra אשוויץ='o$vic בולטימור=balTimor בורדו=bordo בזל=bazel
בילבאו=bilba'o ברזיליה=brazilya ברטיסלבה=braTislava בריסטול=brisTol גדנסק=gdansq דאקה=daqa דוחא=doHa דרבן=durban דרזדן=drezden
ויניפג=vinipeg ולנסיה=valensya וטיקן=vaTiqan ורונה=verona זלצבורג=zalcburg חרטום=HarTum טביליסי=Tbilisi טולוז=Tuluz
טורינו=Torino יקטרינבורג=yeqaTerinburg יריבאן=yerevan לאגוס=lagos לוגאנו=lugano לידס=lids לסוטו=lesoTo לסטר=lesTer
מגדבורג=magdeburg מינסק=minsq ממפיס=memfis מפוטו=mapuTo מקאו=maqa'o מרקש=maraqe$ נירנברג=nirnberg נאסאו=nasa'o סוהו=soho
סטוקהולם=sToqholm סיביר=sibir סלוניקי=saloniqi סמרקנד=samarqand סרייבו=sarayevo פורטלנד=porTlend פיזה=piza פיניקס=finiqs
פירנאים=pirene'im פלורנטין=florenTin פרובנס=provans קאזאן=qazan קאן=qan קולן=qeln קורסיקה=qorsiqa קימברלי=qimberli קיוטו=qyoTo
קטאלוניה=qaTalonya קטלוניה=qaTalonya קיטו=qiTo קליבלנד=qlivlend קרקוב=qraqov קשמיר=qa$mir ריינה=rEna רוטרדם=roTerdam
שוויצריה=$vEcarya שטרסבורג=$Trasburg שטוטגרט=$TuTgarT שפילד=$efild תוניס=Tunis בוסתן=busTan הדסון=hadson היידלברג=hEdelberg
המפטון=hempTon הקריביים=haqaribiyim טאג'=Taj מהאל=mahal וינדהוק=vindhuq זמביה=zambya טנגנייקה=TanganEqa ימאית=yama'it
סהרה=sahara נילוס=nilus נפטון=nepTun שבתאי=$abtay אורנוס='uranus פלוטו=pluTo אוורסט='everesT רוקי=roqi אטנה='eTna וזוב=vezuv
קילימנג'רו=qilimanjaro אמזונס='amazonas ריין=rEn סיין=sen תמזה=Temza אטלנטי='aTlanTi אוקיאניה='oqyanya אוליבר='oliver
אוסקר='osqar אייזק='ayzeq אייכמן='ayHman אינגריד='ingrid אלווין='elvin אלויס='alo'is אלכסיי='aleqsey אלנבי='alenbi
אלפרד='alfred אמילי='emili אמנדה='amanda אנג'לינה='anjelina אנדי='endi אנטון='anTon אנתוני='enToni ארנולד='arnold ארנסט='ernsT
באפט=bafeT ביונסה=beyonse ביל=bil בילי=bili בנדיקטוס=benediqTus בנג'מין=benjamin ברנרד=bernard ברד=bred בראד=bred בריאן=brayan
ברוס=brus בריטני=briTni בתאני=beTani ג'ונתן=jonaTan ג'ונס=jons ג'וש=jo$ ג'וזף=jozef ג'ולי=juli ג'ים=jim ג'יין=jEn ג'ימי=jimi
ג'ין=jin ג'יל=jil ג'ירו=jiro ג'יאו=jyao ג'נינגס=jenings ג'קסון=jeqson ג'קי=jeqi ג'רארד=jerard גארי=geri גארסיה=garsiya
גבריאלה=gabri'ela גוטנברג=guTenberg גורבצ'וב=gorbaCov גרהם=graham גרטה=greTa גרג=greg דארון=daron דאגלס=daglas דאלי=dali
דון=don דונלד=donald דיאנה=dayana דייב=dEv דייויד=dEvid דיקנס=diqens דניס=denis דקסטר=deqsTer הארי=heri הומר=homer היילי=hEli
הילרי=hilari הלן=helen הנק=henq וגנר=vagner ואן=van ואלרי=valeri וולטר=volTer וורן=voren וילי=vili ולדימיר=vladimir
ויליאמס=vilyams זואי=zo'i טד=Ted טוד=Tod טולסטוי=TolsToy טים=Tim טימותי=TimoTi טינה=Tina טרודו=Trudo יוליוס=yulyus יוהאן=yohan
יוהן=yohan ייטס=yETs כריס=qris כריסטינה=qrisTina כריסטיאן=qrisTyan כריסטיאנו=qrisTyano לארי=leri לואי=lu'i לוקאס=luqas
לוסי=lusi לוקה=luqa לותר=luTer ליאו=le'o ליאונרדו=le'onardo ליזה=liza לינדזי=lindzi ליסה=lisa לסלי=lesli מאו=ma'o מאייר=mayer
מאריו=maryo מגי=megi מדונה=madona מונה=mona מוריס=moris מייסון=mEson מיכאלה=miqa'ela מילאן=milan מיקי=miqi
מיקלאנג'לו=miqelanjelo מיצ'ל=miCel מלאני=melani מקארתור=maqarTur מקדונלד=meqdonald מקדונלדס=meqdonalds מרגרט=margareT
מרטה=marTa מרילין=merilin מרסל=marsel נייט=nET ניוטון=nyuTon ניקסון=niqson ניקי=niqi נעמי=na`omi סאלי=sali סבסטיאן=sebasTyan
סוזן=suzan סופי=sofi סטאלין=sTalin סטיבנס=sTivens סטיבנסון=sTivenson סיימון=saymon סימון=simon סינדי=sindi סמית=smiT
סמית'=smiT סמנתה=samanTa סרגיי=sergey פאבלו=pablo פאול=pa'ul פאולה=pa'ola פדריקו=federiqo פוקס=foqs פורד=ford פטריק=paTriq
פטרישיה=paTri$ya פיליפ=filip פיקאסו=piqaso פיל=pil פינק=pinq פלמינג=fleming פרדי=fredi פרנץ=franc פרנציסקוס=francisqus
פרנקלין=franqlin צארלי=Carli צ'ארלי=Carli קאמרון=qameron קארל=qarl קארלוס=qarlos קארין=qarin קובי=qobi קוהן=qohen קולין=qolin
קולומבוס=qolumbus קונור=qonor קופר=quper קורט=qurT קיט=qiT קיית=qiT קית'=qiT קלארק=qlarq קליאופטרה=qle'opaTra קלואי=qlo'i
קלינט=qlinT קמילה=qamila קנדי=qenedi קרטר=qarTer קרייג=qrEg ראסל=rasel רג'ינה=rejina רודולף=rudolf רוז=roz רוזוולט=rozvelT
רוזנברג=rozenberg רומיאו=rome'o רונאלדו=ronaldo רוני=roni רוסו=ruso ריי=rEy רינגו=ringo ריצ'רדס=riCards ריצ'רדסון=riCardson
רמברנדט=rembranT שוברט=$uberT שומאן=$uman שרה=Sara תאצ'ר=TaCer תומפסון=Tompson תאילנד=tayland תאילנדי=taylandi
תאילנדים=taylandim תאילנדית=taylandit
"""

# More nouns and adjectives.
MORE = """
bayit/bat dira/ salon/salon miTbaH/ miqlaHat/miqlaH 'ambaTya/ xninasux mirpeset/ gina/ gag/ qir/ ricpa/ delet/dalt Halon/
madrega/ ma`alit/ dayar/dayar $xuna/ $xira/ $xar man`ul/ pa`amon/ kis'E $ulHan/ kursa'/kurs' kursa/ sapa/ miTa/ 'aron/
madaf/madaf mar'a/ mar'ot wilon/ kar/ karit/ sadin/sdin mizran/ mizron/ mizwada/mizwad menora/ nura/ nurot ner/ nerot
$aqa`/$qa` $eqa`/$qa` mazgan/ kirayim maqpi'/maqpi' miqrogal/ mexona/ mediaH/mediH $o'ev/$o'ab maT'aTe'/maT'aT' magevet/magab
sabon/sabon $ampu mivre$et/mivra$ mi$xa/ mi$Hat niyar/niyar $aqit/$aqiy paH/ 'a$pa/ kviSa/ gihuc/ maghec/ sulam/ paTi$/paTi$
masmer/ mavreg/ maTqa/ miqdeHa/ masor/masor Hevel/Habl deveq 'aruHa/ laHmaniya/ piTa/ Hala/ Hem'a/ gvina/ gvinat gvinot beca/
becim HaviTa/ banana/ limon/ 'agas/'agas 'afarseq/ $azif/$zif mi$mi$/ duvdevan/ duvdevanim `enav/`anav melon/ rimon/
tamar/tmar tmarim te'ena/te'en te'enim zayit/zEt zEtim 'avoqado `agvaniyot melafefon/ gezer/gzar $um/ Hasa/ kruv/ kruvit/
Hacil/ pilpel/ gamba/ tiras/ 'afuna/ 'afunim $e`u`it/$e`u`iy Humus/ falafel/ THina teHina `of/ dag/ naqniq/ naqniqiya/ $nicel/
qacica/qcic qcica/ paSTida/ `uga/ `ugot `ugiya/ sukariya/ sukariyot mamtaq/ mamtaqim glida/ glidot riba/ $emen/$aman
qemaH/qimH tavlin/ mayonez yogurT/ mic/ micim $tiya/ bira/ yEnot 'alxohol/ kos/ sefel/sfal cinxenet/cinxan cincenet/cincan
baqbuq/ qe`ara/qa`ar qa`ara/qa`ar mazleg/ kapit/kapiy sir/ maHavat/maHab maga$/maga$ tafriT/ mis`ada/ bEt- He$bon/ Ta`im/T`im
Ta`im mar maluaH/mluH Hamuc/ matoq/mtuq Harif/ tafel/tfel ra`ev/r`eb ra`ev/re`eb Save`/Sbe` mevu$al/ mevu$elet metugan/
tari/Try qafu'/qfu' 'afuy/ guf/ Se`ar/Se`ar Sa`ara/Sa`ar mecaH/micH gaba/ gabot `af`af/ risim ris/ leHi/leHy leHayayim pe/piy
Safa/Sft Sfatayim sanTer/ zaqan/zqan Safam/Sfam cavar/ `oref/`orp garon/gron gronE katef/ktap zroa`/zro` marpeq/ yad/
ciporen/ciporn cipornayim beTen/baTn gav/gab motnayim yerex/yarx yerexayim $oq/ qarsol/ 'aqev/`aqb bohen/bohan dam/dam $rir/
libot re'a/ re'ot kaved/ kilya/ kilyot qeva qEva/ me`i/me`iy nefe$/nafa$ ne$ama/ne$am ne$ima/ nizla qar maHala/ $i`ul/
ke'ev/ke'eb k'evim nazelet hiT`alfut Hisun/ zriqa/ trufa/ mirpa'a/mirpa' merpe'a/merpe' bEtHolim qupat- qupa/ rof'a rofa'im
ruqeaH/ruqH roqeaH/roqH bEtmirqaHat mirqaHat/mirqaH peca`/pca` dimum/ dimumim $ever/$bar Tipul/ bdiqa/ bdiqot herayon/hery
herayon yoledet leda/ mi$paHa/ 'aba 'em/ 'imahot ben/ bat/ bnot- 'aH/ saba/ savta/ neked/nexd nexda/ dod/ doda/ bendod batdoda
'aHyan/ 'aHyanit 'aHyanim Hatan/ kala/ Ham/ Hamot 'i$a/ gever/gbar gvarim yeladim yalda/ yeladot tinoq/ na`ar/ ne`arim
mevugar/ zqena yatom/yetom 'almana/ 'alman/ garu$/gru$ rawaq/rawaq Hatuna/ geru$in geru$im yomhuledet ben-zug zug/ mi$paHti/
Haver/Haber Haverim Haverot Haverut yadid/yedid yedida ra`/ $em/ kinuy/kinuy gil/ Hulca/ mixnas/ Simla/ Smalot Halifa/ HaCa'it
Haca'it/Haca'iy sveder/ svederim kapuCon ca`if/c`if kova`/ kova`im kfafot magaf/magaf gerev/garb taHtonim Haziya/ HaziyA
bEged-yam pijama/ Hagora/ Hagorot kis/ kisim kaftor/ kaftorim roxsan/ `aniva/ `anivot $a`on/$`on $ar$eret/ Taba`at/Taba`
Taba`ot `agil/ `agilim tiq/ tiqim 'arnaq/ 'arnaqim miTriya/ miTriyot mida/ cemer kutna bad/ 'ofna/ 'ofnati/ cawaron/ $arwul/
$arwulim $eme$/$im$ yareaH/yereH koxav/ `ananim me`unan/ me`unenet ge$em/ $lagim ruaH/ se`ara/s`ar sufa/ sufat braqim `arafel/
qe$et/qa$at qe$atot Hom/ qor/ qar/ qarir/qrir na`im/ne`im ne`ima laH/ yave$ taHazit/taHaziy Temperatura ma`ala/ `ona/
Horef/Horp stav/ qEci/ Horpi/ rega`/rga` rga`im daqa/ $niya/ $niyot $a`a/ reva` Haci yom/ $vu`ayim Hod$ayim Hod$i/ $ana/
$natayim $nati/ `aSor/ me'a/ 'aHaracohorayim 'aHar-hacohorayim `erev/`arab layla/ Hacot zriHa/ $qi`a/ zman/ zmani/ `atid/
`avar/ howe/ tamid 'etmol $il$om maHratayim muqdam/ me'uHar/ ta'arix/ yomuledet Hag/ Hup$a/ Hofe$/Hof$ sof$avua` Tiyul/
nesi`a/ Tisa/ Tus Tays/ dayelet/dayal dayal/dayal Sde- te`ufa/ Sde-te`ufa nemalim taHana/ rakevet/rakab 'oTobus/ 'oTobusim
monit/ moniyot mexonit/ 'ofnayim 'ofnoa`/'ofno` 'ofno`im masa'it/ masa'iyot 'oniya/ sira/ nehag/nehag nehagim nos`im karTis/
darkon/ 'a$ra/ wiza/ mexes/ gvul/ 'axsaniya/ Heder/ hazmana/ qabala/ mizwadot tarmil/ tarmilim mapa/ madrix/ tayarim tayarut
'atar/ muze'on/ gan/ Hof/ yam/ brexa/ 'i/'iy har/ ya`ar/ nahar/ 'agamim kvi$/ kvi$im reHov/ reHovot midraxa/ kikar/ comet/comt
cmatim pina/ pinot yamina Smola ya$ar ramzor/ ramzorim minhara/ minharot pqaq/ pqaqim Hanaya/ Hanayot Hanyon/ te'una/ maslul/
merHaq/ merHaqim mehirut/ bEt-sefer bate-sefer bEtsefer kita/ kitot $i`ur/ $i`urim $i`urEbayit more/ mora/ morot talmid/
talmida/ talmidim menahel/ menahelet hafsaqa/ hafsaqot maHberet/ maHbarot `eT/ `eTim `iparon/ `efronot maHaq/maHaq sargel/
yalquT/ gir/ mivHan/ mivHanim boHan/ boHanim ciyun/ ciyunim te`uda/ te`udot $e'ela/ t$uva/ targil/ targilim mila/ milon/
mi$paT/ 'ot/ Safa/Sap Sfat- `ivrit `ivri/ `ivrim carfatit germanit sfaradit rusit 'iTalqit sinit yapanit He$bon mada`/
'universiTa' sTudenT/ sTudenTim sTudenTit marce/marc marcim marca/ harca'a/harca' harca'ot qurs/ to'ar/ to'arim limud/ ktiva/
qri'a/ hatHala hamtana/ `avoda/ `oved/`obd `ovdim `ovedet `ovdot miSrad/ mif`al/ mif`alim mankal/ mankalit bos/ mazkira/
maSkoret/maSkor maSkorot saxar kesef/kasp $Tar/ $Tarot He$bonit/He$boniy banq/ banqim miqco`ot mehandes/ `orexdin `orexet
`orex/`orx `orxim `orxE-din sapar/sapar saparit Haqla'i/ $oTer/ $oTrim kaba'i/kaba' Hayelet Hayalim nagar/nagar
Ha$mala'i/Ha$mala' $ravrav/ moxrim moxeret qone/ qonim laqoHot soxen/ `itona'i/ `itona'it SaHqan/ SaHqanim SaHqanit zameret
cayar/cayar sofer/ sofrim meHaber/ yazam/yazam yazamim mumHe/ mumHim mumHit yo`ec/yo`c yo`acim yo`ecet $utaf/ Hevra/ Hanut/
$uq/ qanyon/ qanyonim super/ mexira/ mivca`/ hanaHa/ hanaHot meHir/ meHirim yeqara zol/ zola `odef qabala tor/ 'avTala muvTal/
mi$ra/ mi$rot ra'ayon/re'ayon re'ayonot pgi$a/ pgi$ot ye$iva/ ye$ivot SmeHa SmeHim `acuv/ `acuva ko`es/ko`as ko`eset ko`asim
`ayef/ `ayefa mefaHed/mefaHad mefaHadim mud'ag/ laHuc/leHuc me'u$ar/ me'u$eret me'uxzav/ me'uxzevet mit'ahev boded/ bodedet
`acbani/ `acbanit mexubad/ me$u`mam/ me$u`memet me`anyen/me`anyn me`anyenet me`anyenim nirga$/ nirge$et mufta`/ mufta`at
mevulbal/ mevulbelet ge'e/ ge'a ga'awa bay$an/ bay$anit bu$a/ paHad/ pHadim `ecev SimHa/ SmaHot 'ahava/ 'ahavot Sin'a qin'a
tiqwa/ tiqwot de'aga/ de'agot hafta`a/ hafta`ot hana'a/hana' ga`agua`/ga`agu` ga`agu`im `elbon/ `elbonot Hu$/ Hu$im rege$/rga$
rga$ot rig$i/ rig$it recono zxut/ 'emun sod/ sodot $eqer/$qar $qarim 'emet bdiHa/ bdiHot Hiyux/ Hiyuxim Halom/ mazal/mazal
Tov/ Tova/ ra`a gadol/ qTana qTanim yafe/yap yafim mexo`ar/ mexo`eret Hada$/ Hada$a Hada$im ya$an/ ye$ana ye$anim ca`ir/c`ir
ce`ira ce`irim gavoah/gboh namux/ nemuxa raze/raz raza razim $amen/$men $mena $menim Hazaq/ Hazaqa Hala$/ Hala$a kaved/kbed
kveda kvedim qal/ qala qalim mahir/ mehira mehirim 'iTi/ 'iTit Hamim qara neqiya neqiyim meluxlax/ meluxlexet male'/mle'
mele'a mele'im rEq/ rEqa ptuHa sagur/ sgura naxon/ nexona nexonim lo'naxon Haxam/ Haxama Tip$a neHmad/ neHmada neHmadim 'adiv/
'adiva 'adivim `a$ir/ `a$ira `aniya `aniyim barur/ brura brurim kHula 'adom/ yaroq/ caHov/cHub cHuba cHubim lavan/lban levanim
$Hora $Horim Hum/ Huma varod/wrud wruda 'afor/ 'afora sgula ktuma zahov/zhub 'arukim qacar/ qcara qcarim raHav/reHab reHava
car/ cara `ave/`ab daq/ raHoq/ reHoqa reHoqim qarov/qrob qrova qrovim $aqeT/$qeT $qeTa ro`e$/ meyuHad/ meyuHadim ragil/ regila
regilim $one/ 'aHer/ 'aHeret zehe/ zehim Ha$uv/ Ha$uva Ha$uvim me$one/ me$una me$unim muzar/ muzara macHiq/ macHiqa macHiqim
recini/ mesukan/ baTuaH/bTuH bTuHa muxan/ muxana `asuq/ `asuqa panuy/pnuy pnuya pnuyim Hof$i/ Hayav/Hayab Hayevet Hayavim
yaxol/ yexolim carix/ crixa crixim racuy/ mutar/ 'asur/ 'asura 'ef$ari/ bilti- savlani/ `aclan/ `aclanit Haruc/ nadiv/ nediva
'amic/ 'amica Halaq/Halaq raka raTuv/reTub reTuva mavriq/ mavriqa $avur/$bur $bura mequlqal/ mequlqelet mudpas/ yadani/
'oTomaTi/ Haya/ kelev/kalb kalba/ Hatul/ Hatula sus/ susim para/ parot $or/ $warim keves/kibS kvaSim kivSa/ `ez/ tarnegol/
tarnegolet/ tarnegolim Hazir/ Hazirim 'arnav/ 'arnavot 'arye/ nmerim dubim pil/ pilim qof/ jirafa/ zebra/ naHa$/ neHa$im cabim
taninim `axbar/ `axbarim yona/ yonim nemala/ zvuv/ zvuvim yatu$im dvora/ parpar/ parparim `ec/ peraH/pirH `ale/ `alim
`eSev/`iSb zera`/zar` zra`im $ora$im `anaf/ `anafim mem$ala/ mem$alot mem$alti/ ro'$-hamem$ala naSi'/nSi' Sar/ Sarat miSrad-
Huqa/ Huqati/ 'asefa/ bHira/ boHer/boHr boHarim qalpi/ hacba`a/ miflaga/ 'opozicya qo'alicya manhigim hanhaga/ mu`amadim
mo`amadut/ mediniyut/ mediniyut medina'i/ medina'it medini/ medinit medina/ le'om/ le'umim le'umi/ le'umiyut 'ezraH/ 'ezraHim
'ezraHi/ 'ezraHut mehager/ mehagrim hagira/ paliT/pliT pliTim $agrir/ $agrirut/ diplomaT/ masa/masa hafsaqat-'e$ heskem/
$alom/ milHama/ milHemet cava/cba' cava'/cba' cva'i/ Hayal qacin/qcin qcinim gdud/ HaTiva/ HaTivot HEl- hatqafa/ hatqafot
hagana/ haf hafcaca/ hafcacot pcaca/ Til/ Tilim roqeTa/ roqeTot neSeq ne$eq/ne$q rove/ rovim 'eqdaH/ 'eqdaHim Tanq/ Tanqim
mefaqed/ mefaqdim pquda/ pqudot 'oyev/ 'oyvim mexabel/mexabl mexablim Teror Terorist/TerorisT TerorisTim harug/ harugim pacua`
qorban/ qorbanot $avuy/$buy $vuyim HaTuf/ HaTufim macor/mcor kibu$/ hitnagdut/ hafgana/ mafgin/ mafginim $vita/ $vitot
mahapexa/ mahapexot mi$Tara/ mi$Tarti/ $oTer 'asir/ 'asirim kele'/kil' bEtsohar ma'asar/ ma`acar/ ma`acarim pe$a`/pi$`
po$ea`/po$` po$`im ganavim gneva/ gnevot $od/ roceaH/rocH Haqira/ Haqirot Hoqer/ Hoqrim Ha$ad/ Ha$adot Ha$ud/ Ha$udim `ed/
`edim `edut/ `eduyot $ofeT/ $ofTim $ofeTet bEtmi$paT bate-mi$paT 'i$um/ 'a$em/ 'a$ema 'a$emim `one$/ `ona$im qnas/ tvi`a/
tvi`ot nitba`/ `irur/ `irurim psaqdin psaq/ Herut/ Heruyot cadiq/ 'aflaya/ 'aflayot giz`anut kalkala/ kalkali/ kalkalan/
kalkalanim $uq bursa/ menaya/ menayot ha$qa`a/ ma$qia`/ma$qi` ma$qi`im rewaH/ hefsed/ hefsedim Hov/ halwa'a/ halwa'ot ribit/
taqciv/ taqcivim gera`on/ger`on `odef/ cmiHa/ mitun 'inflacya yicur/ yicu'/ yicu'an yevu'/ yevu'an yevu' mucar/ carxan/
carxanim crixa/ hecea`/hece` biqu$/ ta`aSiya/ ta`aSiyati/ ta`asuqa/ ta`arif/ ta`arifim meser/ saHar/ misHari/ soHer/ yazamut
`isqa/ `isqot `eseq/`esq `isqi/ Hoze/Hoz Hozim mixraz/ mixrazim nexes/niks nadlan binyan/ bniya/ ta$tit/ ta$tiyot 'energya/
Ha$mal/ nefT/ gaz/ solari/ solarit meHqar/ meHqari/ mad`an/ mad`anim mad`anit mada`i/ ma`abada/ nisuy/ te'orya/ giluy/ giluyim
taglit/ hamca'a/ hamca'ot mamci'/ mamci'im Texnologya/ Texnologi/ Texnologit maH$ev/ toxna/ toxnot re$et/ra$t masax/masax
mi$tame$/ mi$tam$im sisma/ sisma'ot netun/ meda` ma'agar/ hoda`a/ Telefon/ maclema/ maclemot sirTon/ sirTonim qovec/qovc
qvacim qod/ lawyan/ lawyanim Halalit/ Halalit Halal/ Halalim 'asTrona'uT/ 'asTrona'uTim yareaH yequm/ kadur-ha'arec kadur
koxavlexet galaqsya/ ma'dim ta'/ gen/ di'en'E Helbon/ Helbonim Haydaq/ nagif/ magefa/ magefot Hisunim nogdan/ nogdanim
taHalu'/ taHalu'im sarTan sukeret `icuv/ `icuvim Homer/Homr Homarim molequla/ 'aTom/ qrina/ gal/ galim teder/tadr Hi$uv/
Hi$uvim mi$wa'a/ mi$wa'ot mispar/ zugi/ sfira/ $eTaH/$iTH nefaH/nifH nfaHim mi$qal/ mi$qalot maHcit/ $li$/ $li$im reva`/rib`
rva`im `asirit/ memuca`/ memuca`at rov/ mi`uT/ mi`uTim sviva/ svivati/ svivatit zihum/ zihumim 'aqlim/ 'aqlimi/ hitHamemut
Hamama/ Hamamot 'aTmosfera qarHon/ qarHonim hacafa/ hacafot $iTafon/ $iTfonot bacoret/bacor re`idat- re`ida/ har-ga`a$
hitparcut/ hitparcuyot cunami 'ason/ 'asonot Srefa/ Srefot hacala/ hacalot Hiluc/ meHalec/ meHalcim nicol/ nicolim Tiv`i/ min/
ba`al-Hayim ba`alE-Hayim yoneq/ zoxel/zoxal zoxalim Toref/ Torfim cayad/cayad cayadim nixHad/ nixHadim hakHada mi$mar midbar/
midbarot `emeq/ `amaqim savana/ yaba$a/ 'oqyanos/ 'oqyanosim mifrac/ mEcar/ mecarim sela`/sal` 'even/'abn Hol/ Holot boc `afar
'adama/ 'adamot hisTori/ `atiq/ `atiqa `atiqim 'arxe'ologya 'arxe'olog/ 'arxe'ologim Hafira/ Hafirot mimca'/ mimca'im tqufa/
tqufot me'a `idan/ `idanim 'imperya/ 'imperyot qesar/qesar qesarim melex/malk mlaxim malka/ malkot mamlaxot mluxa/ mluxani/
'acil/ 'acilim `eved/`abd `avadim `avdut mered/mird mordim ki$uf/ max$efa/max$ef par`onim piramida/ qever/qibr qvura/ miqda$/
mivcar/ mivcarim Homa/ Homot migdal/ migdalim 'armon/ 'armonot Hurban/ Sarid/ Sridim masora/ masoret/ mora$a/mora$ dat/ dati/
datiyim 'emuna/ 'el/ 'ela/ 'elohi/ tfila/ tfilot bEtkneset bate-kneset knesiya/ misgad/ misgadim kohanim rabanim nazir/ nzirim
minzar/ minzarim nocri/ yehudi/ muslemi/ budhisT/ budhisTi/ budhizm tora navi'/nbi' nvi'im mal'ax/ mal'axim $eTan/$eTan $edim
$ed/ nes/ nisim mitos/ 'agada/ 'agadot sipur/ roman/ sefer $ir/ $ira me$orer/ me$orerim maHaze/maHaz maHazot maHazemer/
te'aTron/ te'aTronim sereT/sirT bamay/bama' bama'im bama/ bamot hacaga/ SaHqan qahal/ cofe/ sidra/ sidrot `aruc/ `arucim
$idur/ $idurim `iton/ katava/ katavot katav/katab katavim koteret/kotar kotarot ma'amar/ re'ayon tmuna/ ciyur/ pesel/pisl
psalim pasal/pasal ta`aruxa/ ta`aruxot galerya/ zemer/ lahaqa/ 'albom/ 'albomim qoncerT/ tizmoret/ kli kinor/ kinorot giTara/
giTarot psanTer/ tof/tup tupim Halil/ riqud/ riqudim raqdan/ raqdanit mangina/ manginot qecev/ qol/ calil/ clilim sporTa'i/
sporTa'im miSHaq/ qvuca/ 'imun/ 'imunim me'amen/me'amn me'amnim sHiya rica/ ricot taHarut/ taHaruyot 'alifut/ 'alifuyot 'aluf/
'alufa 'alufim gavia`/gbi` medalya/ medalyot 'olimpyada/ 'icTadyon/ 'icTadyonim migra$/ migra$im $a`ar/$a`ar $ofeT biqur/
niqud/ hefsed tequ 'ohed/ $i/$iy Si/Siy Si'im mocar ba`aya/ pitron/ pitronot siba/ toca'a/ ha$pa`a/ sikun/ sakana/ 'iyum/
'iyumim ma$ber/ ma$berim qo$i/ q$ayim- maTara/ ya`ad/ye`ad ye`adim toxnit/ tixnun/ mivca` maHlaqa/ maHlaqot Heleq/Helq maHacit
qeTa`/ sug/ min cura/ dfus/ dfusim gorem/ macav/macab ma`amad/ ma`amadot mu`amad davar/ `inyan/ nequda/ HiluqE- Hiluq/ Hiluqim
ma`arexet/ ma`arxot tahalix/ $iTa/ 'ofen/'opn derex klal/ klalim klali/ praTi/ praT/ praTim dugma/ musag/ ra`ayon/ra`yon
maH$ava/ maH$avot de`a/ da`at Hoxma hevdel/ hevdelim dimyon/ $inuy/ $ipur/ $ipurim hitpatHut/ hitpatHuyot piTuHim gidul/
gidulim `aliya/ `aliyot yerida/ yeridot 'ibud/ siyum/ siyumim sof/ 'emca`/ ma$ma`ut/ ma$ma`uti/ corex/corx yexolet/yexol
yexolot ki$aron/ki$ron ki$ronot ki$lonot haclaHa/ haclaHot ma'amac/ ma'amacim pe`ula/ tguva/ ye`uc haca`a/ haHlaTa/ haHlaTot
hafrada hoxaHa/ re'aya/ `uvda/ qe$er/qi$r yaHas/ $ituf/ $itufim $utafut/ hesder/ hesderim $lav/ darga/ dargot rama/ 'exut/
'Exut/ 'Exuti/ kamut/ govah/gobh gvahim 'oraxim `omeq/`omq godel/godl gdalim mehirut merkaz/ merkazi/ qcavot cad/cid ma`la
maTa pnim tox lifnE maqom/ meqomi/ 'ezor/ SeTaH $eTaH maHoz/mHoz meHozot `ir/ birat- kfar/ kafri/ `ironi/ `ironit `iriya/
`iriyot to$av/to$ab 'uklusiya/ 'uklusiyot 'uklusiyat 'uxlusiya/ 'uxlusiyot 'uxlusiyat cafon/cpon cfoni/ darom/drom dromi/
mizraH/ mizraHi/ ma`arav/ ma`aravi/ merkaz-ha`ir ri$mi/ ciburi/ cibur/ `olami/ bEnle'umi/ Hevrati/ tarbuti/ tarbut/ miqco`i/
yesodi/ yesod/ `iqari/ moderni/ masorti/ mequbal/ mequbelet nafoc/ nefoca nefocim nadir/ nedira nedirim ragil yaHid/ yeHida/
yeHidi/ me$utaf/ me$utefet nosaf/ nosefet nosafim qodem/ qodmim ba'/ba' ba'im haba' haba'a haba'im 'aHaron/ 'aHarona rI'$on/
noxeHi/ noxeHit `atidi/ `atidit qavua`/qbu` qvu`a qvu`im zmani muHlaT/ muHleTet meduyaq/ meduyeqet meforaT/ meforeTet murkav/
murkevet murkavim pa$uT/ p$uTa p$uTim ye`il/ ye`ila ye`ilim yaciv/ yecivim `acum/ `anaq/ `anaqi/ ze`ir/ za`ir/z`ir muclaH/
muclaHat ka$ir/ke$ir mat'ima mesuyam/ mesuyemet mesuyamim me`orav/me`orab me`orevet me`oravim qa$ur/ q$ura q$urim tluya tluyim
yadua`/ydu` yedu`im mefursam/ mefursemet mefursamim mequbal muqdam mugbal/ mugbelet merage$/merag$ merag$im mar$im/mar$im
mar$ima zar/ zara zarim madhim/ madhima dome/ ze ha me'od Haser/ Hasera Haserim vada'i/ vada'it wada'i/ wada'it 'ulay Haluq/
HaluqE- mitqan/ mitqanim metaqen/ pri$a/ pri$at husaT/ mil'E- talul/ tlulim ca`ad/c`ad 'agadat- mi$TaH/ mi$TaHim nesi'ut
mo`aca/ mo`ecet- hacla hacala hiwacrut mixsa/ gmar/ hacafa mivHar/ yequm yacran/ yacranim yacranit tidluq heq$er/ heq$erim
hitmodedut hitqarvut hitnagSut hitnag$ut/ ta'umim te'um/ te'umim hesber/ hesberim te'ur/ te'urim mimad/ mimadim memadim
perec/pirc $ofex/$ofk `aseret meSima/ meSimot ta$lum/ ta$lumim ha$gaHa hanHaya/ hora'a/ hora'ot taqana/ taqanot nohal/ mixtav/
mixtavim Havila/ Havilot ma`aTafa/ bul/ bulim $iHa/ SiHa/ ne'um/ diyun/ diyunim wikuaH/wikuH wikuHim tmixa hitnacalut
hitnaclut `ezra hagana $mira/ $omer/ $omrim 'avTaHa biTHoni/ biTHonit bEnayim lema$al m$al ma$al/me$al mufaq/ limudav heqer
'eruaH/'eruH 'eruHim hem$ex/hem$ex 'arci/'arc 'arcit biqur bitan/bitan bitanim ne`acim/ masa/ me`uyanim me`uyan/ tfisa/
te'orya simla/ siman/ $Hiqa/ mafti`a mafti`a/mafti` mafti`im miftan/ Siqul/ Siqulim $oner/ sHiya/ $ibu$/ $ibu$im `inuy/
`inuyim dirug/ sikum/ sikumim hal'a qarqa`it sqira/ sqirot rakav/ qurban/ qaqa'o qilo qniya/ qanyoning qanyon qat qnas kaqTus/
qonwencyonali/ qubiya/ qubiyot qorona `uvar/`ubar `ubarim qomuna/ qomunizm qomunisT/ qomunisTi/ qoloniya/ qolonyali/
qolonyalizm qolonel/ qoncepT/ qoncepcya/ qonfliqT/ qlasi/ qlini/ qla`/ qliniqa/ qriTi/ qarTon/ qaTasTrofa/ qaTasTrofi/
qadmoni/ qadmon/ qadencya/ qidmi/ qodqod/ qoder/qodr cvat/cbat cvi cumcam/ cimcum/ cimcumim ciTuT/ ciTuTim ce'eca/ ce'eca'im
cela`/cal` cla`ot cinoq cinor/ ciwuy/ ca`aqa/ ca`aqot cmartmoret ceruf/ cerufim cfoni cfonit cfifut/ cmidim cilum/ calaHat
ca`acu`a/ ca`acu`im cimHi/ p`uTon/ p`uTot par`oni/ priqa/ par$anut/ par$an/ par$anim panel/ pinkas/ pinqas/ pinqasim pan/
poHet/poHt poHtim pilug/ pliTa/ pir`on/pir`on pir`onot pirsum/ pirsumim pirsomet/pirsom pirsomot pereg paqid/ pqidim pqi`a
piTriya/ paTenT/ paTenTim porTugali/ porTugezi/ pilpelet pu`al polHan/ polHanim pinuy/ pinuyim pilosofi/ pilosofya/ pilosof/
piziqa/ pizi/ pizur/ pazran/ pazrani/ pzura/ parua`/pru` pru`im pe`il/ pe`ilut/ par$ani/ pasTa pasiwi/ parlamenT/
parlamenTari/ parTizan/ `aremot `acmi/ `ax$awi/ `ax$awit `aqifa/ `iquv/ `iquvim `iquf/ `aqara/ `aqarut `adif/ `adifa `adifim
`adifut/ `adifuyot `agina/ `ogen/`ogn `avaryan/ `avaryanim `iyun/ `iyuni/ `igul/ `igulim `agol/`agul `agula `agulim `agala/
`agalot `eruv/ `irbuv/ `irbuvya `eravon/`ervon `ervonot `arev/`arev `ar`ur/ `arixa/ `iraqi/ `iraqit `a$an/`e$an `i$un/ `isuq/
`isuqim `ivud/ `afifon/ `afifonim `iTuf/ `aTifa/ `aTifot `olal/ `olalim `alila/ `alilot `atuda/ `amuda/ `amudot `amud/ `amudim
`amuta/ `amutot `amid/ `amida/ `amla/ `amlot `imut/ `imutim `amit/ `oni sirena/ sqoTi/ sqoTim sapir/sapir selulari/ selular
sinxroni/ sinxronizacya sTandarTi/ sTandarT/ sTandarTim siy`a/ siy`ot sovel/sovl sovlim sipun/ sipuq/ safeq/sfeq sfeqot se`if/
se`ifim sirup/ siruv/ sarvan/ se`uda/ se`udot sinun/ sinTeTi/ sipuH/ sHora/ sHorot sixsux/ sixsuxim sgira/ sgan/ sganit
signon/ signonot sgula/ sgulot segel samxut/ samxuyot samal/ semel/sml smalim simli/ simliyut simfonya/ simfoni/ silon/
silonim sal/ salim sam/ sadna/ sadna'ot sdaq/ seder/sidr sdarim sidur/ sidurim siduri/ sifra/ sfarot sifron/ saTira/ saTiri/
siTu'acya/ sasgoni/ sasgoniyut slang sriTa/ sriTot sriqa/ sriqot soreq/sorq sorqim sTiya/ sTiyot sTira/ snif/ snifim seren/srn
ne$if/ ne$ifim nTiya/ neTiya/ neTiyot nofe$/ nof$im nof/ neyron/ neyroni/ nimus/ nim/ nimim niqayon/niqyon naqi nituq/ netiv/
netivim naxe/nex nexim nagid/ negidim nagi$/ negi$im ngi`a negi`a/ negi`ot nagar nigud/ nigudim nedava/ nedavot nediv nidon/
nedonim noheg/nohg nohag/ nihul/ nihuli/ niwut/ niwuT/ neziq/ neziqin nezeq/nizq nezilut nozli/ naHut/ neHita/ neHitot neHitut
naHal/ neHalim ne'eman/ ne'emanut na'or/ ne'orut nusaH/ nusHa'ot nisyoni/ niSu'E nosTalgya nogedet neged nagan/nagan naganim
negina/ noged/nogd nogdim necaH/nicH necigut/ nacig/ neciga nqama/ neqama/ neqev/niqb nqavim naqiq/ neqiqim nar narqoTi/
normali/ normalit norma/ normot norwegi/ min`al/ min`alot ma`arax/ ma`araxim ma`araxa/ meToda/ meTodot mut'am/ mat'im
metaH/metH matxon/ matxonim maTemaTi/ maTemaTiqay/ maTemaTiqa'i/ mitos metun/ metinut mtinut meta matana/ matanot
meta'er/meta'r meto'ar/ mitwe/mitw mitwim mitqafa/ me$ix mi$xan/ mi$kan/ mi$ma`at mi$meret/mi$mar mi$marot mi$mi$im ma$pi`an/
ma$xanta/ ma$xanta'ot maSa'it/maSa'iy maSa'iyot mu$lam/ mo$ava/ mo$avot mo$av/ mo$avim mi$te/mi$t mi$tatef/mi$tatf mi$tatfim
mi$Tar/ mi$Tarim mi$tane/mi$tan mi$tanim me$uman/ me$um ma$pil/ ma$qif/ ma$qifim mi$enit mi$ni/ me$uHrar/ me$ulav/ me$ula$/
me$ula$im mi$laHat/mi$laH mi$laHot mi$loaH/mi$loH mi$loHim merHac/ meroc/ mirvaH/ mirvaHim mirwaH/ marcpan mir$am/ mir$amim
markiv/ markivim marpe' marina/ meruba`/ meruba`im meruHaq/ meruHaqim meruce/meruc meragel/meragl meraglim merkava/ merkavot
mirdaf/ mirdafim margoa` maqbil/ maqbilim maqdim/ miqdam/ maqhela/ maqhelot miqum/ miqumim meqori/ miqra'/ miqra'i/miqra'
maqel/maql maqlot miqledet/miqlad miqlaT/ miqlaTim maqsim/ maqsimum maqsimali/ minimum minimali/ miqsam/ miqcat mequ$aT/
mequpal/ mequpelet mequpalim miqri/ miqrit miqrofon/ miqrosqop/ miqrosqopi/ miqrogal muqda$/ meqif/ maqif/maqif maqifa macav
macavot maceva/macev macevot maca`/maca` maca`im macuy/macuy miqco`an/ miqco`anim mecuda/ mecudot mecuyan/ mecuyenet mecuyanim
macpen/macpan macpun/ macpuni/ macneaH/macnH mucaq/ mecuqa/ mecuqot micrax/ micraxim mecumcam/ mecumcemet mucaf/ mucefet
miclol/ micwa/ micwot mucpan mucdaq/ mucdeqet maf'ya/ mafya/ mifne/mifn mifqad/ mefu'ar/ mefu'eret mefu'arim mefutaH/mefutH
mefutaHat mefutaHim mefuzar/ mefuzeret mefuzarim mapuaH/mapuH mapuHit mapolet/mapol mapolot mofa`/ moftim mufrad/ mufredet
mufradim mif`al mifga$/ mefaqHim mefuqpaq/ mefuqpeqet miflacot mufla'/ mufla'a mufla'im miflas/ miflasim masor masorti mesirut
mesira/ mesirot masur/mesur mesura mesurim misron/ misronim mispara/ misparot misparayim mispari/ masnen/ masnenim masqana/
masqanot misken/misken miskena miskenut muskam/ muskemet muskamim musmax/ musmexet musmaxim mesugal/ mesugelet mesugalim
misdar/ misderon/misdaron misderonot mosad/ mosadot mosax/ mosaxim musar/ musari/ musariyut misaviv masig/masig masigim
masexa/ masexot mesiba/ mesibot nesiba/ mosaf/ masovi/ masivi/ maslul ma`agal/ ma`agalim ma`agan/ ma`aganim ma`on/me`on
me`onot ma`ame ma`amas/ ma`amasim mi`uT ma`aTe/ma`aT ma`aTim ma`aTefet/ma`aTaf ma`aTafot ma`ale/ma`al ma`alit ma`aliyot
ma`aravon/ me`arbolet/me`arbol me`urbav/ me`ur`ar/ me`ara/ me`arot ma`aric/ ma`arica ma`aricim ma`ase/ma`aS ma`aSi/
ma`oz/ma`uz ma`uzim ma`avar/ ma`avar ma`aboret/ma`abor ma`aborot ma`acor/ ma`anaq/ ma`anaqim ma`ane/ma`an ma`arxon/ ma`arxoni/
mizug/ mizugim muzman/ muzmenet muzmanim mazkeret/mazkar mazkarot mezuman/ mezumanim mizraqa/ mizraqot mazreq/mazraq mazreqim
mizraHan/ mezuza/ mezuzot mizbala/ mizbalot mizbeaH/mizbH mizbeHot maHbeT/maHbaT meHabel/meHabl meHablim maHol/meHol meHolot
muHlaT meHubar/ meHuberet meHubarim meHuyav/ meHuyevet meHuyavim muHaS/ muHaSit muHaSi/ meHuspas/ meHuspeset meHuspasim
maHazor/ maHazorim maHazori/ maHazoriyut maHna'ut miHna'ut maHteret/maHtar maHtarot maHlif/ maHlifim maHliqayim
maHloqet/maHloq maHloqot maHmir/ maHmira maHsan/ maHsom/ maHsomim maHsor/ maHcava/ maHcavot maHrid/ maHrida maHriv/ maH$ev
meHoqeq/meHoqq meHoqeqim miHya maHziq/ maHziqim maHzir/ mixlol/ mixlala/ mixlalot mixlelet- max$ir/ max$irim mix$ol/ mix$olim
mixtav mixse/mixs mixsim mexuse/mexus mexusim muxraH/ muxraHat muxraHim mukar/ mukeret mukarim moxer mexiron/ mixre/mixr
mixrot mexaniqa mexani/ mexune/mexun mexunim mexona makolet/makol maka/ makot makar/ makarim makat- makir/makir mukar mak$ela/
mo`adon/ mo`adonim mo`adim mo`ed- mu`adaf/ mu`edefet mu`adafim mo`il/ mo`ila mo`ilim mo`ilut mu`amada mu`asaq/ mu`aqa/ mu`aqot
mu`ar/ mu`eret mu`af/ mora'/ more- moxiaH/moxiH moxiHim moniTin monarx/ monarxya/ monarxi/ monoTe'isTi/ mone/mon monim munaH/
moce'/moc' moc'im moca'/ moca'im moqed/ moq$im mored moral/ mutan/ mutenet mutanim mutarot moTiv/ moTivim moTivacya/ moTori/
moTor/ moToriqa molequlari/ modernizm modernizacya model/ muda`ut/ muda`/ muda`at muda`im modi`ini/ modia`/modi` mudag$/
mudge$et mudpas miyumanut/ meyuman/ meyumenet meyumanim meyusad/ meyucar/ meyuceret meyucarim meyuHas/ meyuHeset meyuHasim
meyutar/ meyuteret meyutarim meyulad/ meyo'a$/ meyuba'/ meyuba'im miyadi/ miyadit miyad mEna- miyun/ mEcag/ mEcagim mEcar
mEqum/ mETav mETavi/ mETavit minut mini/ minus minuy/ minuyim minun/ minunim mela'xa/ mela'xot mela'xuti/ maluaH mlay/ melay/
malarya miluli/ milulit milicya/ miliTarisTi/ miluy/ miluyim milu'im milwe/milw milwot malwe/malw melawe/melaw melawim malHin/
malHinim melica/ melicot mamlic/ mumlac/ mumlecet mumlacim milat- milHemet- malqodet/malqod malqodot malqoaH/malqoH mimun/
mimu$/ mim$al/ mim$alim mam$ix mam$ixim mumiya/ mumiyot memuzag/ memuzeget memugan/ memugenet memula'/ memula'im memuqam/
memuqamim mamTera/ mamTerot mimca' mimkar/ mimsad/ mimraH/ mim$aq/ mim$aqim menuse/menus menusim menucal/ menucaH/ menutaq/
menuteqet menutaqim menuHa/ menuHot manHe/manH manHa manHim manof/manof meno`im meni`a/ menia`/meni` minhal/ minhali/ minhag/
minhagim manhigut manipulacya/ minsara/ mana/ menat- manga manganon/ manganonim mangal/ mangalim mandaT/ mandaTim
me'awrer/me'awrr ma'avaq/ ma'avaqim ma'arav/ ma'aravim me'ora`/ me'ora`ot me'urgan/ me'urgenet me'urganim ma'or/me'or me'orot
me'orot- ma'axal/ me'uya$/ me'uye$et me'uya$im me'uyar/ me'uyeret me'umac/ me'umecet me'uHar me'uHad/ me'uHedet me'uHadim
me'oras/ ma'afiya/ ma'afiyot ma'afe/ma'af ma'afim me'afyen/me'afyn me'afyenim ma'azan/ ma'azanim ma'azin/ ma'azinim
me'asef/me'asf ma'amin/ ma'aminim ma'araz/ me'argen/me'argn me'argenim me'arHim me'areaH- mahalax/ mahalaxim mahut/ mahuti/
mahutit mehuma/ mahpax/ mahpaxim mehir mehirut- mahadura/ mahadurot mehudar/ mehuderet mehudarim mehandes civilizacya/ tfiSa/
`avEra/`avEr `avErot moda`a/ mExal/mExal mExalit/ hitHa$vut tnuva/ hitpaclut hitxatvut hitHayvut/ tliya/ talut/ toxen/toxn
txanim tadmit/tadmiy hitbonenut hi$tamrut hi$tatfut hi$talTut hi$tadlut $efel/$ifl ha$wa'a/ ha$we'at- har$a'a/ harpatqa/
harpatqan/ harpatqani/ harpatqanut reforma/ renesans rogez qeleT qlaTim qorsa/ ciwuyim hafraya/ hafrada/ hafaxa/ hafsaqa
pilipini/ fe'udali/ hafHata/ postEr porTugali po'ema/ fo'ema/ po'emot pa'er `eravon histaklut hasa`a/ sensacyoni/ smarTfon/
smarTfonim soher/sohr soharim suri/ ne$iqa/ ne$iqot neka/nek ne`ila/ ne`ilot nehedar/ nordi/ ni$a/ negidut matematiqa
metawex/metaww metawxim mi$taqef me$eq/ma$q me$aqim mi$kan maSa/maSa' marcefet/marcaf marcafot miqra'i mequdad/ mequdedet
macliaH/macliH macliHa mecumcam mapuaH ma`aric mispur/ manHe malezi/ maldivi/ mexufaf/ mexufefet mexahen/mexahn miluli miyadi
meTropoliTani/ me'uyan/ meTe'orologi/ meTe'orolog/ maHliq/ meHayev/meHayv meHoqeq meHuspas maHol maHbeT mezugag/ muclav/
mufrad monoTe'isTit mo`amad/ meduka/meduk meduka'im mevuqa$/ mevuqe$et mevohal/ mevohelet me'atger/me'atgr me'atgerim ma'or
me'uya$ liberali/ liberalit liberal/ liberalim halwaya/ halwayot logi/ logisTi/ logisTiqa legalizacya hal'ama/ keter/kitr
ktarim haxra`a/ haxra`ot kirkara/kirkar hexreHi/hexreHiy hexreHit hexreaH/hexreH karux/krux kruxa kruxim kituv/ ki$ur/ ki$urim
hituk/ hESeg/hESeg hyerarxi/ hyerarxya/ yeriya/yeriy yeriyot yeru$a/yeru$ yeru$ot hisTorion/ hisTorionim hindi/ hExal/hExal
hExalim yi$uv/ yi$uvim yom-yom yomyom yomyomi/ yewanit yewanim higayon/higyon yewanut $qi`a Tenor/ Tiron/ Tironim Tira/ Tirot
TibeTi/ hoqey qrisa/ $eqet $eqer/$iqr herayonot hora'a hitra'ut hitra'uyot hitra'a/ hitra'ot hitnayadut hitnayaduyot haqra'a/
haqra'ot hungari/ hakara/ hakarot hEter/hEter hiSardut hi$ardut hindi hikerut hikeruyot hodu'i/ hori/ hormon/ hormonim
holandi/ holandit hadura/ hadur/hadur hadurim da$en/da$n d$anim darwi$/ dli/ dlayim hedef/hidp dHifa/ dHifot disq/ disqim
diqa'on/dik'on dika'on/dik'on diqTaTor/ diqTaTura/ dHiya/ dHiyot duqa/ dominiqani/ hadadi/ hadadit hadadiyut dege$/ dege$
dvuqa ga$u$it/ga$u$iy ga$u$iyot grira/ higayon goTi/ govel/govl govlim ge'ologi/ ge'ologya ge'olog/ judo btuli/ btula/ btulot
betula/ berez/birz brazim bronza baqa$a/ baqa$ot beqa`/beq` baqTerya/ baqTeryot baqTeryali/ belgi/ belgit bizanTi/ bizanTit
havTaHa/ havTaHot bumerang/ bumerangim boTani/ boTaniqa bahir/behir behira behirim bagrut/ bagruyot bavli/ bavlim 'atleT/
'atleTim 'atleTit 'atleTiqa 'arqTi/ 'armeni/ 'arami/ 'arxiTeqTura 'arxiTeqT/ 'arxiTeqTim 'arxiTeqToni/ 'eruaH 'aqTivizm
'aqTivisT/ 'aqTivisTim 'eqologi/ 'eqologya 'eqosisTema 'aquTi/ 'eqwadori/ 'aca/ 'acot 'efes/'afs 'afsi/ 'afgani/ 'afganit
'asyati/ 'asiyati/ 'asTraTegi/ 'asTraTegya/ 'asTronom/ 'asTronomya 'asTronomi/ 'esToni/ 'amatla/ 'elohut/ 'eropi/ 'Eropi/
'Eropim 'irani/ 'iranit 'islandi/ 'islami/ 'islamit 'Ensofi/ 'indiqacya/ 'indiyani/ 'indyani/ 'indyanim 'indiwidu'ali/
'indiwidu'al/ 'imperyalizm 'imperyali/ 'imperyalisTi/ 'aTmosferi/ 'iTi 'aHiza/ 'ezor 'osTrali/ 'osTralit 'osTri/ 'osTrit
'iwrur/ 'awiri/ 'awirit 'awira/ 'awirat 'agudat- 'aguda/ 'admiral/ 'admiralim 'agam draqoni/ drasTi/ drasTit dramaTi/ dramaTit
drama/ dramot deqoraTivi/ de`ixa/ dim`a/dim` dma`ot delta/ dolfin/ dolfinim dalpeq/dalpaq delpeq/delpeq delpeqim dalpaqim
duxan/ duxanim dimut/ dimuyot dayag/dayag dayagim dyo dofen/dofn dfanot dunam/ dunamim degem/dagm dgamim dagan/dgan dganim
degel/digl dgalim dgima/ dgimot dvar- dvarav deveq/dibq daviq/dviq dviqa dviqim gulgolot ganan/ganan gananut gmi$/ gmi$ut
gami$/gmi$ gmi$a gmi$im galil/glil glilim globali/ globalit globalizacya galgal/ galgalim galgilit/galgiliy galgiliyot giruy/
giruyim gina ginun/ gibor/ giborim gibora gibuy/ gizbar/ gizbarim gu$/ gu$im gorem gofrit gufa/ gufot gada/ gdot- gadot gozal/
gozalim ge'otermi/ tfuca/ tfucot tamlug/ tamlugim $riruti/ $ipua`/$ipu` $ipu`im $Hitut $oreS racif/recif recifim ri$um/ riHuq/
berzenT baromeTri/ barbari/ qera`/qr` qra`im baq`a/ biq`a/ biq`at- qlid/ qlidim qonsulya/ qonsul/ qonsulim cipa/ prisa/
praTiyut psanTer pinqas fizyologi/ `idud/ `eder/`edr `adarim `adifut simla siTu'acya nisuH niv/ nivim banuy/bnuy bnuya bnuyim
maql macget/macag macagot meforaS/ meforaS- mefora$/ mefore$et ma`on ma`agan minun maTa`/maTa` maTa`im meTu$Ta$/ musax/
musaxim modern mehupax/ medida/ medidot migzar/ migzarim liTra/ liTrot kenes/kins knasim koxavut konenut/ bicua` bicua`/bicu`
bicu`im binari/ binariyot bay$anut biT/ biTim bizon/ bizonim biyologya biyolog/ biyologi/ biyologit bidur/ bigud/ yevul/
yevulim beTiHuti/ beTiHut Topografya/ TraqTor/ TraqTorim Hatima/ Hatimot Hazara/ Hazarot boTani hitmaHut hitmaHuyot hatmada
hitkansut/ ha$qafa/ ha$qafot haSkala heqdem hafixa/ hafixot hemisfera/ hizdahut hovala hizdamnut/ hizaxrut 'eTiqa 'aqademya/
'aqademi/ 'aqademit 'Evar/'Ebar 'Ebarim 'EvrE 'arica/'ariz 'ariza/ 'arizot 'a$laya/ 'a$layot 'e$kol/ 'e$kolot 'eqsponencyali/
'eqsTaTi/ 'efeqTivi/ 'efeqTiviyut 'efeqT/ 'efo' 'eskimo'i/ 'espreso 'asla/ 'antropologya 'antropologi/ 'antropolog/ 'energeTi/
'energeTit 'animacya/ 'anTarqTi/ 'anoxi/ 'anoxiyut 'andarTa/ 'andarTat- 'amir/ 'amin/ 'aminim 'aminut/ 'amid/ 'amidim
'alergya/ 'alergi/ 'aluma/ 'alumot 'olimpi/ 'olimpyada 'ixpati/ 'ixpatit 'ixpatiyut 'inTeraqTivi/ 'inTu'icya/ 'inTu'iTivi/
'indonezi/ 'Ema/'Em 'impulsivi/ 'impulsiviyut 'imut/ 'imutim 'imuc/ 'imucim 'iyur/ 'iyurim 'ide'ali/ 'ide'al/ 'ide'alim
'ide'alizm 'ide'ologya/ 'ide'ologi/ 'igeret/'igar 'igrot 'iHsun/ 'aHuz/ 'aHuzim 'aHuzE 'aHadim 'aHadot 'uranyum 'organi/
'organit 'organizm/ 'organizmim 'urbani/ 'urbanit 'oqyani/ 'universali/ 'universiTa'i/ 'ulTimaTivi/ 'uxlosin 'uxlusin
'oTonomya 'oTonomi/ 'awiron/ 'awironim 'adrixal/ 'adrixalim 'adrixalut 'adi$/ 'adi$ut 'adir/ 'adira 'agresivi/ 'agresiviyut
'egrof/ 'igruf/ 'egrofim 'agaf/ 'agafim 'agnosTi/ tamrur/ tamrurim Tqasim Teqes/Tiqs TeqsT/ TeqsTim Tapil/ Tapilim Tiftuf/
Tipa/ Tipot Tifus/ Tipus/ Tipusi/ Tipusit Travma/ Tra'uma/ Tra'umaTi/ Taqsi/ TaqTiqa/ TaqTi/ Tivul/ Tevila/ Tvila/ twaH/twaH
twaHim Tevi`a/ Tuv/ TableT/ Tvi`a/ Tvi`ot Hatima Hatuxa/ Hatixa/ Hatixot Ha$uf/ Ha$ufa Ha$ifa/ Ha$ifot HereS Hariga/ Harig/
Harigim Haric/ Haricim Hec/Hic Hicim Haciya/ Haciyat Hasin/ Hasinim Hasinut Hamud/ Hamuda Hamudim Hamdan/ Hilazon/Hilzon
Hilzonot Halqlaq/ Halufa/ Halufot Halufi/ Hiluf/ Hilufim Halul/ Haluda Haxira/ Hiquy/ Hiquyim Hipus/ Hipusim Hisaron/Hesron
Hisronot Hisul/ Hinani/ Hinanit Hinam Hinami/ Hay$an/ Hay$anim Hiyuv/ Hiyuvi/ Hiyuvit HaTifa/ HaTifot Hizayon/Hezyon Hizyonot
Ho$e$/Ho$$ Ho$e$et Hurba/ Horvot Huqi/ Huqiyut Hovev/Hovv Hovevim Hovevan/ Hova/ Hulda/ Huldot zarHan zanuaH/znuH znuHa zxut
zehut/ zehuyot zihuy/ zihuyim zehe ziyuf/ ziyufim zawit/zawiy zawiyot zevel ziqa/ ziqat- zikaron ziqna/ zahir/ zehira zohar
zira/ zirat- ziruz/ zariz/zriz zrizut zrima/ zerem/zirm zramim zro`a za`am za`zua`/za`zu` za`zu`im truma/ trumot tarbut trufa
tirgum/ tirgumim tardema tornut taxlit/taxliy taxliti/ taxSit/taxSiy tax$iT/ tax$iTim tixon/ tixonim tixoni/ tixonit tiqwa
tiqra/ tiqrot taqin/ taqina toqef/toqp toqpan/ toqpanut toqpani/ toqpanit tqifa/ tqifot tqina/ tecuga/ tecugot tecugat
tacpiyot tofa`a/ Tfasim tipul tasriT/ tasriTim tasmin/ tnuxa/ tnuxot tna'i/ tna'E- tnu`a/ tnufa/ tenufa/ tanaxi/ tmura/ tmurot
tamhil/ tmixa/ tomex/tomx tomxim tomexet tamim/tmim tmima tmimim tluna/ tlunot tliyon/ talmud/ talmudi/ tilbo$et/tilbo$
tilbo$ot tawit/tawiy tawiyot toxen totaH/totH totaHim toldot tole`et/tola` tola`im to`elet/to`al to`alot toran/ toranut
torem/torm tormim toran tora$a/ tora$ti/ 'atom/ 'aTomi/ 'afluliyut 'afluli/ 'aHra'i/ 'arixut 'axzari/ 'axzava/ 'axzavot 'ixut/
'ixuti/ 'igud/ 'igudim 'iHud/ 'iHudim 'ilem/'ilm 'irua`/'eru` 'irgun/ 'irguni/ 'i$ur/ 'i$urim 'i$iyut/ 'i$i/ 'i$it 'itur/
'itut/ 'itutim 'izun/ 'ofi/'ofy 'ofyani/ 'ofnati 'omec 'oman/ 'omanim 'omanuti/ 'ocar/ 'ocarot 'ones 'onim 'umlal/ 'umlala
'uma/ 'uman/ 'umanut 'ulam/ 'ulamot 'erec/'arc 'arcot- 'adamdam/ 'ax$av 'emuna 'emca`i/ 'emca`ut- 'efer 'epos 'elita/ 'eliTa/
'eliTot 'ed/ 'edim 'elil/ 'elilim 'elili/ 'eyva 'evel 'evyon/ 'evyonim 'eTi/ 'emunim 'isur/ 'isurim 'iTiyut `adin/ `adina
`adinut `atira/ `arvut/ `arava/ `aravot `aluv/ `aluva `amum/ `amuma `ani `oqec/`uqc `uqcim `or/ `orot `ocma/ `ocmati/ `ocmatit
`ocmat- `oref `orpi/ `orqi/ `oqef `omes `ol/ `ole/`ol `olim `olam/ `olamit `ezer `ezrat- `erex/`ark `araxim `erki/ `eruc/
`erucim `ercat- `eqron/`eqrn `eqroni/ `eqronit `eder `eda/ `edot `et/ `itot `elyon/ `elyona `elyonim `elyonot `iweret `iwut/
`iwutim `idan `inuy `iqe$/`iq$ `iqarim `iqari `ila/ `ilot `ilit/ `inyani/ `inyanit `isqit `iyun `ayefut `aSiya/ `aSor `agum/
`agmumi/ `aguma `agur/ `agurim `alum/ `aluma `alumim `aliz/ `aliza `alizut `aqev `aqvot- `aqum/ `aquma `aqumim `iqvi/ `iqvit
`aravi/ `araviya `aracat- `arum/ `aruma `arumim `ariri/ `arisa/ `arisot `aric/ `aricim `aricut `asis/ `asisi/ `asuq `acab/
`acabi/ `acbanut `acumot `aceret/`acar `acarot `ace `acimut `acir/ `acirim `af/ `acel/`acl `aclut `avon/ `avonot `avur
`adkani/ `adkanit `adkaniyim `idkun/ `idkunim `ada$a/ `adar/ `adayin baTala/ baTalan/ baTalanut baqbuq baqar baqara/ baqarot
baqan/baqan basis/ bsisi/ bsisit bacal bacek/bacq baceq bacoret bari biryonut biryon/ biryonim biTuy/ biTuyim biTul/ biTulim
biTna/ biTuaH/biTuH biTuHim bidud/ bidyon/ bidyoni/ bidyonit bifnim bifnoxo bilbul/ bilbulim biluy/ biluyim biqorti/ biqortit
biqti/ biqta/ biqtot barvaz/ barvazim birur/ birurim bicot bi$ul/ bi$ulim bSora/ bSorot biza/ bizuy/ bizyon/ bizyonot bizbuz/
blay blima/ blimot blita/ bliTa/ bohu bolTim boleTet boreg/borg bragim boreq/borq boTen/boTn boTnim boc/ bor/ borot bosem/boSm
boSem/boSm bSamim bo$et buba/ bubot bu`a/ bu`ot burgani/ burganut burganim bul bdal/ bdidut bdolaH/ behala/ behema/ behemot
beten benoni/ benonit benoniyim ben'adam brit/ britot bri'a/ briya/ briyot briTi/ briTit briTim briaH/briH briHa/ briHim brawo
be'er/ be'erot beged bEti/ bEtit bEtiyim bEtan/ bEtanim batE- bEn- gabay gadlut ga'on/ge'on ge'onim ge'onut ge'oni/ ga'ut ga'a
gluya gluyim galuyot galut galmud/ galmuda gam ge$em gamad/gamad gamadim garzen/garzn garzinim garinim gar`in/ gar`inim
gar`ini/ gar`init gas/ gasut gasa gaz gaza`/gza` gza`im giz`i/ giz`ani/ giz`anim gazlan/ gazlanim gderot gdila/ gdola gdula/
gdud ge'ula/ gehinom gemer gerem gever gwiya/ gwiyot gizra/ gizrat- gizrot gilgul/ gilgulim giluaH/giluH gimgum/ gimnazya/
gimaTriya gimel gimla/ gimla'ot gimla'i/ gimla'im ginat- giwun/ giwunim gawan/gwan gwanim gi$a/ gis/ gisa gisim givol/ givolim
giv`ol/ giv`olim giv`a/ glula/ glulot gluya/ gluyot gmi`a/ gmila/ gamur/gmur gmura gmurim go`al golem/golm glamim goral/
goralot gorali/ goralit goren gerut grafi grisa/ grisim gro$/ gru$im gumi guma/ gumot gumxa gur/ gurim dabran/ dabranit
dabeset/dab$ dabe$et/dab$ dagul/dgul dal/ dala dalim dalut daleqet/dalaq dalaqot daliq/dliq dliqa dami/ damim darga dar$an/
daq dqira/ dqirot dat davar dawqa dayan/dayan dayanim da`tan/ de`a de`a- de'aga dereg/ dibur/ diburim diber dibat- diba/
dibrot- digum/ dikuy/ dikuyim dilul dimdum/ dimdumim din/ dinim dirug dira dirot diyuq/ diyuqim diyuqan/ diyuqna'ot dlifa/
dlifot dleqa/ dleqot dli dmut/ dmuyot dov dome dor/ dorsan/ dorsani/ dra$a/ dra$ot dri$a/ drisa/ drisat- dror druzi/ druzim
dugma dumiya duxifat du'aH/duH duHot dHaq dHuf/ dHufa dHufim dqalim hadgama/ hadgamot hadbara/ hadbaqa/ hadlafa/ hadlafot
hadlaqa/ hadlaqat- hadpasa/ hadpasot hadraxa/ hadraxot haf$ara/ hafcara/ hafcarot hafcaca haflaga/ haflagot hafqara/ hafqa`a/
hafqa`ot hafraza/ hafra`a/ hafra`ot hafuga/ hafux/hfux hafixa haga$a/ hagada/ hagadot hagbala/ hagbara/ hagdala/ hagdara/
hagdarot hagahot hagaha/ hagira hagrala/ hagralot hag$ama/ haka'a/ hakana/ hakanot haxnasa/ haxna`a haxanat- haxana/ haxanot
haxala/ haxHa$a/ haxpala/ haxra`a haxraza/ haxrazot hax$ara/ hax$arot haxtava/ haxtara/ halaxa/ halaxot halba$a/ halHana/
halHaca/ halixa/ halqa'a/ halva'a hamara/ hamlaca/ hamlacot hamonim hamra'a/ hamra'ot hamtaqa/ ham$axiyut hana'a hanaHa
hanaqa/ hanfa$a hanga$a/ hanhaga handasa/ handasi/ handasit hanpaqa/ hanpaqot hancaHa/ haxana haqala/ haqalot haqama/ haqfa'a/
haqala haqlaTa/ haqlaTot haqdama/ haqdamot haqda$a/ haqra'a haqrana/ haqranot haqrava/ haqsama haq$ava/ haqca'a/ haqca'ot
harari/ hararit harisa/ harHaqa/ harHava/ harHavot harkava/ harkavot herkev/ herkevim harmonya harca'a harpaya/ harsani/
harsanit har$a`a/ har$a`ot har$ama/ har$amot harta`a/ hartaHa/ hasaga/ haSaga/ hasara/ hasbara/ hasgara/ haskama/ haskamot
haslama/ haslamot hasmaxa/ hasmaxot haspaqa/ hasraTa/ hasraTot hastara/ ha$Hata/ haSkara/ hatama/ hatamot hatHalati/
hatHalatit hatna`a/ hatqana/ hatqanot hatra'a/ hatra'ot haca`a hacbara hacdaqa/ hacHara hacmada/ hacmadot hacpana/ haTava/
haTavot haTaya/ haTala/ haTalot haTba`a/ haTrada/ haTradot hawaya/ hawayot havana/ havanot hava`a/ havhara/ havharot havra'a/
havraHa/ havraHot havHana/ havHanot hazaya/ hazayot hazaza/ hazhara/ hazharot hazmana hazrama/ hazraqa/ hazraqot haznaHa/
haznaHat- ha`ala'a/ ha`alama/ ha`amada/ ha`amasa/ ha`anaqa/ ha`araxa/ ha`araxot ha`araca/ ha`araca- ha`asaqa/ ha`ataqa/
ha`ataqot ha`avara/ ha`avarot ha`adafa/ ha`adafot ha`ara/ ha`arot ha'aca/ ha'araxa/ ha'araxot ha'azana/ ha'axala/ ha'a$ama/
ha'a$amot ha'aTa/ haHlafa/ haHlafot haHlama/ haHlaqa/ haHmaca/ haHmacot haHrama/ haHrafa/ haHzaqa/ haHzaqot haHzara/ heHzer/
heHzerim hEdad hed/ hedim hedyoT/ hedyoTot hefex/hipx hafaxim hefqer hegyoni/ hegyonit hegmonya/ hege/heg hekel/ helem hergel/
hero'in hesped/ hespedim heseg hesger/ hetqen/ hetqenim hevzeq/ hevzeqim heceg/ hecef heqef/ heqefim heqe$/ heqe$im he`ader/
he`adrut/ he`adruyot he`aza he'axzut/ he'aHzut/ he'aHzuyot he'arxut/ he'arxuyot heHleT hidabrut hidardrut hidabqut/ hidabquyot
himan`ut himur/ himurim himnon/ himnonim himalTut himac'ut higuy/ hilux/ hiluxim hilula/ hinuma/ hisus/ hisusim heSeg hitabdut
hit'abdut/ hit'abduyot hit'aHdut/ hit'aHduyot hit'arganut/ hit'arganuyot hit'ahavut hit'amnut/ hit'amcut hit`orerut/
hit`oreruyot hit`alelut hit`anyenut hit`arvut/ hit`arvuyot hit`asqut/ hit`avrut hit`aq$ut hit`aTfut hitbagrut hitbaT'ut/
hitbaT'uyot hitbasesut hitbodedut hitbolelut hitgabrut hitgalut/ hitgaluyot hitganvut hitgaysut hitgonenut taHarut hitHabrut/
hitHabruyot hitHad$ut hitHamqut hitHalqut hitHazqut hitHalfut hithalxut hithapxut/ hitkawnut hitkatvut/ hitkatvuyot hitkansut
hitkaH$ut hitkawcut/ hitkawcuyot hitlahavut hitlabTut/ hitlabTuyot hitlakdut hitmaqdut hitmaqHut hitmasrut hitma$xut
hitmazgut/ hitmarmrut hitnadvut/ hitnagHut/ hitnagHuyot hitnaclut/ hitnacluyot hitna$qut hitnapHut/ hitnapHuyot hitnaq$ut/
hitpar`ut hitparqut/ hitpalgut/ hitpalguyot hitpa$rut hitpa$Tut/ hitpa`lut hitpa`amut/ hitpa`muyot hitpocecut hitqarrut
hitqa$rut/ hitqa$ruyot hitqacrut hitqaplut hitqablut hitqomemut/ hitqomemuyot hitrag$ut/ hitrag$uyot hitraglut hitraHqut
hitrakzut/ hitrakzuyot hitra`nenut hitroqnut hitromemut/ hitrofefut hitya`lut hitya`cut/ hitya`cuyot hityaHsut/ hityaHsuyot
hitya$vut/ hitya$vuyot hityab$ut hityaqrut hityacvut hizdaqnut hizdaqequt hizdaqqut/ hicTarfut/ hicTarfuyot fizyologya
`alut/`aluy miTbaHayim 'ofeq/'opq 'ofaqim yarid/yerid yeridim yeri`a/ yeri`ot yec yecu`an/ ya`ran/ ya`ranim yated/yated
yetedot yofi/yofy yofya yofyo yi`ud/ yi`udim yi`udi/ yi`udiyim yelidi/ kisuy/ kisuyim ye$ut/ yi$um/ yi$umim kehuna/ kehunat-
ko$el/ko$l ko$elet kur/ kurim kwiya/ kwiyot kafuf/kpup kfufa kfufim knufya/ knufiyot kalu'/klu' klu'a klu'im katuv/ktub ktuba
ktubim ktubiya/ ktubiyot ktiv/ ktivim xroni/ xronit 'ivHun/ 'ivHunim wikipedya Hagiga/ Hagigot Hagigi/ Hasima/ Hasimot
HaruT/Hrut HriTa la`ag haHmara/ qeTaTa/ qaTaTa/ qaTaTot nusaH- siluq/ siluqim netina/ miHya/ migbala/ lina/ le'umi malxuti/
malxutit horada/ re`amim nisuaH/nisuH Huc bE'ur/ toqfim ma$pi`a
"""
