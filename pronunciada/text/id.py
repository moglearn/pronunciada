"""Standard Indonesian, as read aloud by educated speakers of Jakarta and other cities.

The spelling gives every sound but one: the letter e is the weak vowel ə ("besar") or a full e ("besok"),
and nothing shows which. Prefixes always have ə; roots are looked up in the lists below, where é is
the full e; a root in neither list is read by its shape, and both ways are given when that is a guess.
"""
from __future__ import annotations

import functools
import re

from ._id_text import adapt, address, early, fractions, letters, named, nth, scaled, times
from ._loan import LoanG2P

# Native roots, é = full e, e = ə
ROOTS = """
absén adék agén ajék akték alé amén ampék ampélas anéh aném anggrék apék apés aréng atrét awét bandél bandéng banténg barék barét bawél beban bébas
bébék bécak bécék béda bedah bedak bedil beduk bedung begal begini begitu bejat bekal bekas bekék beku bekuk béla belacan belah belai belaka belakang
belalai belalang belanga belanja belantara belas belatung belau bélé belebas beledu belenggu belerang beli belia beliak beliau belikat belimbing belit
beliung bélok bélot belukap belukar belulang belum belut benah benak benalu benam benang benar bencana benci benda bendahara bendéra bendung béngék
bengis bengkak béngkél béngkok bengkung béngong benih bening bénjol benjut bentak bentang bentar bénténg bentuk bentur benua benuang béo berahi bérak
berandal berang berangkat berangus berani berantas berapa beras berat bercak béré berengsék bérés bérét berhala beri beringas beringin berita berkah
berkas berkat berlian béro berontak berselang bersih beruang beruk berunding bésan besar besét besi bésok bésot betah bétah betapa bété betina beting
betis betul betulan béwok bézuk bocél bodéh bokék boléh bongék bopéng boréh bosén breng brengsék bumerang bungkél butét cakép capék cawét cébok cebol
cebong cecak cecap cecar cécér cecéran cedera cedok cegah cegat cekal cekam cekat cekatan cékcok cekik cekung celah celaka celana céléng celoték celup
cemar cemara cemas cemberut cemburu cemerlang cemilan cémong cemooh cémooh cempaka cemplang cemplung cendana cendawan cendekia cendera cenderamata
cenderawasih cenderung céndol cengang cengéng cengkéh cengkeram cengkerama cengkih cengkir cengkraman cepat ceplok ceplos cepol cepuk cerah cerai
ceramah cerdas cerdik cerét ceréwét ceri ceria cerita ceriwis cermat cermin cerna ceroboh cerobong cerucuk ceruk cerut cerutu cétak cetak cetus céwék
cicék ciléng cokék cokelat colék comék comél comot congék copét corét cowék cuék cungkil daérah debar débat debu debur decak dedak dekam dekap
dekat dekik dekil delapan delik delima demam démék demen demi demikian démo dempét dempul denda dendam déndang dendang déndéng dengan dengar dengki
déngkul dengkur dengung dengus denyut depa depak dépak depan derai derajat deram derap deras dérék dérés dérét derik derita derma dermaga dermawan
dersik deru désa desah desak desakan desas desing desis destar detak detik déwa déwan déwasa déwata déwi dobél dongéng donggéng dongkél doyong ébék
éja éjék ékor élak élang elang élok elus emak emas emban embara émbél émbér embik emboh embun embus emis émong empang empas empat empedu émpék émpér
émperan emping émprit empu empuk empunya emut énak enam enau éncék éncér encik encok endap éndok endus engah enggan enggang engkau éngkol engku éngsél
entah entak entas éntéh énténg éntot enyah enyak épok eram erang erat éré eréksi érét éror erti esa ésa esah esak ésok éwuh gandéng ganténg gebrak
gebu gebuk gebyar gecar gédé gedung gegabah gegap gegar gegas geger geguk gejala gejolak gejos geladak geladi gelagap gelagat gelak gelambir gelandang
gelang gelanggang gelantung gelanyut gelap gelar gelas gelatak gelatik geledah gelédék gelegak gelegar gélék gelembung geléng gelepar geletak geletar
geli geliat geliga gelimang gelimpang gelincir gelinding gelisah gelitik gelombang gelontor gelontorkan gelora gelugur geluh geluk gelut geluti gemar
gemas gemba gembala gembar gémbél gembira gembleng gemblung gémbok gembung gembur gemelut gementar gemercik gemerlap gemertak gemetar gemilang gempa
gempar gempur gemuk gemulai gemuruh genang genangan genap gendang géndong gendut generasi générasi géng genggam géngsi genit genjér genjot genjring
genta gentar gentayang genténg genteng genting gepéng géplak gepok gepuk gerah geraham gerai gerak geram gerang gerayang gerbang gerbong gerebek
geréja gérém geréwéh gergaji gerhana geribik gerilya gerimis gerobak gerogot gerombol gersang gertak gerutu gesa gesang gésék gésér gesit getah getar
getas getir gétok getol getun glédék gocék goéng goréng gorés gosok goték gubernur hangéng hébat hébéh héboh hébring hela helai hélat hémat hembus
hempas hendak hening hentak henti henyak héran héwan héwani idé iléng ilér imél ingsét irét iséng istiméwa jahé jebak jebakan jebol jebur jégal jejak
jejaka jejal jejaring jéjér jelaga jelajah jelang jelangkung jelas jelata jelatang jelék jelita jelma jeluk jemaah jemaat jemari jemawa jemba jembar
jembatan jémbér jemblung jembrét jembut jempol jemput jemu jemuan jemur jenak jenaka jenazah jendéla jendul jengah jénggot jengkal jengkang jéngkél
jengkerik jéngkét jengkol jenguk jenis jenjang jentik jenuh jepang jepit jera jeram jerami jerang jerapah jerat jerawat jerembap jéréng jerih jérikén
jerit jeritan jerman jernih jeroan jérohan jeruji jeruk jerumus jéwér joét jorok kagét kakék kalajengking kalém kaléng kangén kaprét karena karét
kawék ke kebal kebas kebat kebaya kebét kebiri kebul kebun kebut kebyar kecam kecambah kécap kecap kecapi kécék kecéwa keci kecil kecimpung kecipak
kécoa kecoak kecoh kecok kecuali kecubung kecup kecut kedai kedap kedelai kedélé kedip kedok kedondong kedua kedudung keduk kedut kejam kejang kejap
kejar keji kéjo kejora kéju kejut kekal kekang kekar kekasih kekéh kéker kelabu keladi kelahi kelak kelakar kelalap kelalawar kelam kelambu kelamin
kelana kelantang kelapa kelar kelas kelasi kelebat kelebu kelecé keledai kelédai kelédar kelédék kelékar kelelawar kelélép kelém kelémbak keléngkéng
kelenjar kelénténg kelér keléréng keléték keletih keli keliling kelilip kelinci kelingking kelip kelir keliru kelit kélok kelola kelompok kelontong
kelopak keluar keluarga keluh kelumit kelumun kelupas kelurahan keluyur kémah kemarau kemari kemarin kemas kémaséh kemayu kembali kemban kembang
kembar kembara kemboja kembung kemééja keméja kemelut kemenakan kemenyan kemih kemilau kemiri kemis kemoceng kempa kempés kempis kempit kemplang
kemudi kemudian kemuka kemul kemuning kena kenal kenan kenang kenapa kenari kencan kencana kencang kencéng kencing kencur kendala kendali kendang
kendara kendati kendi kendor kendur kenduri kening kental kentang kentara kentut kenyal kenyam kenyang keok kéong kepada kepak kepal kepala kepang
keparat kepayang kepéng kepergok kepét kepik keping kepiting kepodang kepompong kepul kepung kerabat kerabu kerah kerahkan kerak kerakap keramas
keramat keramba kerambah keramik keran kerancang keranda kerang kerangka kerangkeng kerani keranjang keranjing kerap kerapu keras kerasan keraton
kerbau kerdil kéré kerém kerén kereséh keréta kericuh kerikil kerincing kering keringat keriput keris kerisik keriting kerja kerjap kerling kermi
kernét kernyit kérok keroncong kerongkong kerontang keropéng keropos kerosak keroyok kérséng kersik kertas kerubung kerucut kerudung keruh keruk
kerumun kerupuk kerut kesal kesan kesat kését kesiap kesima kesturi kesumat kesusu ketam ketan ketapang ketat keték ketél ketéla ketemu keténg ketiak
ketiban ketik ketika ketimun ketok ketombé ketonggéng ketoprak ketua ketuk ketumbar ketupat ketus kinerja kodé kolék kopék kopéték korék koréng kosék
koséng kréték kucél kumél kuwéh kuwék lagék lapék lebah lebam lébar lebaran lebat lebay lebih lebur lécéh lécét lecut ledak lédék lega legam legit
légo léhér leka lekang lekas lekat lekuk léla lelah lelaki lelang lelap lélé léléh lélét leluasa lelucon leluhur lemah lemak lemari lémari lemas
lembab lembaga lembah lembap lembar lembayung lembék lembing lembur lembut lémés lémot lémpar lémpéng lemper lempung léna lenan lendir lengah lengan
lengang lengas lenggak lénggang lénggok lengkap lengkét lengking léngkong lengkuas lengkung léngos léngsér lenguh lénong lénsa lénsér lénténg lentéra
lentik lentur lenyap lepas lepau lepek lépér lepra lerai léréng lesap lesat lését lesit lestari lesu lesung letak letih letos letup letus léwat léwéh
léwér lezat lokét loncéng loték mahé malapetaka maténg médan medé megah megap méja mekar melarat melas melati melayu mélék meléngkéng mélését melinjo
melulu melur memang memar memble memelas mempelai mempelam menang menantu menara menatu mencélat méncéng méncit méncrét mendiang mendung mengapa
mengkal mengkilap mengkilat mengkudu menit ménjéng ménor mentah mentang mentari ménté mentéga méntéréng mentimun ménto menung méong mépét mérah merak
merana merang meranti merapi merbau merbuk mercon merdéka merdu mérek mérék meréka merem méréng meriam meriang merica merinding merjan merosot merpati
mertua mésem mesin mesiu mesjid meski mesra mesti mesum métik méwah mlését moncong monyét morék nangkél negara negeri nékat néko nelangsa nelayan néna
nenas nenda nénék nénéng néngok néon neraca neraka nestapa nganga ngaréng ngéngat ngéngés ngéong ngeri ngilu ngobrél ningrat nyéh nyelekit nyelonong
nyemil nyenyak nyenyat nyeri nyiur nyonyét oléh oléng ompréng oncér orék oték pagél pamér paték paténg pecah pecat pecél pecundang pecut pedang pedar
pedas pedati pedé pedét pedih pedoman peduli pegal pegang pegas pegawai pegel pejal pejam pejuh péka pekak pekan pekarangan pekat pekerti pekik pékok
pelajar pelak pelaminan pelampung pelan pelana pelanduk pelangi pelantang pelantar pélat peléceh peledak peléngkung pelepah pelését pelésir pelét
pelihara pelik pelipis pelita peliut pelopor pelosok pelotot pelototi peluh peluit peluk pelunjur pelupuk peluru pemali pemuda penari penat pendam
pendar péndék pendékar pendét pendopo péndopo pengantin pengaruh péngén penggal pening penjara penjuru pentas pentil penting pentol pentung penuh
penyair penyék penyengat penyét pényok penyu péot pepatah pepaya pépés pépét pepohonan perah pérak peran peranakan perang perangah perangai perangkap
perangkat perangko perangsang peranjat perantara perawan perban perbawa perca percaya percik percul percuma perdana perdata perdu perempuan perén
pergi pergok peri perigi perih periksa perintah perisa perisai peristiwa periuk perkakas perkara perkasa perkedél perkosa perkutik perkutut perlahan
perlénté perlu permadani permai permaisuri permata permén permisi perosok perosot persada persén persis pérsnéling pertama pertiwi peru perunggu
perunjung perut perwara perwira pesan pesanggrahan pesantrén pesat pesawat pésék pését pésing pesisir pésok pesona pésta pesut péta petahana petai
pétak petaka petang petani petasan peterana peti petik petir petis petong petuah petugas péyék pléntong plését ramé rampéyék rancak ratép rebab rebah
rebak reban rében réboh rebung rebus rebut récéh récéhan recok reda redah redam redup regang regu reguk réja rejeki réjéng rékah rékan rekan rekat
réla rélawan relung remah remaja rémaja remang remas rembang rembés rembuk rembulan reméh remis rempah rempéyék rempong remuk renang rencana rénda
rendah rendam rendang réndéng rengas rengat réngék réngéng rengkuh rengut renta rentah rentak rentan rentang renténg réntét renung renyah renyuk réog
réot repak répéh repét répot repuh rérata resah resam resap resép resik résiko resmi restu retak retas rétét réwél réyog réyot robék rokét romét
ronténg ropék salép samudera sandera sarékat se sebab sebal sebar sebat sebél sebelah sebelas sebentar seberang seberangan sebrang sebu sebuk sebut
sedak sedan sedang sedap sedékah sederhana sedia sedih sedikit sedot sedu seduh segak segan segar segéh segel segera segi segitiga séhat sejahtera
sejak sejarah sejati sejuk sekali sekam sekap sekarang sekarat sekat sekejap sekian sekoci sekolah sekop sekuntum sekutu selai selaksa selalu selam
selama selamat selancar selang selangkang selaput selaras selasa selasih selat selatan selawat seldér selebaran selédri seléndang seléngkat selepang
sélér seléra selérak seléwéng selibat selidik selimut selinap seling selip seliput selisih selisik selok seloka selokan selongsong selonong sélop
seloroh selot selubung seludup seluk selundup selungkup seluruh selusin selusup semadi semai semak semalam semangat semangka semangkin semarak semat
semayam sembah sembahyang sembako sembam sembap sembarang sembelih sembelit sembilan sembilu sembrono sembuh sembul sembunyi sembur semburat semburit
semén semenanjung sementara semerbak semesta semi semilir semir semoga sémok sempal sempat sempit sempoyong semprot sempurna semrawut semu semua semur
semut senam senandung senang senantiasa senapan senar sénda sendal sendang sendat sendawa sendayu sendi sendiri séndok sendu senduk séng sengaja
sengal sengat sengau senggama séngget sénggol sengih sengit sengkang sengkéta sengon sengsara seni seniman senin senja senjata senonoh sentak sentana
sentap sentil sentosa sentot sentra sentuh sentul senyap senyawa senyum séok sepadan sepah sépak sepakat sepanduk sepat sepatu sepéda sépél sepélé
seperti sepi sepih sepit sepoi séprai sepréi sepuh sepuluh sepupu serabi serabut seragam serah serai serak seram serambi serampang seran serang
serangga serangkai serap serasah serat seraya serba serbaguna serbat serbét serbu serbuk serdadu serdawa seréh serempak serémpét serempét sérét sergah
sergap seri serigala serikat serimpi serindit sering seringai serong seronok serpih serta sertai seru seruduk seruling seruni serup seruput serut
serutu sesah sesak sesal sesap sesar sesat sesawi seséng sesepuh sesér sesuai sesuatu sesumbar sétan setang setara setél setélan setelan seteru setia
setir setor setrika setrum setu setubuh séwa sewenang séwot sléngéan sobék somplék soré soréng sukaréla sumber sunték suwék swasémbada tahu takéh tapé
tauké tebak tebal tebang tebar tebas tebasan tebing tebu tebus teduh tega tégah tegak tegakan tegal tegang tegap tegar tegas tegel tegor teguh teguk
tegun tegur téh tekad tekan tekap téké tékék téko tekuk tekukur tekun telaah teladan telaga telah telak telan telangkai telanjang telanjur telantar
telapak telat telatah telatén telédor telekung telempap telempong teléng telentang télér téler télévisi telik telisik teliti telor teluh teluk teluki
telunjuk telur telusup telusur temali teman temaram tembaga tembak tembakau tembang tembem tembesu tembikar tembilang témbok tembolok tembuk tembus
temenggung temenung temeram tempa tempah tempala tempat tempayan tempé témpél témpel tempéléng témpér tempias tempik témpo témpong tempua tempuh
tempur tempurung temu temuan temurun tenaga tenang tenar ténda tendang téng tengadah tengah tenggang tenggara tenggat tenggelam tengger tenggiri
tenggorok tengik tengil tengkar tengkorak tengku tengkuk tengkulak tengkurap téngok ténong tentang tentara ténté ténténg tenteram tentu tentukan tenun
tenung tepak tepas tepat tepergok tepi tepian tepis tépo tépok tepuk tepung tepur terabas teraju terak terali terang terap terapung teras terasi
teratai terawang terawéh terbang terbélakang terbit tercak térék teri terigu terik terima teritip terjal terjang terjemah terjun terka terkam ternak
terobos teroka teromol térong teropong terowong terpa terpal terpéka terpéntin tertib terubuk teruk terumbu terung terus terusan téséng tesmak tetak
tetampah tetamu tetangga tétanggan tetap tetapi tetas tétéh téték tétés tetua téwas téwéh téwél togé tokék toléh toléransi tulén tuték warték wedang
wédok wéker wésel wewangi wewenang wéyas yéyé
"""
# Words from other languages; an e with no mark is ə
LOANS = """
aérob aérobik aérodinamika agénda ajektif ajénsi akadémi akné aksélerasi aksén akséntuasi aksés aksésori aktivitas albém alérgi algoritme altérnatif
amandemén ambulans amérika amunisi anékdot anténa apartemén apél aprésiasi aréa argéntina arkéologi arséna arsénik arséntina artefak artéri
artériosklérosis artikel asésmén asét aspék astéroid atlét atmosfér atmosfir auténtik bakéri baktéri balét barél basemén basis baskét béa béasiswa
béhél béigé bélgia béna béngali bénsin berlin bésmén bétadin bétawi béton bétonisasi biénial binér bioénergi biosfér bipédal bis biséksual blénder
boikot buffét bujét bukét bulétin cék célo ceméti cerébral cérpén début dédikasi défénsif définisi définitif défisit dégradasi dékade dékadén dékan
déklarasi dékorasi dékrit délégasi délman délta démiliterisasi démografi démokrasi démokrat démokratis démonstrasi dénominasi dénsitas déodoran
départemén dépo déportasi déposito dépot déprési députi dérivasi dérmatologi désain désémber désérsi désibel désimal désimeter désk déskripsi déspot
déstinasi détail détéksi détéktif détérjén déterminasi détérminisme dévaluasi dévisa diabétés dialék diaméter diésel diét diménsi disérsi disértasi
diskét dokter dokumén dokuméntasi dokuménter dompét donatur drainase duél ébay ébola édar édisi édit éditor édukasi éfék éféktif éféktivitas éfisién
éfisiénsi égo égois égoisme ékologi ékonomi ékosistem éksékusi éksékutif éksém éksémplar éksis éksisténsi éksklusif ékskul ékskursi éksotis ékspansi
ékspédisi ékspérimén éksploitasi éksplorasi éksponénsial ékspor éksprés éksprési ékstérnal ékstra ékstradisi ékstrak ékstrém ékstrim ékuador élastis
élég élégan éléktrik éléktro éléktromagnétik éléktron éléktronik élemén éléméntér élévasi éliminasi élit élite émail émansipasi émbargo émblém émbrio
émigrasi éminén émisi émosi émosional émpati émpiris émulsi énamel énérgi énergi énsiklopédi éntitas énzim épidémi épidémiologi épik épilépsi épisode
época éra éropa érosi érotis és ésai ésénsi ésénsial éskalasi ésképol éskimo éskrim éspréso éstétika éstimasi éstrogén étalase étanol étape étika
étikét étimologi étiopia étnik étnis étos éuro évakuasi évaluasi évolusi fase fauna fébruari fédéral fédérasi féminin féminis féministe fénomén
fénomena fénotipe féodal féodalisme féri férméntasi féro féstival fésyén fétis fétus filter flébitis fléksibel fléksibilitas fotosfér frékuénsi
fréngki géisha gél gélatin gém gén géndér genderang génding général générator générik génétik génétika génius génom génosida génotipe génre génus
géodési géografi géologi géométri géopolitik géstur glétser gréget gréja héktar hélikopter hélium hélm hémisfér hémoglobin hépatitis hérbal hérbivora
hérnia héro héroin hérpes hétérogén hétéroseksual hibernasi hidrogén hiérarki hiérarkis hipoték hipoténsi hipotésis hostél hotél idéal idéntifikasi
idéntik idéntitas idéologi idéologis ilégal impérialis impérialisme impérium impléméntasi indéks indéntasi indépéndén indonésia inérsia inféksi
infléksi influénza informal informén infrastruktur inhérén inséminasi inséntif insér insidén insomnia inspéksi inspéktur instrumén intégrasi
intégritas intéléktual intéligén intelijén intélijén inténs inténsif inténsitas interaksi interaktif interén intérior internal internasional internét
intérprétasi interval intérvénsi intervénsi intérviu invénsi invéntaris invérsi invéstasi invéstigasi invéstor israél izét jéli jénderal jénius jép
jét jézuit kabel kafé kaféin kaldéra kalender kalséum kaméra kamerun kanker kaptén karaktér karaktéristik karaté karier karir karnaval karnivora kasét
kastél katédral katégori katéter kavaléri kémoterapi kénya kerosén kérub kilométer méter périméter klém klién klorofém klub koéfisién koéksisténsi koléksi koléktif
koléra koléstérol komédi koméntar komérsial komérsil komét komité kompénsasi kompetén kompéténsi kompétisi kompétitif kompléks kompléksitas komplemén
komplét komponén komputer komuter konféksi kongrés konséksi konsékuénsi konsénsus konséntrasi konsép konsépsi konsér konservasi konsérvasi konsérvatif
konsési konsumén kontéks kontémporér kontén konténer konter kontés konvéks konvéksi konvénsi konvénsional konvérgén konvérsi koordinasi koréa koréksi
koréktor korélasi koréspondén kortéks kosmétik kréasi kréatif kréativitas kréator krédibel krédibilitas krédit krém kréma kréol kréta kriket kristén
kritéria kritérium kuantitas kupé label lédeng légal légalitas légénda légendaris légion légisatif législasi législatif législatur léisyen léksikon
lémon lénin lésbian lési létér létnan léukémia lével lévér libéral libéralisme libérasi libéria limfosét liter literatur losmén lotére luksémburg
magister magnét magnétik majelis maléria malnutrisi manajemén manajer manéken manifés manifestasi manifésto marét marinér matématika matematis matéri
material materialisme mayonés médali média médiasi médikal médis méditasi méditérania médium mégabit mégapiksel mégaproyék mékah mékanik mékanis
mékanisme méksiko mélanin mélankolis mélodi mélon mémori mémorial méndel méningitis ménopause ménsa ménstruasi méntal méntalitas méntor ménu mérkantil
mérkuri mérkurius mésias mesir mésopotamia méssias métabolisme métafora métal métalik métamorfosis métana métanol météor météorit météorologi méteran
métode métodologi métrik métro métropol métropolis métropolitan mikroskopés miliméter militer militerisme militéristik minéral mitologi modé modél
modem modérat modérn modul molékul molékuler momén moméntum monétér monoteisme monoténis montésori monumén motél muséum musikal muslimét néanderthal
nébula néfrologi négatif négosiasi négosiator négro nékrosis néktar néolitik néolitikum népal népotisme nérd nérvosa nérvus nét nétbol néto nétral
nétralitas nétron néurologi néutron névada nikaragua nikel nitrogén noél nomadén norwégia novél novémber nukléotida nukléus nuklir obésitas objék
objéktif obsérvasi obsési oksigén opera operasi operasional operator oponén optimis organél organismé oriéntasi orkés orkéstra ovén pakét palém
paléolitikum paléontologi panél paralél paramédis parlemén parlementer parténon partikel partisipasi pasién pastél patén patogén patolog pédagogi
pédagogik pédal pédestrian pédiatri pédofil pélikan pénal pénalaran pénalti pénaltis péndulum pénicilin pénis pénisilin pénsil pénsilvania pénsiun
péntagon péptida pér per pérfék pérféksi performa periférial périférik périodé période périodik permanén pérs perselisihan perséntase persepolis
persépsi perséptif pérsia persik persona personal personalia personél pérsonifikasi perspéktif pésimis pésimisme pésimistis péso péstisida pétisi
pétrokimia pétrol pétroléum pigmén piramida planét polisemi ponsél populér portabel posésif poténsi poténsial préambul prédator prédikat prédiksi
préféktur préféréns préferénsi préhistoris prékursor prélude prématur prémi prémis prémium préparat présedén préséntasi présidén présidénsial présisi
préstasi préstise prévalénsi prévéntif prihatin primer printer problém problematika produsén produser profési profésional profésor prograsi progrés
progrésif projék projéksi projéktor prokémer propérti prosédur prosés prosési protéin proték protéksi protés protestan provénsi proyék proyéksi
proyéktor pulmonér réaksi réaktif réaktor réal réalis réalisasi réalisme réalistis réalitas rébel rédaksi réduksi référéndum référénsi réfléks
réfléksi réfléktif réformasi régénerasi réggae régim régional régistrasi régresi régulasi réguler réhabilitasi réinkarnasi rekam rékayasa rékening
réklamasi réklame rékomendasi rékonsiliasi rékonstruksi rékor rékréasi rékruitmén rékrut rékrutmén réktor rélaksasi rélasi rélatif rélativitas rélévan
rélévansi réligi réligius rém rematik rémédial rémote rénaisans rénovasi réparasi répélan répertoar répetisi réplika réporter répositori répréséntasi
répréséntatif réproduksi réproduktif réptil républik républikan réputasi résépsi réséptor résérsi résérvasi résési résésif résidén résidénsi résidu
résiprokal résistansi résistén résolusi résonansi réspék réspon réspondén réspons résto réstoran réstorasi résumé rétina rétorik rétorika rétorsi
rétro rétrospéktif révans révisi révolusi révolusioner rézim ritmé rosét ruté sadel sampel sansekérta sanskérta satelit satélit sédatif sédimén
séfalopoda ségmén ségregasi séismik sék sékréksi sékrési sékrétariat sékretaris sekrup séks séksi séksisme séksual séksualitas séktarian sékte séktor
sékuel sékuéns sékuler sékunder sékuritas sél séla sélandia sélébrasi sélébriti séléksi séléktif sélofan séluler sémantik séménit séméster sémifinal
sémikonduktor séminar sémiotika sén sénat sénator sénégal sénilitas sénior sénsasi sénsasional sénsitif sénsitivitas sénsor sénsorik sénsus sénter
séntimén séntiméter séntral séparatis séparatisme sépia séptémber séptik serama serangan sérbia séréal sérebrum séremoni sérénade sérengéti sérial
sérialisasi série sériés sérius sérotonin sérsan sértifikasi sértifikat sérum sérver sérvis sési sét siéna simétri simetris simpansé simpati sintésis
sintétis siréna siréne sistem sistém sistematis sistemik skéma skénario sképtis skétsa slédér sokét solénoid sosét soviét sovyét spéktakuler spéktral
spéktrum spékulasi spékulatif spérma spésial spésialis spésialisasi spésiasi spésies spésifik spésifikasi spésimén sponsor stabilitas stadion
stégosaurus stémpel sténografi sténsil stéréo stéréotip stéréotipe stéril stérilisasi stétoskop stok stratégi stratégis strés subjék subjéktif suksés
suksési superman supermarket suplemén suporter surél survéi suspénsi susténsi sutéra suvénir swédia tabél tablét talénta targét tarif téater tekanan
téknik téknikal téknis téknisi téknokrat téknologi téks tékstil tékstur télefon télefoto télégraf télégram télékomunikasi télékonferénsi télénovela
télépati télepon téléprompter télésérial téléskop téma tématik témperamén témperatur téndénsi ténggéran ténis ténor ténsi téntatif téologi téorétis
téori térakota terapan térapi térapis tériér téritori téritorial téritorium térmal términal términologi térmodinamika térmometer térmonuklir térmos
téror téroris térorisme tersiér tés tésaurus tésis tésla téstamén testosteron tétanus tétrahédron tétrapoda téxas tibét tikét tipé toilét torém
torniket torpédo traktor transfer tréiler trémor trén tréndi trénding trénggiling trésna tsunami tuberkulosis turnamén ultraviolét unésco universal
universitas univérsitas vakséin vaksén végétarian végétasi véktor vélg vélositas véna vénéris vénésia vénézuela véntilasi vénus vérbal vérbalisme
vérifikasi vérsi vérsus vértébrata vértikal vésuvius véteran véto vidéo viétnam violét volumé wéb wébinar wébsite wéling yémen yéménia yén yérusalém
yésus yéti yudéa zébra zéni zénit
"""
WHOLE = """
yang=jaŋ bank=baŋk covid=kofid,kofit
"""


