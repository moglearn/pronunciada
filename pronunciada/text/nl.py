"""Dutch text front-end: spelling to sounds by rule. Standard Dutch of the Netherlands.

A word is first cut into its parts (compounds, prefixes), because a letter reads by its place in the
part: the o of voor|opening is long, the d of hand|schrift is t. Each part is read letter by letter
into broad sounds, voicing is settled over the whole word and towards the next one, and last every
sound gets the ways it is commonly said (WAYS_OF): v, z and g also voiceless, -en also without n.
Where the speech model writes a neighbouring symbol for a sound that is right, that symbol is one of
the ways too: it writes the e of "de" and "be-" as eː, that of "-er" as ɛ, the ending -lijk as lɛjk.
"""
from __future__ import annotations

import functools
import re

from . import _count
from . import _nl_names as names
from ._rules import RuleG2P

LONG = {"a": "aː", "e": "eː", "i": "I", "o": "oː", "u": "yː", "y": "I"}       # I: iː of one letter, often short
SHORT = {"a": "ɑ", "e": "ɛ", "i": "ɪ", "o": "ɔ", "u": "ʏ", "y": "ɪ"}
VOICED = {"p": "b", "t": "d", "k": "g", "f": "v", "s": "z", "x": "ɣ", "ʃ": "ʒ"}
DULL = {b: a for a, b in VOICED.items()}
LETTER = "aeiouyáàâäãåéèêëíìîïóòôöõøúùûüýæœə"     # vowel letters
VOWEL = "aeiouyɑɛɪɔʏəøœI"
SOUND = re.compile(r"\((.)\)|ɛi|œy|ɑu|ɑ̃|.ː|.")

# Words and parts that do not read by rule: spelled the way they are said, or in sounds after a "/".
AS = """
modern /moːdɛrn; moderne /moːdɛrnə; moderner /moːdɛrnər; zowel /zoːʋɛl; oftewel /ɔftəʋɛl; vrijwel /vrɛiʋɛl; evenwel /eːvənʋɛl; belangrijkst /bəlɑŋrɛikst; belangrijkste /bəlɑŋrɛikstə; maatschappij /maːtsxɑpɛi;
maatschappijen /maːtsxɑpɛiən; veroordeling /vɛroːrdeːlɪŋ; veroordelingen /vɛroːrdeːlɪŋən; campagne /kɑmpɑnjə; campagnes /kɑmpɑnjəs; race /reːs; races /reːsəs; douane /duːaːnə; oppervlak /ɔpərvlɑk; oppervlakte /ɔpərvlɑktə; oppervlakken /ɔpərvlɑkən; gemakkelijk /ɣəmɑkələk;
gemakkelijker /ɣəmɑkələkər; junior /jyːniːjɔr; etcetera /ɛtseːtəraː; veranda /vərɑndaː; jongeren /jɔŋərən; eigendom /ɛiɣəndɔm; eigendommen /ɛiɣəndɔmən; portugese /pɔrtyːɣeːsə; portugees /pɔrtyːɣeːs; eenheid /eːnhɛit; eenheden /eːnheːdən; erachter /ɛrɑxtər; dichterbij /dɪxtərbɛi;
bovenste /boːvənstə; openen /oːpənən; investeringen /ɪnvɛsteːrɪŋən; investering /ɪnvɛsteːrɪŋ; eventuele /eːvɛntyːeːlə; eventueel /eːvɛntyːeːl; noordwestelijke /noːrdʋɛstələkə; zuidwestelijke /zœytʋɛstələkə;
noordelijkste /noːrdələkstə; zuidelijkste /zœydələkstə; veiligheids /vɛiləxhɛits; hooggerechtshof /hoːɣərɛxtshɔf; gerechtshof /ɣərɛxtshɔf; speech /spiːtʃ; regime /reːʒiːm; privilege /priːviːleːʒə; marge /mɑrʒə;
systemen /sɪsteːmən; middelen /mɪdələn; gestimuleerd /ɣəstiːmyːleːrt; gestimuleerde /ɣəstiːmyːleːrdə; bestrijdingsmiddelen /bəstrɛidɪŋsmɪdələn; transportsystemen /trɑnspɔrtsɪsteːmən; informele /ɪnfɔrmeːlə; informeel /ɪnfɔrmeːl; noordwesten /noːrdʋɛstən; noordwest /noːrdʋɛst; zuidwesten /zœytʋɛstən; zuidwest /zœytʋɛst; snowboarden /snoːbɔrdən; snowboard /snoːbɔrt;
terechtkomt /tərɛxtkɔmt; terechtkomen /tərɛxtkoːmən; terechtkwam /tərɛxtkʋɑm; duel /dyːɛl; duels /dyːɛls; software /sɔftʋɛːr; kastelen /kɑsteːlən; buitenstaanders /bœytənstaːndərs; buitenstaander /bœytənstaːndər;
middellandse /mɪdəlɑntsə; inch /ɪnʃ; consequent /kɔnsəkʋɛnt; consequente /kɔnsəkʋɛntə; frequent /freːkʋɛnt; frequente /freːkʋɛntə; geuit /ɣəœyt; evenals /eːvənɑls; verderop /vɛrdərɔp;
georganiseerd /ɣəɔrɣaːniːzeːrt; georganiseerde /ɣəɔrɣaːniːzeːrdə;
een /ən; één /eːn; 't /ət; 'n /ən; 'k /k; 's /s; s-hertogenbosch /sɛrtoːɣənbɔs; 's-hertogenbosch /sɛrtoːɣənbɔs; 'm /əm; 'r /ər; m'n /mən; z'n /zən; d'r /dər; zo'n /zoːn; het /hɛt; en /ɛn;
er /ɛr; ik /ɪk; is /ɪs; u /yː; uw /yːw; nu /nyː; zijn /zɛin; mijn /mɛin; de /də; te /tə; je /jə; me /mə; we /ʋə; ze /zə; ge /ɣə;
bijzonder biezonder; bijzondere biezondere; bijzonderheden biezonderheden; bijzonderheid biezonderheid; meneer /məneːr; mevrouw /məvrɑu;
misschien /mɪsxiːn; allebei /ɑləbɛi; alstublieft /ɑlstyːbliːft; thuis tuis; als als; alles alləs; anders anders; elkaar /ɛlkaːr;
eraan /ɛraːn; eraf /ɛrɑf; eruit /ɛrœyt; erop /ɛrɔp; erin /ɛrɪn; ervan /ɛrvɑn; ermee /ɛrmeː; ervoor /ɛrvoːr; erom /ɛrɔm; erover /ɛroːvər;
omdat /ɔmdɑt; enzovoort /ɛnzoːvoːrt; zichzelf zichself; daarom /daːrɔm; waarom /ʋaːrɔm; avond aavənt; avonden aavənden; ochtend ochtənt;
moeilijk moejlək; moeilijke moejləkke; moeilijker moejləkkər; moeilijkheden moejləkheeden; moeilijkheid moejləkheid; kwalijk kwaalək;
gelijk /ɣəlɛik; gelijke /ɣəlɛikə; gelijken /ɣəlɛikən; ongelijk /ɔnɣəlɛik; tegelijk /təɣəlɛik; tegelijkertijd /təɣəlɛikərtɛit; vergelijk /vɛrɣəlɛik;
vergelijken /vɛrɣəlɛikən; vergeleken /vɛrɣəleːkən; vergelijking /vɛrɣəlɛikɪŋ; vergelijkingen /vɛrɣəlɛikɪŋən; vergelijkbaar /vɛrɣəlɛigbaːr; vergelijkbare /vɛrɣəlɛigbaːrə;
dergelijk /dɛrɣələk; dergelijke /dɛrɣələkə; terecht /tərɛxt; ten /tɛn; ter /tɛr; terug /tərʏx; terwijl /tərʋɛil; tenminste /təmɪnstə; teneinde /tənɛində; tenslotte /tɛnslɔtə;
antwoord antwoort; antwoorden antwoorden; veertig feertəg; vijftig fijftəg; zestig sestəg; zeventig seevəntəg; tachtig tachtəg; negentig neegəntəg;
dertig dertəg; twintig twintəg; veertien veertien; zeventien zeevuntien; achttien achtien; negentien neegəntien; miljoen /mɪljuːn; miljoenen /mɪljuːnən; miljard /mɪljɑrt; miljarden /mɪljɑrdən;
vandaag /vɑndaːx; vannacht /vɑnɑxt; maandag /maːndɑx; dinsdag /dɪnzdɑx; woensdag /ʋuːnzdɑx; donderdag /dɔndərdɑx; vrijdag /vrɛidɑx; zaterdag /zaːtərdɑx; zondag /zɔndɑx;
januari /jɑnyːʋaːriː; februari /feːbryːʋaːriː; juni /jyːniː; juli /jyːliː; augustus /ɑuɣʏstʏs; oktober /ɔktoːbər; april /ɑprɪl;
heel heel; geel geel; veel veel; bereid /bərɛit; bezig beezəg; bezige beezəgge; beter beetər; betere beetere; beters beetərs; beker beekər; bekers beekərs; bekend /bəkɛnt; bekende /bəkɛndə; bekenden /bəkɛndən;
bekendste /bəkɛntstə; onbekend /ɔnbəkɛnt; onbekende /ɔnbəkɛndə; betekent /bəteːkənt; betekenen /bəteːkənən; betekenis /bəteːkənɪs; beneden /bəneːdən; beken beeken; beven beeven; benen beenen; bezem beezəm; beide bijde; beiden bijden;
bezet /bəzɛt; bezette /bəzɛtə; bezetten /bəzɛtən; besef /bəsɛf; bedek /bədɛk; bedekt /bədɛkt; bedekken /bədɛkən; bestel /bəstɛl; besteld /bəstɛlt; bestellen /bəstɛlən; beken /beːkən; berg berg; bergen bergen; best best; beste beste; besten besten; beest beest;
geven geeven; gever geevər; gevers geevərs; gele geele; gek gek; gekke gekke; gel zjel; geld gelt; geest geest; geesten geesten; gegevens /ɣəɣeːvəns; geweten /ɣəʋeːtən; gebed /ɣəbɛt; gebeden /ɣəbeːdən; gene geene; genen geenen; gezet /ɣəzɛt; gered /ɣərɛt; gelet /ɣəlɛt; geteld /ɣətɛlt; geval /ɣəvɑl;
gebeld /ɣəbɛlt; gemeld /ɣəmɛlt; gesteld /ɣəstɛlt; gebleken /ɣəbleːkən; gebleven /ɣəbleːvən; gemeten /ɣəmeːtən; gegeten /ɣəɣeːtən; gelezen /ɣəleːzən; gelegen /ɣəleːɣən; gekregen /ɣəkreːɣən; geschreven /ɣəsxreːvən; gestegen /ɣəsteːɣən; gegeven /ɣəɣeːvən; geleden /ɣəleːdən; gereden /ɣəreːdən; gebeten /ɣəbeːtən; gesneden /ɣəsneːdən; gewezen /ɣəʋeːzən; geweven /ɣəʋeːvən; gebreken /ɣəbreːkən; gestreken /ɣəstreːkən; gebergte /ɣəbɛrxtə; gerecht /ɣərɛxt; gerechten /ɣərɛxtən; gevecht /ɣəvɛxt; gevechten /ɣəvɛxtən; geschept /ɣəsxɛpt; gestrekt /ɣəstrɛkt; gewerkt /ɣəʋɛrkt; gemerkt /ɣəmɛrkt; gekend /ɣəkɛnt; gewend /ɣəʋɛnt; gerend /ɣərɛnt; getest /ɣətɛst;
verre verre; vers vers; verse verse; versie versie; versies versies; verder verder; verdere verdere; verticaal vertiekaal; verticale vertiekaale; verve verve; verf verf; verven verven; veren veeren; verkeerd /vɛrkeːrt; vereist /vɛrɛist; vereiste /vɛrɛistə; vereisten /vɛrɛistən; vereisen /vɛrɛisən;
heren heeren; hele heele; helen heelen; ere eere; eren eeren; leger leegər; legers leegərs; leven leeven; levens leevens; tegen teegen; elf elf; esdoorn esdoorn;
yes jes; jazz /dʒɛs; show /ʃoːw; shows /ʃoːws; team tiem; teams tiems; computer kompjoeter; computers kompjoeters; website /ʋɛpsɑjt; websites /ʋɛpsɑjts; site /sɑjt; sites /sɑjts; online /ɔnlɑjn; offline /ɔflɑjn; e-mail iemeel; e-mails iemeels; email iemeel; mail meel; service survis; services survisses;
club klup; bug /bʏk; bugs /bʏks; slam slem; airbag /ɛːrbɛk; airbags /ɛːrbɛks; coach /koːtʃ; coaches /koːtʃəs; circuit /sɪrkʋi; circuits /sɪrkʋits; scooter /skuːtər; scooters /skuːtərs; make-up /meːkʏp; knock-out /nɔkɑut; download /dɑunloːt; downloads /dɑunloːts; soleil /soːlɛj; clubs klups; design /diːzɑjn; app ep; apps eps; laptop leptop; laptops leptops; manager /mɛnədʒər; managers /mɛnədʒərs; management /mɛnədʒmɛnt; budget /bʏdʒɛt; budgetten /bʏdʒɛtən; jungle /dʒʏŋgəl; jeans /dʒiːns; jet /dʒɛt; jury /ʒyːriː; jeep /dʒiːp; live /lɑjf; lifestyle /lɑjfstɑjl; high /hɑj;
trainer treener; trainers treeners; training treening; trainingen treeningen; trainen treenen; getraind getreent; planning plenning; tour toer; tours toers; touroperator toeropereeter; flat flet; fan fen; fans fens; tram trem; trams trems; camping kemping; campings kempings; kamperen kampeeren; game /geːm; games /geːms; goal /goːl; crash kresj; stress stres; band bant; bands /bɛnts; baby beebie; baby's beebies; hobby hobbie; hobby's hobbies; story storie; city sittie; shop sjop; shops sjops; shoppen sjoppen; shopping sjopping; shuttle sjuttel; lunch lunsj; match metsj; weekend wiekent; weekends wiekents; interview intervjoe; interviews intervjoes; cruise kroes; cruises kroezes; route roete; routes roetes; routine roetiene;
douche doesj; journalist /ʒuːrnaːlɪst; journalisten /ʒuːrnaːlɪstən; journaal /ʒuːrnaːl; journalistiek /ʒuːrnaːlɪstiːk; souvenir soeveenier; souvenirs soeveeniers; restaurant /rɛstoːrɑnt; restaurants /rɛstoːrɑnts; bureau /byːroː; bureaus /byːroːs; niveau /niːvoː; niveaus /niːvoːs; cadeau /kaːdoː; cadeaus /kaːdoːs; plateau /plaːtoː; plateaus /plaːtoːs; chauffeur /ʃoːføːr; chauffeurs /ʃoːføːrs; coureur koereur; coureurs koereurs; toilet /tʋɑlɛt; toiletten /tʋɑlɛtən; milieu /mɪljøː; genre /ʒɑnrə; genres /ʒɑnrəs;
ingenieur /ɪnʒənjøːr; ingenieurs /ɪnʒənjøːrs; energie /eːnɛrʒiː; strategie /straːtəʒiː; strategieën /straːtəʒiː(j)ən; regie /reːʒiː; regisseur /reːʒɪsøːr; prestige /prɛstiːʒə; college /kɔleːʒə; colleges /kɔleːʒəs; passagier /pɑsaːʒiːr; passagiers /pɑsaːʒiːrs; horloge /hɔrloːʒə; project /proːjɛkt; projecten /proːjɛktən; object /ɔpjɛkt; objecten /ɔpjɛktən; detail /deːtɑj; details /deːtɑjs; medaille /meːdɑljə; medailles /meːdɑljəs; taille /tɑljə; patrouille /paːtruːjə; ballet /bɑlɛt; accordeon /ɑkɔrdeː(j)ɔn;
politie /poːliːtsiː; politici /poːliːtiːsiː; politicus /poːliːtiːkʏs; publiek /pyːbliːk; publieke /pyːbliːkə; republiek /reːpyːbliːk; republieken /reːpyːbliːkən; democratie /deːmoːkraːtsiː; patiënt /paːʃɛnt; patiënten /paːʃɛntən; initiatief /iːniːtʃaːtiːf; initiatieven /iːniːtʃaːtiːvən;
chef sjef; chefs sjefs; machine /mɑʃiːnə; machines /mɑʃiːnəs; china /ʃiːnaː; chinees /ʃiːneːs; chinese /ʃiːneːsə; chinezen /ʃiːneːzən; chili /ʃiːliː; brochure /broːʃyːrə; brochures /broːʃyːrəs; parachute /paːraːʃyːt; architect /ɑrʃiːtɛkt; architecten /ɑrʃiːtɛktən; architectuur /ɑrʃiːtɛktyːr; psychologie /psiːxoːloːɣiː; lichaam /lɪxaːm; lichamen /lɪxaːmən; lichamelijk /lɪxaːmələk; lichamelijke /lɪxaːmələkə; christus /krɪstʏs;
chemisch /xeːmiːs; chemische /xeːmiːsə; chemie /xeːmiː; techniek /tɛxniːk; technieken /tɛxniːkən; technisch /tɛxniːs; technische /tɛxniːsə; technologie /tɛxnoːloːɣiː; technologieën /tɛxnoːloːɣiː(j)ən;
europa /øːroːpaː; europees /øːroːpeːs; europese /øːroːpeːsə; europeanen /øːroːpeː(j)aːnən; azië /aːziː(j)ə; engels /ɛŋəls; engeland /ɛŋəlɑnt; engelse /ɛŋəlsə; engelsen /ɛŋəlsən; york jork; new njoe; washington /ʋɔʃɪŋtɔn; george /dʒɔrdʒ; john /dʒɔn; james /dʒeːms; michael /mɑjkəl; israël /ɪsraːɛl; brussel brussel; antarctica /ɑntɑrktiːkaː; versailles /vɛrsɑj; argentinië /ɑrɣɛntiːniː(j)ə;
hotel /hoːtɛl; hotels /hoːtɛls; model /moːdɛl; modellen /moːdɛlən; internet /ɪntərnɛt; station /staːʃɔn; stations /staːʃɔns; museum /myːzeː(j)ʏm; theater /teː(j)aːtər; theaters /teː(j)aːtərs; succes /sʏksɛs; successen /sʏksɛsən; proces /proːsɛs; processen /proːsɛsən; adres /aːdrɛs; adressen /aːdrɛsən; congres /kɔŋxrɛs; idee /iːdeː; ideeën /iːdeː(j)ən; hiv /haːiːveː; aids /eːts; ok okee; oké okee; okay okee;
financieel /fiːnɑnʃeːl; financiële /fiːnɑnʃeːlə; commercieel /kɔmɛrʃeːl; commerciële /kɔmɛrʃeːlə; officieel /ɔfiːʃeːl; officiële /ɔfiːʃeːlə; speciaal /speːʃaːl; speciale /speːʃaːlə; sociaal /soːʃaːl; sociale /soːʃaːlə;
the /də; of /ɔf; and /ɛnt; street striet; airport /ɛrpɔrt; university /juːniːvœrsɪtiː; international /ɪntərnɛʃənəl; national /nɛʃənəl; park park; aol /aːoːɛl;
regering /rəɣeːrɪŋ; regeringen /rəɣeːrɪŋən; jezelf /jəzɛlf; tevoren /təvoːrən; tezamen /təzaːmən; tevoorschijn /təvoːrsxɛin; teveel /təveːl; tevreden /təvreːdən; tegemoet /təɣəmuːt; tekort /təkɔrt; tekorten /təkɔrtən; vanaf /vɑnɑf; vanuit /vɑnœyt; vanouds /vɑnɑuts;
dankjewel /dɑŋkjəʋɛl; alsjeblieft /ɑlʃəbliːft; opeens /ɔpeːns; ineens /ɪneːns; meteen /məteːn; eekhoorn /eːkhoːrn; psychisch /psiːxiːs; psycholoog /psiːxoːloːx; psychologisch /psiːxoːloːɣiːs; psychologische /psiːxoːloːɣiːsə; chocolade /ʃoːkoːlaːdə; genie /ʒəniː; giraffe /ʒiːrɑfə; retour /rətuːr;
prinses /prɪnsɛs; prinsessen /prɪnsɛsən; hoewel /huːʋɛl; bosch /bɔs; hertogenbosch /hɛrtoːɣənbɔs; precies /prəsiːs; goedenavond /ɣuːdənaːvənt; goedendag /ɣuːdəndɑx; rotterdam /rɔtərdɑm; amsterdam /ɑmstərdɑm;
genezing /ɣəneːzɪŋ; genezen /ɣəneːzən; geneest /ɣəneːst; chirurg /ʃiːrʏrx; chirurgen /ʃiːrʏrɣən; manoeuvre /maːnøːvrə; seconde /səkɔndə; seconden /səkɔndən;
microsoft /mɑjkroːsɔft; parcours /pɑrkuːrs; vertel /vɛrtɛl; versnel /vɛrsnɛl; hawaï /haːʋɑj; google /guːgəl; orkest /ɔrkɛst; protest /proːtɛst; protesten /proːtɛstən; concert /kɔnsɛrt; expert /ɛkspɛrt; experts /ɛkspɛrts; expertise /ɛkspɛrtiːzə; branche /brɑ̃ʃ; intrigue /ɪntriːɣə; iphone /ɑjfoːn; new /njuː; united /juːnɑjtɪt; states /steːts;
robert robbert; vanwege /vɑnʋeːɣə; vanavond /vɑnaːvənt; vanochtend /vɑnɔxtənt; vanzelf /vɑnzɛlf; hallo /hɑloː; sorry sorrie; helaas /heːlaːs; geleden /ɣəleːdən; genaamd /ɣənaːmt; vooral /voːrɑl; overal /oːvərɑl
"""
AS = dict(x.strip().split(" ", 1) for x in AS.replace("\n", " ").split(";"))
AS |= dict(x.split("=") for x in """
appartement=/ɑpɑrtəmɛnt appartementen=/ɑpɑrtəmɛntən evenement=/eːvənəmɛnt evenementen=/eːvənəmɛntən element=/eːləmɛnt
elementen=/eːləmɛntən ongeacht=/ɔnɣəɑxt cacao=/kaːkɑu fahrenheit=/faːrənhɛit guru=/ɣuːruː bhutan=/buːtɑn smartphone=/smɑrtfoːn
smartphones=/smɑrtfoːns sweater=/sʋɛtər sweaters=/sʋɛtərs facebook=/feːzbuːk youtube=/juːtjuːp cake=/keːk cakes=/keːks
zoiets=/zoːiːts yoghurt=/jɔxʏrt jacket=/dʒɛkət jus=/ʒyː update=/ʏbdeːt updates=/ʏbdeːts tablet=/tɛblət tablets=/tɛbləts
menu=/mənyː jam=/ʒɛm clown=/klɑun pizza=/piːtsaː pizza's=/piːtsaːs oma's=/oːmaːs opa's=/oːpaːs erwten=/ɛrtən
enquête=/ɑŋkɛːtə""".split())