def _table(*texts: str) -> dict[str, list[str]]:
    """plain spelling -> its spellings with é for the full e, the usual one first."""
    out: dict[str, list[str]] = {}
    for w in " ".join(texts).split():
        ways = out.setdefault(w.replace("é", "e"), [])
        if w not in ways:
            ways.append(w)
    return out


# a root with the look of a loan from Dutch, English, Latin or Greek: its e is a full e
_LOAN = re.compile(r"[fvxzq]|^(?:s[ptkf]|[bpkgf][lr]|[td]r)|k[st]|pt|(?:asi|isi|nsi|ksi|psi|usi|isme|istik|ik|if|tas|logi|ologis|grafi?|gram|ial"
                   r"|ual|nal|ium|eum|um|us|or|oid|ier|men|ur|itis|osis|ia|ium|ein|ektual|ensial|er[ap]i|emi|omi)$")
_SUFFIX = ("kan", "nya", "lah", "kah", "pun", "an", "ku", "mu", "i", "nda")
_HEAD = re.compile(r"(?:(?:mem|di|ke|se)?(?:ber|ter|per)(?:pem|peng|peny|pen|pe|ke|se)?|(?:di|se)?ke(?:ber|ter|se|pem|peng|pen|pe)?|bel|pel"
                   r"|(?:mem|meng|meny|men|me|pem|peng|peny|pen|pe)(?:ber|ter|per|ke|se)?|di?se)(?=[^aiueo]*[aiuo][^aiueo]*[aiuo])")