# the letters' names, for short forms
NAMES = dict(zip("abcdefghijklmnopqrstuvwxyz", "aː beː seː deː eː ɛf ɣeː haː iː jeː kaː ɛl ɛm ɛn oː peː kyː ɛr ɛs teː yː veː ʋeː ɪks ɛi zɛt".split()))
SPELLED = frozenset("aol ehbo eu usa cia mri dna rna".split())

# Parts that compounds are made of. Only their spelling: they read by the same rules.
PARTS = """
aarde aard aarts achter actie adem advies afdeling afval akker alarm alcohol ambacht ambt ander angst antwoord apotheek appel arbeid arbeiders arm armoede arrest arts atoom auto avond
baan baas baby bad bak bal balk band bank barrière basis batterij bed bedrijf beeld been beest begin begrip behandeling beheer bel belasting beleid belg berg bericht beroep beschaving bestand bestrijding bestuur beurs beurt beveiliging bevolking beweging bewijs bezoek bibliotheek bier bij binnen blad blauw blik blind bloed bloei bloem bodem boek boer bom bomen bond boog boom boord boot bord borst bos boter bouw boven brand breed brief bril broed broeder broek brood brug bruin bui buik buis buiten bul burger bus buur buurt
café campagne cel centrale centrum chemie cijfer cirkel club collega computer concert conferentie contact continent controle crisis cultuur
dag dak dal dam damp dans darm data deel deeltje dek deur dienst dier diep dijk ding dinsdag doel dood dood doof doop door dorp douane draad draai drank drie drijf droog druk drug duik duin duister duits duizend duur dwars
echt echtgenoot eeuw ei eigen eiland eind einde eis elektriciteit elkaar energie engel erf ervaring eten examen expert export
fabriek familie feest festival fiets figuur film filter foto fout frans fruit functie
gang garage gas gast gat gebeurtenis gebied gebruik gedrag gedachte geest geheim geld geluid geluk gemeente gender genot gerechts geslacht gesprek gevaar gevangenis geweer geweld gewicht gezicht gezin gezondheid gids gif gist glas glijbaan god golf gordel goud graan graad graf gras grens griep griek groei groen groente groep grond groot grot gunst
haai haak klein kleine fijn scherp half halve dubbel enkel gewoon hoger lager oudste jonge gouden zilveren houten halte teleur zeker haar haard haast hal hals ham hand handel hang hard hart haven heel heer heide heilig helft help hemel herfst hersen heup hoek hoeveel hoed hof hol hond honderd honger hoofd hoog hooi hoogte hoor hoorn hoop horen hotel hout huid huis hulp huur huwelijk
idee ijs ijzer immigratie infectie informatie inhoud inkomst inkomsten insect instrument internet interieur invloed isolatie
jaar jacht jager jas jeugd jong jongen journaal juli
kaap kaart kaas kabel kalender kalk kamer kamp kampioen kanaal kanker kans kant kantoor kap kapitaal kasteel kast kat keel keizer kelder keer kern kerk kers kerst ketel keten keuken keus keuze kies kind kinder kist klaar klacht klank klant klas klasse kleding kleed kleur klimaat klok klooster kluis knie knoop koe koel koffer koffie kogel kok kolen kolonie komst koning koninkrijk kool koop koor koorts kop koper koren kort kosten kou kraan kracht krant krijg krijt krijger kring kruid kruis kudde kunde kundig kunst kust kwaliteit kwart kweek
laag laat lach lade lamp land landschap lang last leeftijd leek leer leerling leef leeg leeuw leger leiding lengte lens lente les letter leugen leven lichaam licht lid liefde lied lijn lijst lift lijf links lip lood loon loop loos los lucht luchthaven luister luxe
maag maal maan maand maat maatregel maatschappij macht machine makelaar makker man manier mark markt massa materiaal medaille media medicijn meer meel meester meet melk mens merk mes metaal meteoren methode meter meting middag middel midden migratie milieu minder mist model moeder moeras mond monster moord morgen moslim moter motor mouw mug munt muis muur muziek
naald naam naast nacht nagel natie natuur nest net netwerk neus neven nevel nieuw nieuws niveau noord noorden noot norm nood nul nummer nut
oceaan ochtend oester oever offer olie olifant omroep onder onderhoud onderwijs onderzoek onderzoeker ontwerp oog oogst oom oor oord oorlog oorzaak oost oosten operatie oplossing opper oppervlak oppervlakte opslag orde organisatie orkaan orkest oud ouder outer oven over overheid overleving
paar paard pad pak paleis palm pan pand papier parade park parkeer parlement partij partner pas pasta patroon pauze paus peil pen pensioen pers persoon pijler pijn pijl pijp pil pilaar piraat piramide plaat plaats plafond plan planeet plank plant plas plastic platte plein plek ploeg poging pols politie pomp poort poot pop post pot praktijk president prestatie priester prijs prins probleem procedure proces productie product proef programma project proza punt
raad raam radio raket ramp rand rang rapport ras recht rechts rechter redding rede reeks regel regen regering regio register reiniging reis reiziger rek reken rekening relatie rendier rest richt richting ridder riem riet rij rijk rijst rijp ring risico rit rivier robot rode roei rok rol rommel rond ronde rood rook room roos route rot rotonde ruim ruimte ruit rug rund rust
saus schuur schaal schaap schaak schaduw schakel schade schat schedel scheep scheids schema scherm schep schets schiet schilder schip schoen schoon school schoot schouder schot schotel schouw schrift schrijf schrijver schuif schuim schuld schutter sector seizoen serie sfeer signaal sla slaap slaaf slag slang slacht slecht sleutel slinger slot sluis smaak snaar snee sneeuw snel snelheid snoep soep soldaat som sommige song soort spaan spaar span spanning speel spek spel speler spier spiegel spin spits spoed spoor sport spraak sprekers sprong staal staan staat staart stad stadion stam stand standaard standbeeld start station steen stel stelsel stem ster sterren sterk steun stier stijg stijl stil stoel stof stok stoom stoomboot stoor stoornis stop storm straal straat strafrecht straf strand strategie streek streep strijd strijk stro stroming stroom student studie stuk stuur suiker systeem
taal taart tablet tactiek tafel tak tand tank tapijt tas technologie tegel tekst telefoon televisie temperatuur tempel temp tennis tent terrein terreur theater thee theorie ticket tijd tijger titel tocht toegang toekomst toelating toerisme toerist toets ton toneel toneel tong toon top toren totaal touw tour traan trainings trans transport trap trein trek troep troon trouw tuig tuin tunnel turf twee tweede twijfel
uil uitvoering ui universiteit uur
vaar vaart vader val vallei vast vee veen veer veiligheid veld vergunning verhaal verkeer verkiezing verkoop verleden verstand vertrek vervoer verzekering verzet vest video vier vijand vijf vinger virus vis visser visum vlaag vlag vlak vlakte vlam vlees vleugel vlieg vliegtuig vloer vloot vlucht vluchteling voedsel voeding voet vogel volk volks vol volgorde volume vol voor vorm vorst vraag vracht vrede vreemd vriend vrij vrouw vrucht vuil vuist vulkaan vuur
waarde waarheid wacht wagen waan walvis wand wandel wandeling wang want wapen warm was water web wedstrijd weder weefsel week weer weers weg weide wereld werk werker werkelijk wet wetenschap wetenschapper wezen wiel wijd wijn wijk wijs wijze wild wind windsurf winkel winst winter wit woede woestijn wol wolf wolk wolken woning woon woord wortel wond woud
zaad zaak zaal zacht zak zand zang zee zeehond zeep zeer zege zeil zeker zelf zelfmoord zenuw zicht ziek ziekte zieken ziel zilver zin zintuig zoet zomer zon zonne zonder zoon zorg zout zuid zuiden zuivel zuivering zuur zuurstof zwaar zwaard zwaarte zwart zweef zweet zwem zwembad zwerm
bus boten bescherming bestemming bezitter bestaan bewoner bezoeker blokkade bouwer bestrijder beheerder bieding bedrijven centra coureur dreiging drukker eter eigenaar eigendom eigenschap gevend geving gever ganger genoot genoten grote grootte haler houder houding houdend herder historie inspecteur instelling instituut jaren kaping kijker keuring kosten kruiser kunstenaar leider lening lezer loper loze maker making markt meting misdaad oefening omgeving oorlogen ontwikkeling opening opname overgang overtuiging planning plaatsen prijzen
reactie reactor recorder reiziger renner reserve rijder rijden route ruiter samenleving schepper schending schenker schieter schrijvers selectie sensor smokkel smokkelaar spreker speelster stelling steller straling subsidie symptoom taak tarief teelt teken toernooi toestand toestel training uitgave uitgang uitstoot uitzending verbinding verbruik verdrag verlies verspreiding vermogen vervuiling verwarming verwerking verzorging vinder voering voertuig voorraad voorstelling voorziening vorming vreter waarneming waardig werking werend wetgeving winnaar winning zender zetter zoeker zuiger zetel zijde ziekenhuis
auteur bescherm kampeer klem kapitein eiwit opzichter letsel druppel impuls schildering riolering rakketten raket snowboard sterfte vloei vrijwilliger schoeisel evenement kunst scheid geslacht grootte ambtenaar amputatie analyse
arterie atmosfeer aantal advocaat campagne catastrofe klep kloof bloesem brein camera categorie ceremonie component creditcard cruise diploma document drager drijving fabrikant factor formaliteit functionaris geboorte
gemoed gedenk graveur handicap hypotheek inbraak jager klim koker kwallen lening lijding litteken loket maaltijd melding minderheid monding montage munitie navigatie neiging nood ondernemer opdracht opleiding oversteken pakket patrouille portier
prikkel publicatie raffinaderij record regeling registratie richtlijn roof ruimte safari schrijver schutting sessie situatie slavernij strategie supporter symfonie taks telescoop tentoonstelling terrorist toename toilet tornado
uitbraak uitvinding uitwisseling verblijf verdediging verjaardag verklaring verdediging verschijnsel verwijzing vesting vlinder voetstap voorstelling vrees wapens wedloop winstbron zitting zwendel
nemen neemt geven geeft komen komt kwam gaan gaat ging staan staat stond lopen loopt liep maken maakt houden houdt hield brengen brengt bracht doen doet deed zien ziet zag zetten zet leggen legt liggen ligt
lag krijgen krijgt kreeg blijven blijft bleef laten laat liet trekken trekt trok vallen valt viel voeren voert voerde werken werkt werkte wijzen wijst wees keren keert keerde kijken kijkt keek spelen speelt lezen leest las schrijven
schrijft schreef spreken spreekt sprak breken breekt brak steken steekt stak slaan slaat sloeg sluiten sluit sloot stellen stelt stelde vinden vindt vond zenden zendt zond rijden rijdt reed vliegen vliegt vloog werpen werpt wierp
drijven drijft dreef dragen draagt droeg eten eet hangen hangt hing roepen roept riep passen past paste pakken pakt pakte tonen toont toonde vangen vangt ving vragen vraagt vroeg wegen weegt woog leveren levert leverde merken merkt
leiden leidt leidde richten richt nodigen horen hoort hoorde delen deelt deelde halen haalt haalde leren leert leerde nemer gever breker drager trekker werper
derde vierde vijfde zesde eerste laatste beide zelfde ieder welke enkel hetzelfde dezelfde degene heden dagen meest
aluminium amateur annulering atleet autoriteit avontuur bacterie batterijen bibliotheken competitie complex congres consument crisis docent document douanier editie elite emissie element eskimo evolutie fase federatie finale fonds formaat gerecht gouverneur groei hygiëne industrie institutie kritiek kroon legende licentie literatuur magazine minister ministerie molecule monument museum nationaliteit natrium object observatie orgaan paleis paspoort passagier periode plasma populatie portaal priorite kwestie radar reclame religie reptiel reservaat revolutie robot satelliet scène sculptuur seconde senaat sonde stadium structuur substantie symbool temperaturen textiel therapie traditie tuberculose vaccin variant vitamine wetenschap zone
"""
PARTS = frozenset(PARTS.split())
# first parts of verbs and their nouns; before ge-, be-, ver-, ont- and before a known part
FRONT = ("achter aan af bij binnen boven buiten door in langs mede mee mis na naar neer omhoog omlaag om onder ont on open op over rond "
         "samen tegen terug toe tussen uit vast vooruit voorbij voort voor weg her daar hier waar").split()
MAYBE = frozenset("in mede mis na naar neer rond vast weg her toe mee open daar hier waar".split())      # only before a part that is known
# what may not follow, because the word only looks as if it began with one
NOT_AFTER = {f: re.compile(x) for f, x in (y.split("=") for y in """af=[frg][rahief]|asi|i|u in=dia|dus|di[vce]|do|ca|n|kt|t[er]e|ter|e|i|u her=b[^o]|d|en|m|v[aei]|t|e|f mede=[nl] mee=[rstld] mis=s|t|er
na=[tmvuck]|z?i|s$|d$|gel|sa|ast|p[^r]|r|zar|tie|x|e[^mr] naar=s neer=$ om=a$|en|ega|ni|a$|i on=der|zen?$|zer?$|s$|t|ce|yx|line|e$ ont=ar|o$ onder=ste?$|s$ open=$|s$|d$|t$|de$ op=er|en|a|t[ior]|i|u|p|l?$|zi over=al$|ig|s$ toe=n|r|t[^s]
tegen=s$ uit=er|ing$|en$|e$ voor=t$|ts$|ste$|n$|tk|td|tb|tg|tv|tz|tp|ttr|tzet|tw voort=s$|e bij=na$|bel|zond|t|o|en$|s$ boven=st door=n|s$ aan=$ achter=ste|n|s?$ weg=en$|e daar=$ hier=$|om waar=d|h|s|t buiten=st binnen=st
rond=e|om$|s?$ vast=e|$ af=fe tussen=$ terug=$ langs=$ samen=$|s om=s$""".split())}
WHOLE = frozenset("ander andere anderen anders".split())
TAILS = ("heid heden schap schappen loos loze baar bare zaam zame achtig achtige waardig waardige vol volle rijk rijke "
         "matig matige tal maal keer tje tjes je jes pje pjes kje kjes").split()