_VERB = re.compile(r"(?:me[mn]|di|ber|ter|pe[mnr]|ke|se).{3,}|.{3,}(?:kan|an|nya|lah)$")
_CLOSED = re.compile(r"e(?=(?:k|t|h|s|n|p|ng)$|$)")


def _stems(w: str, depth: int = 3):
    """(prefix, stem, rest) ways of taking a word apart; the prefix is spelled with its own letters."""
    yield "", w, ""
    if not depth:
        return
    for p, back in _heads(w):
        for a, s, z in _stems(back, depth - 1):
            yield p + a, s, z


def _heads(w: str):
    """Prefixes at the start of a word, with the consonant that me- and pe- swallow put back as a capital."""
    if w[:2] in ("di", "se", "ke"):
        yield w[:2], w[2:]
    if w[:3] in ("ber", "ter", "per"):
        yield w[:3], w[3:]
        if w[:7] in ("belajar", "pelajar"):
            yield w[:3], w[3:]
    if w[:2] in ("me", "pe"):
        h, r = w[:2], w[2:]
        for nasal, puts in (("ng", ("", "K")), ("ny", ("S",)), ("n", ("", "T")), ("m", ("", "P")), ("", ("",))):
            if r.startswith(nasal) and len(r) > len(nasal) + 2:
                for q in puts:
                    if q and r[len(nasal)] not in "aiueo":
                        continue
                    if not q and nasal and r[len(nasal)] in "aiueo" and nasal in ("ny", "n", "m"):
                        continue
                    yield h + nasal, q + r[len(nasal):]
        if r.startswith("nge"):
            yield w[:5], w[5:]
    if w[:2] in ("be", "pe", "te") and re.match(r"[^aiueo]?[aiu]?[^aiueo]?er", w[2:]):
        yield w[:2], w[2:]