NATIVE_ER = re.compile("(gist|pinkst|and|kind|hind|wond|verb?et|bet|lev|zek|inn|ad|wat|kam|numm|kel|her|donk|hon?g|zuiv|slaag|luist|fluist|schitt|schild|offm?|mind|meerd|"
                       "eig|goed|vold|rund|lied|blad|volk|ei|lamm|kalv|gelied|gemoed|liev|leid|opp|off|vord|bevord|sling|schem|sidd|wand|toov|tov|stott|jamm|hamm|zeild|"
                       "timm|ruim|groot|klein|diep|snell|ijv|scheid|splint|flikk|klett|kapp|bloed|voed|schak|koest|kluist|pleist|beheers|zomm?|wint|plund|fold|poed|vlind|"
                       "tijg|vad|moed|broed|docht|schoud|vleug|ving|kiev|oef|lad|beh|hak|bak|mak|spel|schrijv|werk|lop|kijk|renn|besch)er(en|de|den|t|ing|ingen|end|ende|d)?$")
OPEN_CLUSTER = re.compile("[pbtdkgfvc][rl]|[pbtdkgc]h[aeiouy]|qu")
MULTI = [("aai", "aːj"), ("ooi", "oːj"), ("oei", "uːj"), ("eeuw", "eːw"), ("ieuw", "iːw"), ("auw", "ɑu"), ("ouw", "ɑu"), ("eau", "oː"),
         ("aa", "aː"), ("ee", "eː"), ("oo", "oː"), ("uu", "yː"), ("ie", "iː"), ("oe", "uː"), ("eu", "øː"), ("ui", "œy"), ("ij", "ɛi"), ("ei", "ɛi"),
         ("ou", "ɑu"), ("au", "ɑu"), ("ae", "aː"), ("air", "ɛːr"), ("ai", "ɑj"), ("oi", "ʋaː"), ("ay", "eː"), ("ey", "iː"), ("oy", "ɔj"), ("uw", "yːw")]
CONS = [("tsch", "tʃ"), ("schr", "sxr"), ("sch", "sx"), ("tsj", "tʃ"), ("dzj", "dʒ"), ("sj", "ʃ"), ("zj", "ʒ"), ("sh", "ʃ"), ("cch", "k"), ("ch", "x"), ("ck", "k"), ("ph", "f"), ("th", "t"),
        ("dt", "t"), ("gh", "g"), ("kh", "k"), ("rh", "r"), ("ngs", "ŋs"), ("ngd", "ŋd"), ("ngt", "ŋt"), ("ngl", "ŋl"), ("ng", "ŋ"), ("nk", "ŋk"), ("nx", "ŋks"), ("qu", "kʋ"), ("q", "k"), ("x", "ks"),
        ("wh", "ʋ"), ("w", "ʋ"), ("g", "ɣ"), ("ç", "s"), ("ñ", "nj"), ("ł", "l"), ("ß", "s"), ("š", "ʃ"), ("č", "tʃ"), ("ž", "ʒ"), ("ś", "s"), ("ş", "ʃ"), ("ć", "tʃ"), ("ğ", ""), ("đ", "d"), ("ð", "d"), ("þ", "t"), ("ʻ", ""), ("ʼ", "")]


FLAT = {ord(c): b for a, b in (x.split("=") for x in "ëéèêēě=e ïíìîīı=i äáàâãāåă=a óòôõōő=o úùûūů=u ýÿ=y".split()) for c in a}


def plural(p: str) -> list[str]:
    """The forms a noun takes at the front or end of a compound: boot, boten; bus, bussen; huis, huizen."""
    out = [p, p + "s", p + "'s"]
    m = re.fullmatch(r"(.*?)(aa|ee|oo|uu)([bdfgklmnprst])", p)
    if m:
        c = {"f": "v", "s": "z"}.get(m[3], m[3])
        out += [m[1] + m[2][0] + x + e for x in {c, m[3]} for e in ("en", "e")]
    elif re.search(r"(^|[^aeiouy])[aeiou][bdfgklmnprst]$", p):
        out += [p + p[-1] + "en", p + p[-1] + "e", p + "en"]
    elif p[-1] in "fs":
        out += [p[:-1] + {"f": "v", "s": "z"}[p[-1]] + e for e in ("en", "e")] + [p + "en", p + "e"]
    elif p[-1] == "e":
        out += [p + "n"]
    elif p[-1] not in "aiouy":
        out += [p + "en", p + "e"]
    return out


FORMS = frozenset(f for p in PARTS for f in plural(p))
NO_FIRST = frozenset("den ter nate eren".split())
NO_LAST = frozenset("ere eren eten eter ering oren pen pers ten ters ken kers ver tal ras rassen ere erf ende enden".split())
NO_REST = re.compile("(ng|nd|nt|rs|ch|l?ijk|j|lijk|li|ne?$|t?ie|x|sch$|sch?e|ring|rij|ste?$|ling|(..?)?(ing|ingen|er|ers|en|ig|ige|isch|ische|end|ende|eren|erd|iek|ieke|eel|aar|aars)$)")


def has_full_vowel(s: str) -> bool:
    """A vowel other than the unstressed e: "zoek", "wegen", "richt", not "ter", "ste"."""
    return bool(re.search("[aeiouyïëüö]", s)) and not re.fullmatch("[^aeiouy]*e(r|n|l|m|s|rs|ns|ls|ms)?", s)


@functools.lru_cache(maxsize=20000)
def cut(w: str) -> tuple[str, ...]:
    """The parts of a word: ("wereld", "oorlog"), ("voor", "ge", "steld")."""
    if w in AS or len(w) < 4:
        return (w,)
    if w not in WHOLE:
        for t in TAILS:                                     # a tail of its own: the part before it ends there
            if w.endswith(t) and len(w) - len(t) >= 3 and re.search("[aeiouy]", w[:-len(t)]):
                a = w[:-len(t)]
                if a.endswith("sc") or t == "tal" and a[-1] in "st" or t[:3] in ("baa", "bar") and len(a) < 4 or t in ("vol", "volle") and a[-1] == "r":
                    continue
                if t[0] in "tpk" and t[1] == "j" and not re.search("[aeiouylnrmwg]$", a):
                    continue
                if t in ("tal", "maal", "keer", "vol", "volle", "rijk", "rijke", "baar", "bare", "matig", "matige", "loos", "loze") and len(a) < 4 or t in ("je", "jes") and a[-1] in "aeiouylnrmwg":
                    continue
                return cut(a) + (t,)
        for f in FRONT:
            r = w[len(f):]
            if not w.startswith(f) or len(r) < 2 or not re.search("[aeiouyïëüö]", r) or re.match("([^aeiouy])\\1|[^aeiouy]*$", r) or f in NOT_AFTER and NOT_AFTER[f].match(r):
                continue
            known = r in FORMS or r in AS or r in FRONT or bool(prefixed(r))
            if known or f not in MAYBE and (len(r) > 2 or f == "ont") or f == "her" and r[0] in "aeio" and len(r) > 5:
                return (f,) + cut(r)
        x = prefixed(w)
        if x:
            return (x,) + cut(w[len(x):])
        best = None
        if w not in FORMS:
            for k in range(len(w) - 2, 2, -1):              # the longest known first part with a known rest
                a, r = w[:k], w[k:]
                if a in FORMS and a not in NO_FIRST and r not in NO_LAST and (r in FORMS or r in AS and len(r) > 3):
                    best = (a, r)
                    break
            for k in range(len(w) - 4, 3, -1) if not best else ():      # one of the two known
                a, r = w[:k], w[k:]
                if a in FORMS and re.match("[^aeiouy]{1,3}[aeiouy]|uit|aan|op|over|onder", r) and re.search("[aeiouy].*[^aeiouy]", r) and not NO_REST.match(r) and a[-1] != r[0]:
                    x = cut(r)
                    if len(x) > 1 or a[-1] == "s" and r[0] not in "tpn":
                        best = (a, r)
                        break
                if r in FORMS and len(r) > 4 and re.search("[aeiouy]", a) and a[-1] not in "aiouy" and not (a[-1] == "e" and a[-2] in "aeiouy") and (r[0] not in "aeiou" or a[-1] in "sgdkt"):
                    best = (a, r)
                    break
        if best:
            return cut(best[0]) + cut(best[1])
        if w[-1] == "s" and w[:-1] in AS:
            return (w,)
    return (w,)


ONSET = re.compile("(sch[r]?|s[ptk][rl]|s[ptkmnlfc]|[pbtdkgcfv][rlw]|v[rl]|w[r]|k[nw]|gn|kn|[tdz]w|th|ch|ph|q|sj|tj|str|spr|spl|[bcdfghjklmnprstvwxyz])?[aeiouyïëüö]")
KEEPS = {f: re.compile(x) for f, x in (y.split("=", 1) for y in """ver=(ti[ckst]|sie|s?e?$|on(?!t)|te[bx]|mont|sus|sail|nis|mi[cl]|ger|a(?!nder|ntw|nker|rm|f|cht|deme)|di$|meer|b[ae]|ven$|zen$|ve$|der|re|ren|rek|st$|f|g$)
ge=(n[ei][^kr]|ne|nu[^t]|nocid|noom|not$|o(?!or|efen|ogst|pend|pereer)|n$|ra[ln]|rm|sti|ll|nr|or|mini|mma|lat|lei?$|isha|ving|vel|st$|vers?$|ven|zel$|den$|rard|ber|tt|rald)
be=(i|ke[nr]s?$|ta$|lg|ll|tty|iro|nin|ch|rl|rn|zi[gn]|vers?$|ndi|dr?e$|u|o(?!or|og|ef)|a(?!m|a[mn]|dem|ntw|ngst|cht)|e|ter|zems?$|nen$|ren$|ven$|de$|den$|ethov|th|v?er$|ca|sten?$|k$|d$|t$|s$|l$|n$)
er=(?!([vkf]a|ken|voer|op$|in$|aan$|uit$|k))
ont=(ar|$)""".splitlines())}


def prefixed(w: str) -> str:
    """The unstressed first part ver-, ge-, be-, ont-, er- of a word, or ""."""
    m = re.match("ver|ont|be|ge|er", w)
    if not m or w in WHOLE:
        return ""
    f, r = m[0], w[m.end():]
    if not ONSET.match(r) or not has_full_vowel(r) or KEEPS[f].match(r):
        return ""
    if f in ("ge", "be") and r[0] in "aeiouy" and not re.match("(a.*eerd(e|en)?|oor.*|oog.*|am.*|ant.*|angst.*|acht.*|adem.*|aa.*|oe.*|opend.*|opereer.*)$", r):
        return ""
    return f


@functools.lru_cache(maxsize=20000)
def _e(p: str, i: int, first: bool, open_: bool) -> str:
    """The letter e at p[i]: schwa, eː or ɛ."""
    r = p[i + 1:]
    if first:
        return "eː" if open_ else "ɛ"
    if not r:
        return "ə"
    if re.fullmatch("(n|r|l|m|s|ns|rs|ls|ms|nd|nde|nden|nds|rd|rde|rden|rt|rts|ld|lde|lden|lt|md|mde|mt|st|ste|sten|rst|rste|rsten|rnd|rns|rn|lend|lende|nen|nend|nt|re|ren|le|len|ne|me|men|ner|ler|lijk|lijke|n[- ].*|nis|nissen|laar|laars|naar|naars|ning|ningen|ling|lingen|ring|ringen|ker|rs?t?|lijks|lijkse|se|sen|rse|rige|lige|nige)", r):
        if r == "nt" and re.search("(m|d|i|g|c|s|r|l|t)$", p[:i]) and re.search("(cent|ment|dent|sent|ient|gent|lent|rent|nent|tent|vent)$", p) and re.search("[aiou]", p[:i]):
            return "ɛ"
        if r in ("ren", "rend", "rende", "ring", "ringen"):
            return "ə" if NATIVE_ER.search(p) or re.search("(nn|mm|dd|kk|gg|bb|tt|ll?st|ch?t|ij.|ou.|ui.|oe.)er(en|end|ing)", p) else "eː"
        if r in ("le", "len") and re.search("([ioëu]|ion|tur|gin|min|dustri|tr|ctu)$", p[:i]) and re.search("[aiou].*[aiou]", p[:i]) or r[:2] == "le" and re.search("(ment|ident|anti)$", p[:i]) or r in ("se", "sen") and re.search("[aiou].*n$|pe?$", p[:i]) and p[i - 1:i + 1] != "ee":
            return "eː"
        if r in ("st", "sten") and re.search("(prot|inter|ork|kar|cont|arr|man)$", p[:i]):
            return "ɛ"
        return "ə"
    if r == "s" and re.search("..ar$|...er$", p[:i]) and len(p) > 6 and not re.search("(ma|ca|sca)res$|meres$", p):
        return "ɛ"
    if r == "rij":
        return "ə"
    if open_:
        return "ə" if re.match("(l|n|r|k|d|t)(e|i|aa)", r) and not re.search("[iuo]$", p[:i]) and re.match("(l|n|r)(e|i[ns]g?|aa)", r) else "eː"
    if re.match("(nd|st|rd|ld|ns|rs|ls|rl|nl|nh|rh|lh|rb|nb|rw|rz|nz|lst|rn[ei])(e|i|a|o|$)", r) and not re.match("nd[ao]|ns[aoi]|st[aoi]|rs[aoi]|rna|rb[ei]|ns[e]$|rd[ao]", r):
        return "ə"
    return "ɛ"