class Malayic(LoanG2P):
    """What Indonesian and Malay share: finding the root of a word, its e, and the letters."""
    TABLE: dict[str, list[str]] = {}
    WHOLE: dict[str, list[str]] = {}
    SCALE = frozenset("ratus ribu juta miliar milyar triliun bilion trilion million billion".split())
    # short forms read as words, and names that the letters misread
    NAMES = {"unesco": ["unesko"], "rabies": ["rabiés", "rabis"], "series": ["seri", "seriés"], "film": ["film", "filem"], "handphone": ["hénfon", "hénpon"], "allah": ["allah", "alloh"], "acta": ["akta"], "acma": ["akma"], "opec": ["opek"], "meti": ["meti"], "el": ["el"], "co": ["ko"], "com": ["kom"]}

    def _tokens(self, text: str):
        names = named(self.SPELL)
        out = fractions(nth(early(super()._tokens(text), text, ["lewat"]), text, adapt(self.SOUND)), text, self.part)
        out = address(times(letters(out, text, names), ["kali"]), text, ["titik"], "\0" + names["w"])
        for k, (t, span, parts) in enumerate(out):
            if t == "I" and k and out[k - 1][0].lower() == "dunia":             # Perang Dunia I
                out[k] = (t, span, ["satu"])
        return out

    def part(self, n: int, m: int) -> list[str]:
        """1/2 is setengah, 3/4 tiga perempat, 1/3 sepertiga (satu pertiga in Malay)."""
        if m == 2:
            return ["setengah"]
        per = "per" + " ".join(self.number(str(m)))
        return ["se" + per] if n == 1 and self.lang == "id" else [*self.number(str(n)), per]

    def money(self, out: list) -> list:
        return scaled(super().money(out), self.SCALE, frozenset(v for s, v in self.SIGN.items() if s in "$€£¥") | frozenset(self.MONEY.values()))

    def say(self, word: str, before: str = "", after: str = "") -> str | list[str]:
        if word[:1] == "\0":                                   # a letter, given in sounds
            return word[1:]
        return super().say(word, before, after)

    @functools.lru_cache(maxsize=20000)
    def root(self, word: str) -> tuple[list[str], str, str]:
        """(ways to spell the word with é, prefixes, suffixes)."""
        if word in self.TABLE:
            return self.TABLE[word], "", ""
        best = None
        ends = [(word, "")]
        for _ in range(3):
            for w, z in list(ends):
                for s in _SUFFIX:
                    if w.endswith(s) and len(w) - len(s) >= 3 and (w[: -len(s)], s + z) not in ends:
                        ends.append((w[: -len(s)], s + z))
        # only prefixes hold an e: "memperlihatkan"
        m = _HEAD.match(word)
        if m and "e" not in word[m.end():] and not any(w in self.TABLE for w, _ in ends):
            return [word], m.group(), ""
        for w, z in ends:
            for a, s, _ in _stems(w):
                key = s.lower()
                if key in self.TABLE:
                    cost = (len(a) + len(z) - (2 if s != key else 0) , len(z))
                    if best is None or cost < best[0]:
                        best = (cost, a, s, z)
        if best:
            _, a, s, z = best
            # a swallowed consonant is not said
            return [a + (v[1:] if s != s.lower() else v) + z for v in self.TABLE[s.lower()]], a, z
        return self.guess(word)

    def guess(self, word: str) -> tuple[list[str], str, str]:
        """The e of a root that is in no list, by the shape of the word."""
        if "e" not in word:
            return [word], "", ""
        a, rest = "", word
        m = re.match(r"(?:(?:di|ke|se)?(?:ber|ter|per|mem|men|meng|meny|pem|pen|peng|peny|me|pe)|se|ke)(?=[^aiueo]*[aiueo][^aiueo]*[aiueo])", word)
        if m and "e" in rest[m.end():]:
            a, rest = word[: m.end()], word[m.end():]
        elif m:
            return [word], "", ""
        z = ""
        for s in ("nya", "lah", "kan", "an"):
            if rest.endswith(s) and len(rest) > len(s) + 3:
                rest, z = rest[: -len(s)], s + z
                break
        if _LOAN.search(rest) or _LOAN.search(rest + "i") and z == "an":
            full = rest.replace("e", "é")
            full = re.sub(r"(?<=[aiuo]\w)ér$|(?<=[^aiueo])ér$", "er", full) if not re.search(r"(?:ul|on|it|im|et)er$", rest) else full
            weak = re.sub(r"(?<=\w)ér(?=[a-z])", "er", full)
            return [a + full + z] + ([a + weak + z] if weak != full else []), a, z
        n = len(re.findall(r"[aiueo]+", rest))
        last = _CLOSED.sub("é", rest)
        if last != rest and n == 2:
            return [a + last.replace("e", "é") + z, a + last + z], a, z
        return ([a + last + z] + ([a + rest.replace("e", "é", 1) + z] if a + rest.replace("e", "é", 1) != a + last else [])), a, z

    FOREIGN = re.compile(r"[qx]|^[^aeiou]{3}|([bcdflmnprstz])\1|(?<!n)gg|ck|[scptw]h|(?<!n)gh|ee|oo|ou|[aeo]w|ey|(?<=[^aeiou])ea|(?<![aeiou])y$|y[^aeiou]|[cjvwz]$"
                         r"|(?:[^aeioun]|n(?!g))[bcdfgkmptvz]$|[^aeiou][lr]e?$|[aeiou][^aeiouy]es?$|ie[^aeiou]|^(?:wr|kn|sc)|c[lrtk]|sc|rge$|[^aeiou]{5}")
    RESPELL = ((r"tsch", "c"), (r"sch|sh", "sy"), (r"ck|qu(?=[ei])|q(?!u)", "k"), (r"qu", "ku"), (r"th", "t"), (r"ph", "f"), (r"ch", "c"),
               (r"([bdfglmnprstz])\1", r"\1"), (r"c(?![eihy])(?!$)|(?<=[^aeiou])c$", "k"), (r"c(?=[ey])", "s"), (r"wh", "w"), (r"gh(?=[aeiou])", "g"),
               (r"ee", "i"), (r"oo|ou", "u"), (r"ow", "o"), (r"x", "ks"), (r"(?<=[^aeiou])y(?=$|[^aeiou])", "i"), (r"e", "é"))

    def known(self, word: str) -> bool:
        if "-" in word:
            return all(self.known(p) for p in word.split("-") if p)
        if word in self.TABLE or word in self.WHOLE or word in self.NAMES:
            return True
        if _VERB.match(word):
            return True
        _, a, z = self.root(word)
        return bool(a or z)

    def read(self, word: str, before: str, after: str) -> list[str]:
        if word in self.WHOLE or word in self.NAMES:
            return self.WHOLE.get(word) or self.NAMES[word]
        parts = [p for p in re.split("-+", word) if p]
        if len(parts) > 1:                                      # "anak-anak"
            parts = [self.read(p, "", "") for p in parts]
            return ["".join(p[min(i, len(p) - 1)] for p in parts) for i in range(max(map(len, parts)))]
        ways, a, z = self.root(word) if "é" not in word else ([word], "", "")
        return self.spoken([self.letters(w, a, z) for w in ways])

    def spoken(self, ways: list[str]) -> list[str]:
        """Add the ways native speakers vary."""
        return ways

    def letters(self, w: str, a: str = "", z: str = "") -> str:
        """One spelling, with its é, in sounds; a and z are the prefixes and suffixes it holds."""
        raise NotImplementedError