@functools.lru_cache(maxsize=20000)
def read(p: str, start: bool = True, last: bool = True) -> str:
    """One part in broad sounds."""
    x = AS.get(p)
    if x is None and p[-2:] == "'s" and p[:-2] in AS:
        x = AS[p[:-2]] + "s"
    if x is None and p[-1:] == "s" and len(p) > 3 and p[:-1] in AS:
        x = AS[p[:-1]] + "s"
    if x is not None:
        if x[0] == "/":
            return x[1:]
        p = x
    fixed = {"ver": "vɛr", "be": "bə", "ge": "ɣə", "heid": "hɛit", "heden": "heːdən", "lijk": "lək", "je": "jə", "tje": "tjə", "jes": "jəs", "tjes": "tjəs", "achtig": "ɑxtəx", "achtige": "ɑxtəɣə", "her": "hɛr"}
    if p in fixed and x is None:
        return fixed[p]
    p = re.sub("([aiouy])['’]s$", lambda m: {"y": "ie"}.get(m[1], m[1] * 2) + "s", p) if len(p) > 3 else p
    p = re.sub("iis$", "ies", p).replace("é", "ee").replace("eee", "ee")
    p = p.replace("ĳ", "ij").replace("'", "").replace("’", "").replace("`", "")
    p = re.sub("(?<=[aeiouy])([ëïüö])", lambda m: "." + "eiuo"["ëïüö".index(m[1])], p).translate(FLAT)
    p = p.replace("ö", "eu").replace("ø", "eu").replace("ü", "u").replace("œ", "eu").replace("æ", "ae")
    out: list[str] = []
    i, n, seen = 0, len(p), 0

    def vowel(s: str) -> None:
        nonlocal seen
        if out and out[-1] and out[-1][-1] in VOWEL + "ː" and s[0] in VOWEL and not out[-1].endswith(("j", "w")):
            out.append("(j)" if out[-1] in ("iː", "I", "eː", "ɛi") else ".")
        out.append(s)
        seen += 1
    while i < n:
        c, rest = p[i], p[i:]
        if c == ".":
            i += 1
            continue
        if c == "ə":
            vowel("ə"); i += 1
            continue
        if c in "aeiou" or c == "y" and not (i + 1 < n and p[i + 1] in "aeiou" and (i == 0 or p[i - 1] in "aeiou")):
            # endings
            if seen and re.match("ij(k|ks|kst|kste|ke|ken|ker|kere|kheid|kse)$", rest) and p[i - 1] == "l":
                vowel("ə"); i += 2
                continue
            if seen and re.match("ig(e|en|er|ere|ers|s|st|ste|sten|d|de|den|t|ing|ingen|end|ende|heid)?$", rest):
                vowel("ə"); i += 1
                continue
            m = re.match("isch(e|en|er|st|ste)?$", rest)
            if m and seen:
                vowel("iː"); out.append("s"); i += 4
                continue
            if re.match("ages?$", rest) and seen >= 1 and i > 0 and (seen >= 2 or re.match("gar|mas|bag|eta|pas|mon|dos|col|sab|lek", p)):
                vowel("aː"); out.append("ʒ"); i += 2
                continue
            if rest.startswith("ie") and (rest[2:4] == ".e" or rest[2:3] in ("u", "e") and rest[2:4] != "uw"):       # knieën; milieu, officieel
                vowel("iː"); i += 2 if rest[2:3] == "." else 1
                continue
            if rest.startswith("iee") or c == "i" and re.match("i(eus|euz|eur)", rest):
                vowel("I"); i += 1
                continue
            for g, s in MULTI:
                if rest.startswith(g):
                    if g == "ui" and i and p[i - 1] == "q" :
                        continue
                    vowel(s); i += len(g)
                    break
            else:
                m = re.match("[^aeiouyə.]*", p[i + 1:])
                k, after = m[0], p[i + 1 + m.end():]
                open_ = not k and not after or bool(after) and (len(k) <= 1 and k != "x" or bool(OPEN_CLUSTER.fullmatch(k)) and k not in ("ch",) or k in ("th", "ph"))
                if after == "." or after.startswith("."):
                    open_ = len(k) <= 1
                if c == "e":
                    vowel(_e(p, i, seen == 0, open_))
                elif c == "y" and k and not open_:
                    vowel("ɪ")
                else:
                    vowel((LONG if open_ else SHORT)[c])
                i += 1
            continue
        if c == "y":
            out.append("j"); i += 1
            continue
        # consonants
        prev = p[i - 1] if i else ""
        if c == "t" and i and re.match("ti(es?$|o[^eu]|a|\\.e|eel|ele|eus|euz|um$)", rest) and prev != "s":
            out.append("s" if prev in "ckpx" else "ts")
            i += 1
            continue
        if c == "c" and rest[:2] not in ("ch", "ck"):
            if rest[1:2] and rest[1] in "eiy":
                if prev != "s":
                    out.append("s")
            elif rest[:2] == "cc" and rest[2:3] and rest[2] in "eiy":
                out.append("ks"); i += 1
            elif rest[:2] == "cc":
                out.append("k"); i += 1
            else:
                out.append("k")
            i += 1
            continue
        if rest[:2] == "ch" and re.match("ch(e|es)$", rest) and seen >= 2:
            out.append("ʃ"); i += 2
            continue
        if c == "s" and i and i + 1 < n and prev in "aeiou" and p[i + 1] in "aeiou" and (i < 2 or p[i - 2] not in "aeiou") and not re.match("s(e|en)$", rest) and out[-1] in LONG.values():
            out.append("z"); i += 1
            continue
        if rest[:2] == "ng" and re.match("ng(o|a|r|u)", rest) and seen:
            out.append("ŋɣ"); i += 2
            continue
        for g, s in CONS:
            if rest.startswith(g):
                out.append(s); i += len(g)
                break
        else:
            if c.isalpha() and c.isascii():
                out.append(c)
            i += 1
        if i < n and p[i] == p[i - 1] and p[i] not in "aeiouyc":
            i += 1
    return "".join(out)


def sounds(s: str) -> list[str]:
    return [m[0] if not m[1] else "(" + m[1] + ")" for m in SOUND.finditer(s)]


def voice(parts: list[str]) -> list[str]:
    """Join the parts: final devoicing, voicing before b and d, v z ɣ dull after a dull sound, doubles once."""
    out: list[str] = []
    for p in parts:
        q = sounds(p)
        k = len(q)
        while k and q[k - 1] in DULL:                       # the end of a part is voiceless
            k -= 1
            q[k] = DULL[q[k]]
        if p in ("jə", "jəs") and out and out[-1] == "s":    # huisje
            out[-1] = "ʃ"
            del q[0]
        if out and q and out[-1][-1] in VOWEL + "ː" and q[0][0] in VOWEL:
            out.append(".")
        out += q
    for i in range(len(out) - 1, 0, -1):                    # dull before dull
        a, b = out[i - 1], out[i]
        if b in VOICED and a in DULL:
            out[i - 1] = DULL[a]
    for i in range(1, len(out)):
        a, b = out[i - 1], out[i]
        if a in VOICED and b in ("b", "d"):
            out[i - 1] = VOICED[a] + "|" + a
            if i > 1 and out[i - 2] in VOICED:
                out[i - 2] = VOICED[out[i - 2]] + "|" + out[i - 2]
        elif a in VOICED and b in ("v", "z", "ɣ"):
            out[i] = DULL[b]
    keep: list[str] = []
    for i, a in enumerate(out):
        if keep and a == keep[-1] and a[0] not in VOWEL and a != ".":
            continue
        if keep and keep[-1][0] == a[0] and "|" in keep[-1]:
            keep[-1] = a
            continue
        keep.append(a)
    return keep


AFTER_LETTERS = frozenset("s tje tjes er en".split())
UNITS = {"km": "kilometer", "km2": "vierkante kilometer", "m2": "vierkante meter", "kg": "kilo", "cm": "centimeter", "mm": "millimeter", "m": "meter", "kilometer": "kilometer", "mijl": "mijl", "mbit": "megabit",
         "mb": "megabyte", "mi": "mijl", "l": "liter"}
PER = {"u": "per uur", "uur": "per uur", "h": "per uur", "s": "per seconde", "sec": "per seconde", "min": "per minuut"}
# English sounds in the mouth of a Dutch speaker.
ENGLISH_AS = {"ɹ": "r", "l̴": "l", "ɜ˞": "œr", "ə˞": "ər", "eɪ": "eː", "oʊ": "oː", "aɪ": "ɑj", "aʊ": "ɑu", "ɔɪ": "ɔj", "i": "iː", "u": "uː", "ʊ": "uː", "w": "ʋ", "θ": "t", "ð": "d", "æ": "ɛ",
              "a": "ɑ", "o": "ɔ", "əa": "ɑ", "əo": "ɔ", "əi": "ɪ", "əu": "ʏ", "ʌ": "ʏ"}
ORDINAL = {"een": "eerste", "één": "eerste", "twee": "tweede", "drie": "derde", "vier": "vierde", "vijf": "vijfde", "zes": "zesde", "zeven": "zevende", "acht": "achtste", "negen": "negende"}


def ordinal(w: str) -> str:
    """The ordinal of a number word: achttien, achttiende; vierentwintig, vierentwintigste."""
    return ORDINAL.get(w) or w + ("ste" if re.search("(tig|honderd|duizend|joen|jard)$", w) else "de")


class Dutch(RuleG2P):
    lang = "nl"
    SIGN = {"&": "en", "=": "is", "+": "plus", "¥": "yen"}
    UNIT = {"mi": "mijl", "mph": "mijl per uur", "USD": "dollar", "mi2": "vierkante mijl", "mm2": "vierkante millimeter", "cm2": "vierkante centimeter"}
    SHORT = {"mr": "meester", "prof": "professor", "drs": "doctorandus", "ir": "ingenieur", "ca": "circa", "blz": "bladzijde", "nl": "namelijk", "resp": "respectievelijk", "excl": "exclusief", "incl": "inclusief",
             "evt": "eventueel", "ong": "ongeveer", "min": "minuten", "sec": "seconden", "st": "sint", "tel": "telefoon", "d.w.z": "dat wil zeggen", "o.a": "onder andere", "m.b.t": "met betrekking tot",
             "i.p.v": "in plaats van", "t.o.v": "ten opzichte van", "n.a.v": "naar aanleiding van", "a.u.b": "alstublieft", "z.o.z": "zie ommezijde", "e.d": "en dergelijke", "v.chr": "voor christus",
             "jr": "junior", "sr": "senior", "etc": "etcetera", "nr": "nummer", "n.chr": "na christus", "t.e.m": "tot en met", "a.s": "aanstaande", "jl": "jongstleden", "m.a.w": "met andere woorden", "b.v": "bijvoorbeeld", "p.s": "p s", "i.v.m": "in verband met"}
    WORDS = frozenset("nl min st tel ong ir ca".split())
    CLITIC = {"t": "'t", "n": "'n", "k": "'k", "m": "'m"}

    def number(self, digits: str) -> list[str] | None:
        if digits == "1,5":
            return ["anderhalf"]
        if re.fullmatch("1[1-9][0-9][0-9]", digits):        # 1998: nineteen (hundred) ninety-eight
            out = super().number(digits[:2]) + ["honderd" if digits[2:] == "00" else "(honderd)"] + (super().number(digits[2:]) if digits[2:] != "00" else [])
        else:
            out = super().number(digits)
        return out and ["één" if w == "een" and out[k + 1:k + 2] not in (["miljoen"], ["miljard"]) else w for k, w in enumerate(out)]

    def _tokens(self, text: str) -> list:
        out = []
        for t in super()._tokens(text):                     # short forms with dots inside: d.w.z.
            out.append(t)
            for k in range(min(4, len(out)), 1, -1):
                a, b = out[-k][1][0], t[1][1]
                if text[a:b].lower() in self.SHORT:
                    out[-k:] = [(text[a:b], (a, b), self.SHORT[text[a:b].lower()].split())]
                    break
        out = names.rates(self._clock(self._ordinals(out, text), text), text, UNITS, PER, "bij", {"1/2": "een half", "1/3": "een derde", "1/4": "een kwart", "1/5": "een vijfde", "2/3": "twee derde", "3/4": "drie kwart"})
        return names.marked(out, text, lambda w: w in AS or w in PARTS or w in FORMS, AFTER_LETTERS, frozenset(["een"]))

    @staticmethod
    def _ordinals(toks: list, text: str) -> list:
        """18e and 20ste are ordinals: achttiende, twintigste; and Elizabeth II."""
        out = []
        for t, (a, b), ws in toks:
            m = re.fullmatch("(e|de|ste)(-.+)?", t.lower())
            if m and out and out[-1][0].isdigit() and out[-1][1][1] == a and out[-1][2]:
                p, (c, _), said = out[-1]
                out[-1] = (p + t, (c, b), said[:-1] + [ordinal(said[-1])] + [x for x in (m[2] or "").split("-") if x])
                continue
            n = names.roman(t) if out else 0
            if n:
                said = _count.count(n, "nl")[0].split()
                ws = ["twee"] if out[-1][0].upper() in ("WO", "WERELDOORLOG") and n == 2 else ["de", *said[:-1], ordinal(said[-1])]
            out.append((t, (a, b), ws))
        return out

    def _clock(self, toks: list, text: str) -> list:
        """8.46 uur is said "acht uur zesenveertig", 11.00 lokale tijd "elf uur lokale tijd"."""
        out, k = [], 0
        while k < len(toks):
            t, (a, b), ws = toks[k]
            m = re.compile(r"([01]?\d|2[0-4])([.:])([0-5]\d)(?![\d:.,]*\d)( uur\b)?( ?(?:lokale|plaatselijke|utc|gmt|cet|est)\b)?", re.I).match(text, a) if t[:1].isdigit() else None
            if m and text[a - 1:a] not in (":", ".", ",") and (m[2] == ":" or m[4] or m[5]):
                end = m.end(4) if m[4] else m.end(3)
                mins = self.number(str(int(m[3]))) if int(m[3]) else []
                out += [(m[1], (a, m.end(1)), self.number(str(int(m[1])))), (text[m.start(3):end], (m.start(3), end), ["uur", *mins])]
                while k < len(toks) and toks[k][1][0] < end:
                    k += 1
                continue
            out.append((t, (a, b), ws))
            k += 1
        return out

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        if word[-1:] == "~":                                # an English name
            q = names.said(word[:-1], ENGLISH_AS)
            return spell_ways(voice([re.sub("ɑ$", "aː", q)]), word, after)
        if "=" in word:                                     # letters: "tv=s"
            a, _, e = word.partition("=")
            return spell_ways(voice([NAMES[c] for c in a] + ([{"s": "s", "tje": "tʃə", "tjes": "tʃəs", "er": "ər", "en": "ən"}[e]] if e else [])), word, after)
        w = word.replace("’", "'").replace("‘", "'")
        w = re.sub("(?<=t)yp(?=(t|te|ten)?$)", "iep", w)         # typ, getypt
        w = self.CLITIC.get(w, w)
        if w == "(honderd)":                                # left out in most years, said in "1550 euro"
            return ["(ɦ)(ɔ)(n)(d)(ə)(r)(t)"]
        if w == "s" and re.match("morgens|ochtends|middags|avonds|nachts|zomers|winters|maandags|zondags|gravenhage", after):
            return ["s"]
        if w in AS:
            parts = [w]
        else:
            parts = [c for h in w.split("-") if h for c in cut(h)]
        q = []
        for p in parts:                                     # a part with no vowel is said by its letters
            if p not in AS and "'" not in p and (p in SPELLED or not re.search(f"[{LETTER}]", p)) or len(p) == 1 and p != "u":
                q += [AS[p][1:] if p in AS else NAMES.get(c, "") for c in (p if p not in AS else p[:1])]
            else:
                q.append(read(p))
        q = voice([x for x in q if x])
        return spell_ways(q, w, after)


# the ways a sound is said, whatever stands around it
WAYS_OF = {
    "ɛi": ["ɛ͡j", "ɛ͡ɪ", "ɛ͡j͡ɪ"], "œy": ["œ͡ɥ", "œ͡ʏ", "œ͡y"], "ɑu": ["ɑ͡w", "a͡w", "ɑ͡w͡ʏ"], "iː": ["iː", "i"], "I": ["iː", "i", "ɪ"], "r": ["r", "ʀ", "ɾ"], "yː": ["yː", "y"], "uː": ["uː", "u"],
    "aː": ["aː", "ɑː"], "v": ["v", "f"], "z": ["z", "s"], "ɣ": ["ɣ", "x"], "ʋ": ["ʋ", "v"], "w": ["w", "v", "ʋ"], "øː": ["øː", "øʏ"], "ʒ": ["ʒ", "ʃ"],
}
# short forms of little words
WEAK = {"een": [(0, ["ə", "eː", "ɛ", "e"])], "het": [(0, ["(h)"]), (1, ["ɛ", "ə"])], "hij": [(0, ["(h)"]), (1, ["ɛ͡j", "iː", "ɛ͡ɪ"])], "hem": [(0, ["(h)"]), (1, ["ɛ", "ə"])],
        "haar": [(0, ["(h)"]), (1, ["aː", "ɑː", "ə"])], "hun": [(0, ["(h)"])], "ik": [(0, ["ɪ", "ə"])], "er": [(0, ["ɛ", "ə"])], "zijn": [(1, ["ɛ͡j", "ə", "ɛ͡ɪ"])], "mijn": [(1, ["ɛ͡j", "ə", "ɛ͡ɪ"])],
        "is": [(0, ["ɪ", "ə"])], "en": [(0, ["ɛ", "ə"])], "voor": [(1, ["oː", "ɔː", "ə"])]}
NASAL = {"p": "m", "b": "m", "m": "m", "k": "ŋ", "g": "ŋ", "ɣ": "ŋ", "x": "ŋ"}


def spell_ways(q: list[str], w: str, after: str) -> list[str]:
    """Every sound with the ways it is said here, as up to four pronunciations of the whole word."""
    n, slots = len(q), []
    nxt = first_sound(after)
    for i, a in enumerate(q):
        x, y, z = q[i - 1] if i else "", q[i + 1] if i + 1 < n else "", q[i + 2] if i + 2 < n else ""
        s = list(WAYS_OF.get(a, ())) or a.split("|")
        if a == "ə":
            if y in ("x", "ɣ"):
                s = ["ə", "ɪ", "i"]
            elif y == "k" and x == "l":
                s = ["ə", "ɛ͡j", "ɛ"]
            elif not y or z and z[0] in VOWEL:
                s = ["ə", "eː", "ɛ"]
            else:
                s = ["ə", "ɛ"]
        elif i == n - 1:                                    # the last sound leans on the next word
            if a == "n" and x == "ə" and n > 2:
                s = ["(n)"]
            elif a == "n" and nxt in NASAL:
                s = ["n", NASAL[nxt]]
            elif a == "t" and x in VOICED and nxt and nxt[0] not in VOWEL and nxt != "h":
                s = ["(t)", "d"]
            elif a in VOICED and nxt and (nxt in "bd" or nxt[0] in VOWEL):
                s = [a, VOICED[a]]
        elif a == "b" and i and y and y in "rl":
            s = ["b", "p"]
        elif a == "s" and x == "t" and y == "I" and z == "(j)":
            s = ["(s)"]
        elif a == "n" and y in NASAL:
            s = ["n", NASAL[y]]
        slots.append(s)
    if w in WEAK:
        for i, s in WEAK[w]:
            slots[i] = s
    k = max(map(len, slots), default=0)
    return ["".join(s[j] if j < len(s) else s[0] for s in slots) for j in range(k)]


@functools.lru_cache(maxsize=20000)
def first_sound(w: str) -> str:
    """The first sound of the next word."""
    if not w:
        return ""
    p = cut(re.split("[-‐‑]", w)[0] or w)[0]
    return (sounds(read(p)) or [""])[0]


def build() -> Dutch:
    return Dutch()