_LETTERS = {"a": "a", "i": "i", "u": "u", "o": "o", "é": "e", "e": "ə", "b": "b", "c": "t͡ʃ", "d": "d", "f": "f", "g": "g", "h": "h", "j": "d͡ʒ",
            "k": "k", "l": "l", "m": "m", "n": "n", "p": "p", "q": "k", "r": "r", "s": "s", "t": "t", "v": "f", "w": "w", "x": "ks", "y": "j",
            "z": "z", "'": "ʔ", "’": "ʔ", "ʼ": "ʔ"}
_TWO = {"ng": "ŋ", "ny": "ɲ", "sy": "ʃ", "kh": "x"}


class Indonesian(Malayic):
    lang = "id"
    TABLE = _table(ROOTS, LOANS)
    SPELL = "a be t͡ʃe de e ef ge ha i d͡ʒe ka el em en o pe ki er es te u fe we eks je zɛt"
    SHORT = {"yg": "yang", "dgn": "dengan", "utk": "untuk", "dll": "dan lain-lain", "dsb": "dan sebagainya", "dst": "dan seterusnya", "tsb": "tersebut",
             "dr": "dokter", "prof": "profesor", "ir": "insinyur", "jl": "jalan", "no": "nomor", "hlm": "halaman", "tdk": "tidak", "krn": "karena",
             "sbg": "sebagai", "spt": "seperti", "tgl": "tanggal", "bpk": "bapak", "sdr": "saudara", "jt": "juta", "ttg": "tentang"}
    SIGN = {"&": "dan", "+": "tambah", "=": "sama dengan", "¥": "yen", "£": "pon"}
    MONEY = {"rp": "rupiah", "idr": "rupiah", "us": "dolar", "usd": "dolar", "aud": "dolar", "sgd": "dolar", "rm": "ringgit"}
    WORDS = frozenset({"no", "dr", "ir"})
    UNIT = {"km/jam": "kilometer per jam", "mg": "miligram", "ml": "mililiter", "l": "liter", "ha": "hektare", "mph": "mil per jam", "ft": "kaki"}
    WHOLE = {k: v.split(",") for k, v in (x.split("=") for x in WHOLE.split())}

    def letters(self, w: str, a: str = "", z: str = "") -> str:
        out, i, n = [], 0, len(w)
        end = n - len(z)
        while i < n:
            c, two, nxt = w[i], w[i:i + 2], w[i + 1:i + 2]
            if two in _TWO:
                out.append(_TWO[two])
                i += 2
                continue
            if two in ("ai", "au", "oi", "éi") and i > 0 and (i + 2 in (n, end) or w[i + 2:] in ("pun", "nya", "lah", "kah", "kan")):
                out.append({"ai": "a͡j", "au": "a͡w", "oi": "o͡j", "éi": "e͡j"}[two])
                i += 2
                continue
            x = _LETTERS.get(c, "")
            if c in "bdg" and i + 1 == n:
                x = {"b": "p", "d": "t", "g": "k"}[c]
            elif c == "k" and (i + 1 in (n, end) or nxt and nxt in "mnk"):
                x = "ʔ"
            elif c == "n" and nxt == "k":
                x = "ŋ"
            out.append(x)
            i += 1
        return "".join(out)

    def spoken(self, ways: list[str]) -> list[str]:
        """Final k is a glottal stop or an unreleased k; h between two different vowels is weak ("tahun",
        "lihat"); final au is often a plain o; a glide joins i and u to the next vowel. The speech model
        writes e for the weak vowel as often as ə, so both are taken there; it does not write ə for a full e. kh is a k for many."""
        out = [re.sub("(?<=[aeəo])h(?=[iu])|(?<=[iu])h(?=[aeoə])", "(h)", w.replace("ʔ", "k")) for w in ways[:2]]
        w = ways[0].replace("ə", "e").replace("a͡w", "o").replace("x", "k")
        w = re.sub("i(?=[auoeə])", "i͡j", re.sub("u(?=[aieə])", "u͡w", w)).replace("ai", "aj").replace("au", "aw")
        return out + [w]


def build() -> Indonesian:
    return Indonesian()
