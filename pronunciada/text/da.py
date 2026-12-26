"""Danish text front-end: Standard Danish as spoken in and around Copenhagen, read aloud.

Spelling rules, no dictionary. A word is read in this order: the table of irregular words, an
irregular stem with a regular ending, a compound of known parts, and the letter rules. Danish
weakens its consonants after a vowel, so most rules ask first whether a letter opens a stressed
syllable: there p t k b d g are stops; after a vowel d is the soft ð, v a w, r a vowel, g a glide
or silent, and p t k sound like b d g. The stød (creak) is not written: it is not a sound of its own.
"""
from __future__ import annotations

import functools
import re

from . import _eu_common as C
from ._rules import RuleG2P

_V = "aeiouyæøå"
_FOLD = str.maketrans({"ä": "æ", "ö": "ø", "ü": "y", "à": "a", "á": "a", "â": "a", "ã": "a", "é": "e", "è": "e", "ê": "e",
                       "ë": "e", "í": "i", "î": "i", "ï": "i", "ó": "o", "ò": "o", "ô": "o", "õ": "o", "ú": "u", "û": "u",
                       "ç": "s", "ñ": "n", "š": "s", "č": "c", "ž": "s", "ð": "d", "þ": "t"})


def _table(text: str) -> dict[str, tuple[str, ...]]:
    """"word=ipa" entries; several words before the =, several pronunciations after it, with "|"."""
    out = {}
    for item in text.split():
        words, _, ipa = item.partition("=")
        for w in words.split("|"):
            out[w] = tuple(ipa.split("|"))
    return out


# Words the rules get wrong, above all the short frequent ones.
WORDS = _table("""
i=i mig=mɑj dig=dɑj sig=sɑj den=dɛn dem=dɛm en=en
til=te|tel på=pɔ|pɔː fra=fʁɑ om=ʌm har=hɑ|hɑː ha=hæ han=han hun=hun
ham=hɑm vi=vi du=du hvad=va|vað hvem=vɛm hver=vɛɐ|vɛːɐ hvert=vɛɐt hvis=ves hvilken=velkən hvilket=velkəð hvilke=velkə
hvor=vɒː|vɔɐ hvorfor=vɒfʌ|vɔɐfʌ hvordan=vɒdan|vɔɐdan hvornår=vɒnɒː hvoraf=vɔɐæː hvorvidt=vɔɐvit hvorpå=vɔɐpɔː når=nɒ|nɒː nu=nu da=da
her=hɛɐ herfra=hɛɐfʁɑ derfra=dɛɐfʁɑ derfor=dɛɐfʌ dermed=dɛɐmɛð derefter=dɛɐɛftɐ derudover=dɛɐuðɒwɐ deraf=dɛɐæː
deres=dɛːɐs|dɛɐəs dets=dets dens=dɛns hans=hans hendes=henəs hende=henə vores=vɒːɐs|vɔɐəs vor=vɒː os=ʌs
min=min din=din sin=sin mit=mit dit=dit sit=sit mine=miːnə dine=diːnə sine=siːnə ikke=eɡə|eɡ ej=ɑj nej=nɑj ja=ja jo=jo
men=mɛn mens=mɛns end=ɛn endnu=enu|ɛnu enten=ɛntən hverken=vɛɐkən kun=kɔn også=ʌsə|ʌsɔ over=ɒwɐ|ʌwɐ under=ɔnɐ
mellem=mɛləm|mɛlm imellem=imɛləm gennem=ɡɛnəm igennem=iɡɛnəm imod=imoð hos=hos uden=uːðən|uðən inden=enən ind=en ud=uð op=ʌp|ʌb ned=neð
være=vɛːɐ|vɛːʁə været=vɛːɐð|vɛːʁəð værende=vɛːɐnə haft=haft
blevet=bleːəð|bleːvəð skal=skal|ska skulle=skulə|sku kan=kan|ka kunne=kunə|ku kunnet=kunəð vil=vel|ve ville=vilə|vil må=mɔ|mɔː måtte=mʌtə
gøre=ɡœːɐ gjort=ɡjoɐt gjorde=ɡjoːɐ gøres=ɡœːɐs får=fɒː|fɔːɐ fået=fɔːəð fik=fek går=ɡɒː gå=ɡɔː gået=ɡɔːəð gik=ɡik
givet=ɡiːəð|ɡiːvəð gav=ɡæː|ɡæːv givende=ɡiːvənə tager=tɑː|tæːɐ taget=tæːəð tog=to|toːw|tɔw toge=toːwə siger=siːɐ sige=siː|siːə
sagt=saɡt siges=siːəs ser=seɐ|seːɐ se=se|seː så=sʌ|sɔ set=set står=stɒː stå=stɔː stod=stoð|stoːð stået=stɔːəð kommer=kʌmɐ komme=kʌmə kommet=kʌməð kom=kʌm
mere=meːɐ|meːʁə mest=mest meste=mestə meget=mɑːð|mɑjəð|maːəð mange=mɑŋə flere=fleːɐ|fleːʁə flest=fleːst|flest fleste=fleːstə|flestə få=fɔ|fɔː færre=fɛːɐ|fɛʁə
nogen=noːən|noːwən|noːn noget=nɔːəð|nɔːð|noːwəð nogensinde=noːənsenə andet=anəð|anð andre=andʁɐ|ɑndʁɐ alle=alə alt=alt al=al
denne=dɛnə dette=dɛtə disse=disə sådan=sʌdan|sɔdan sådanne=sʌdanə sådant=sʌdant samme=sɑmə uanset=uansɛt selvom=sɛlʌm selv=sɛl selve=sɛlvə
to=toː tre=tʁɛː|tʁeː fire=fiːɐ|fiːʁə fem=fɛm seks=sɛks syv=syw|syːv otte=ɔːtə|ʌtə ni=niː ti=tiː elleve=ɛlvə tolv=tʌl tretten=tʁatən fjorten=fjoɐtən femten=fɛmtən
seksten=sɑjstən sytten=søtən atten=atən nitten=netən tyve=tyːvə tredive=tʁaðvə|tʁɛðvə fyrre=fœːɐ|fœʁə halvtreds=haltʁɛs|haltʁas tres|treds=tʁɛs|tʁas halvfjerds=halfjɛɐs
firs=fiɐs halvfems=halfɛms hundrede=hunɐð|hunʁəðə|hunʁəð hundreder=hunɐðɐ|hunʁəðɐ tusind=tuːsən|tusən tusinder=tuːsənɐ tusinde=tuːsənə første=fœɐstə først=fœɐst anden=anən|an
tredje=tʁɛðjə fjerde=fjɛːɐ femte=fɛmtə sjette=ʃɛːtə|ʃɛtə syvende=syːvənə ottende=ʌtənə niende=niːənə tiende=tiːənə million=miljoːn millioner=miljoːnɐ
dag=dæː|dæːj dage=dæːə|dæːjə|dæː dagen=dæːən|dæːjən dagene=dæːənə dagens=dæːəns|dæːjəns daglig=dɑwli dagligt=dɑwlit daglige=dɑwliːə idag=idæː mandag=manda|mandæː tirsdag=tiɐsda|tiɐsdæː onsdag=ɔnsda|ʌnsdæː torsdag=tɒːsda|tɒːsdæː
fredag=fʁɛda|fʁɛdæː lørdag=lœɐda|lœɐdæː søndag=sœnda|sœndæː ugen=uːən uge=uːə|uː uger=uːɐ ugentlig=uːəntli år=ɒː året=ɒːəð årene=ɒːənə årets=ɒːəðs årlig=ɒːli årlige=ɒːliːə årligt=ɒːlit
januar=januɑː februar=febʁuɑː marts=mɑːts april=apʁil maj=mɑj juni=juːni juli=juːli august=ɑwɡɔst september=sɛptɛmbɐ oktober=ʌktoːbɐ november=novɛmbɐ 
danmark=danmɑːk dansk=dansk danske=danskə danskere=danskɐ københavn=køpənhɑwn sverige=svɛɐi|svɛɐiə norge=nɒːwə|nɒːɡə norsk=nɒːsk norske=nɒːskə tyskland=tysklan tysk=tysk tyske=tyskə england=ɛŋlan engelsk=ɛŋəlsk
engelske=ɛŋəlskə frankrig=fʁɑŋkʁi fransk=fʁɑnsk franske=fʁɑnskə europa=œwʁoːpa|œwʁopa europæisk=œwʁopɛːisk europæiske=œwʁopɛːiskə amerika=ameːʁika afrika=afʁika|ɑːfʁika asien=æːɕən australien=ɑwstʁɑːliən
kina=kiːna japan=jæːpan indien=endiən rusland=ʁuslan italien=itæːljən spanien=spæːnjən usa=uɛsa|uːɛsæː eu=eːuː fn=ɛfɛn tv=teːveː cd=seːdeː dvd=deːveːdeː pc=peːseː id=iːdeː bbc=beːbeːseː the=də|ðə of=ʌv|əv and=ænd|ɛn
new=njuː york=jɒːk paris=pɑʁiːs london=lʌndʌn
mennesker=mɛnəskɐ|mɛnskɐ menneske=mɛnəskə|mɛnskə menneskelig=mɛnəskəli menneskelige=mɛnəskəliːə mand=man mænd=mɛn manden=manən kvinde=kvenə kvinder=kvenɐ børn=bœɐn barn=bɑːn barnet=bɑːnəð børnene=bœɐnənə
dreng=dʁaŋ far=fɑː fader=fæːðɐ moder=moːðɐ bror=bʁoɐ søster=søstɐ søn=sœn datter=datɐ forældre=fʌɛldʁɐ|fɒɛldʁɐ ven=vɛn venner=vɛnɐ hr=hɛɐ fru=fʁu kone=koːnə konge=kʌŋə kong=kʌŋ
god=ɡoːð|ɡoð gode=ɡoːðə|ɡoːə godt=ɡʌt ny=nyː nye=nyːə nyt=nyt nyere=nyːɐ gammel=ɡɑməl gamle=ɡɑmlə gammelt=ɡɑməlt stor=stoɐ|stoːɐ store=stoːɐ|stoːʁə stort=stoɐt større=stœːɐ|stœʁə størst=stœɐst
lille=lilə lidt=let|lit bedre=bɛðʁɐ|beðʁɐ bedst=bɛst bedste=bɛstə værre=vɛːɐ|vɛʁə værst=vɛɐst mindre=mendʁɐ mindst=menst mindste=menstə ældre=ɛldʁɐ ældste=ɛlstə yngre=øŋʁɐ høj=hʌj højt=hʌjt højere=hʌjɐ
højeste=hʌjəstə højst=hʌjst høje=hʌjə længere=lɛŋɐ længst=lɛŋst længe=lɛŋə lang=lɑŋ langt=lɑŋt lange=lɑŋə langsom=lɑŋsʌm lige=liːə|liː ligesom=liːəsʌm|liːsʌm ligeså=liːəsʌ
ung=ɔŋ unge=ɔŋə tung=tɔŋ tunge=tɔŋə hård=hɒː hårdt=hɒːt hårde=hɒːɐ lav=læːv|læːw lave=læːvə|læːwə lavet=læːvəð laver=læːvɐ|læːwɐ lavt=læːvt lavere=læːvɐ
vej=vɑj vejen=vɑjən veje=vɑjə vejr=vɛɐ vejret=vɛːɐð øje=ʌjə øjne=ʌjnə øjeblik=ʌjəblek øjeblikket=ʌjəblekəð ø=øː øen=øːən øer=øːɐ øerne=øːɐnə nøgle=nʌjlə bog=bɔːw|bɔw bøger=bøːɐ|bøːwɐ sprog=spʁɔw sproget=spʁɔːwəð by=byː byen=byːən byer=byːɐ byens=byːəns byerne=byːɐnə
sted=stɛð stedet=stɛːðəð|stɛðəð steder=stɛːðɐ|stɛðɐ steds=stɛðs land=lan landet=lanəð lande=lanə landene=lanənə verden=vɛɐdən verdens=vɛɐdəns jord=joɐ jorden=joːɐn|joɐən jordens=joːɐns ordet=oːɐð hoved=hoːəð|hoːð hovedet=hoːəð|hoːðəð
hovedstad=hoːəðstað hovedstaden=hoːəðstæːðən hovedsagelig=hoːəðsæːəli hovedsageligt=hoːəðsæːəlit tid=tið|tiːð tiden=tiːðən tider=tiːðɐ tidlig=tiðli tidligt=tiðlit tidlige=tiðliːə tidligere=tiðliːɐ tidligst=tiðlist
sag=sæː|sæːj sagen=sæːən sager=sæːɐ morgen=mɒːɒn|mɒːn|mɒːwən morgenen=mɒːnən aften=ɑftən aftenen=ɑftənən nat=nat natten=natən middag=meda hjem=jɛm hjemme=jɛmə hjælp=jɛlp hjælpe=jɛlpə hjælper=jɛlpɐ hjalp=jalp hjul=juːl
arbejde=ɑːbɑjdə arbejder=ɑːbɑjdɐ arbejdet=ɑːbɑjdəð arbejdere=ɑːbɑjdɐ arbejdede=ɑːbɑjdəðə dele=deːlə del=deːl hel=heːl hele=heːlə helt=heːlt sidste=sistə sidst=sist siden=siːðən|siðən side=siːðə sider=siːðɐ
måde=mɔːðə måden=mɔːðən måder=mɔːðɐ måske=mʌskeː|mɔskeː aldrig=aldʁi altid=altið|alti ofte=ʌftə næsten=nɛstən næste=nɛstə næppe=nɛpə igen=iɡɛn sammen=sɑmən tilbage=telbæːə tilbud=telbuð langs=lɑŋs igang=iɡɑŋ dog=dʌw|dɔw nok=nʌk
samt=sɑmt især=isɛɐ bare=bɑːɑ|bɑːɐ snart=snɑːt stadig=stæːði|stæːdi allerede=aləʁɛːðə|aləʁeːðə nemlig=nɛmli egentlig=eːəntli eget=ɑjəð|eːəð egen=ɑjən|eːən egne=ɑjnə ellers=ɛlɐs dengang=dɛnɡɑŋ omkring=ʌmkʁɛŋ blandt=blant
rundt=ʁɔnt grund=ɡʁɔn bund=bɔn hund=hun hunde=hunə sund=sɔn mund=mɔn stund=stɔn pund=pun fuld=ful fuldt=fult fulde=fulə guld=ɡul skyld=skyl skyldes=skyləs kold=kʌl koldt=kʌlt holde=hʌlə holder=hʌlɐ holdt=hʌlt hold=hʌl holdet=hʌləð
finde=fenə finder=fenɐ findes=fenəs fandt=fant fundet=fɔnəð vand=van vandet=vanəð vind=ven blind=blen kende=kɛnə kender=kɛnɐ kendt=kɛnt kendte=kɛntə sende=sɛnə sender=sɛnɐ sendt=sɛnt ende=ɛnə ender=ɛnɐ inde=enə
synes=synəs syn=syːn sove=sɒwə|sʌwə sover=sɒwɐ skov=skɒw|skʌw lov=lɒw|lʌw loven=lɒwən love=lɒwə lover=lɒwɐ bruge=bʁuːə|bʁuː bruger=bʁuːɐ|bʁuːwɐ bruges=bʁuːəs brugt=bʁɔɡt brugte=bʁɔɡtə brug=bʁuː brugen=bʁuːən
største=stœɐstə nord=noɐ syd=syð øst=øst vest=vɛst nordlig=noɐli sydlig=syðli nordlige=noɐliːə sydlige=syðliːə
mål=mɔːl gang=ɡɑŋ gangen=ɡɑŋən penge=pɛŋə folk=fʌlk skole=skoːlə skoler=skoːlɐ hus=huːs huset=huːsəð huse=huːsə
hav=hɑw havet=hæːvəð|hɑwəð navn=nɑwn navne=nɑwnə havn=hɑwn liv=liw livet=liːwəð|liːvəð lever=leːvɐ|leːwɐ leve=leːvə|leːwə brev=bʁɛw
krig=kʁiː|kʁiːj krigen=kʁiːən|kʁiːjən verdenskrig=vɛɐdənskʁiː tidspunkt=tiðspɔŋt|tisbɔŋt punkt=pɔŋt nummer=nɔmɐ kunst=kɔnst kultur=kultuɐ kulturen=kultuːɐn natur=natuɐ naturen=natuːɐn naturlig=natuɐli naturligvis=natuɐliviːs
mulig=muːli muligt=muːlit mulige=muːliːə mulighed=muːliheð muligheder=muːliheːðɐ muligheden=muːliheːðən muligvis=muːliviːs forskellige=fʌskɛliːə|fɒskɛliːə forskellig=fʌskɛli forskelligt=fʌskɛlit forskel=fɒːskɛl
vigtig=veɡti vigtigt=veɡtit vigtige=veɡtiːə vigtigste=veɡtistə rigtig=ʁɛɡti rigtigt=ʁɛɡtit rigtige=ʁɛɡtiːə nødvendig=nøðvɛndi nødvendigt=nøðvɛndit nødvendige=nøðvɛndiːə nødvendigvis=nøðvɛndiviːs
færdig=fɛɐdi færdige=fɛɐdiːə heldig=hɛldi heldigvis=hɛldiviːs veldig=vɛldi gyldig=ɡyldi gyldigt=ɡyldit indisk=endisk indiske=endiskə
kilometer=kilomeːtɐ|kilomeɐ meter=meːtɐ kilo=kiːlo centimeter=sɛntimeːtɐ millimeter=milimeːtɐ procent=pʁosɛnt grader=ɡʁɑːðɐ grad=ɡʁɑːð euro=œwʁo dollar=dʌlɑ kvadrat=kvadʁɑːt klokken=klʌkən nul=nɔl komma=kʌma eksempel=ɛksɛmpəl minut=minut minutter=minutɐ
timer=tiːmɐ timen=tiːmən sekund=sekɔnd|sekɔn sekunder=sekɔndɐ måned=mɔːnəð måneder=mɔːnəðɐ måneden=mɔːnəðən måne=mɔːnə månen=mɔːnən århundrede=ɒːhunɐð|ɒːhunʁəðə århundreder=ɒːhunɐðɐ
præsident=pʁɛsidɛnt præsidenten=pʁɛsidɛntən regering=ʁɛɡeːʁeŋ regeringen=ʁɛɡeːʁeŋən regeringens=ʁɛɡeːʁeŋəns politi=politiː politiet=politiːəð politiske=politiskə politisk=politisk politik=politik minister=ministɐ premierminister=pʁɛmjeministɐ
person=pɛɐsoːn personer=pɛɐsoːnɐ personen=pɛɐsoːnən personlig=pɛɐsoːnli historie=histoɐiə|histoːɐjə historien=histoːɐiən historier=histoːɐiɐ historisk=histoːɐisk historiske=histoːɐiskə international=entɐnaɕonal internationale=entɐnaɕonæːlə
job=djʌb computer=kʌmpjuːtɐ computere=kʌmpjuːtɐ internettet=entɐnɛtəð internet=entɐnɛt weekend=wiːkɛnd service=sœːvis site=sɑjt mail=mɛjl showet=ɕʌwəð city=siti restaurant=ʁɛstoʁɑŋ restauranter=ʁɛstoʁɑŋɐ
chef=ɕeːf chance=ɕɑŋsə ingeniør=enɕenjøɐ genre=ɕɑŋʁɐ journalist=ɕoɐnalist etage=etæːɕə bagage=baɡæːɕə milliarder=miljɑːdɐ familie=famiːljə familien=famiːljən familier=famiːljɐ linje=linjə linjer=linjɐ
søge=søːə|søːj søger=søːɐ lægge=lɛɡə lægger=lɛɡɐ lagt=laɡt ligge=leɡə ligger=leɡɐ lå=lɔː bør=bœɐ|bøɐ burde=buɐdə skete=skeːtə sker=skeɐ tro=tʁoː vide=viːðə vidste=vestə tænke=tɛŋkə
tænker=tɛŋkɐ gør=ɡœɐ høre=høːɐ hører=høːɐ hørt=høɐt køre=køːɐ kører=køːɐ kørt=køɐt lære=lɛːɐ lærer=lɛːɐ lærte=lɛɐtə bære=bɛːɐ bærer=bɛːɐ kræve=kʁɛːvə kræver=kʁɛːvɐ|kʁɛːwɐ krævede=kʁɛːvəðə tillade=telæːðə tillader=telæːðɐ tilladt=telat
følge=føljə følger=føljɐ fulgte=fulɡtə ifølge=iføljə sælge=sɛljə sælger=sɛljɐ solgt=sʌlt solgte=sʌltə følgende=føljənə spørge=spœɐə spørger=spœɐɐ spurgte=spuɐtə spørgsmål=spœɐsmɔːl spørgsmålet=spœɐsmɔːləð bjerg=bjɛɐw bjerge=bjɛɐwə bjerget=bjɛɐwəð bjergene=bjɛɐwənə
sørg=sœɐw|sœɐ sørge=sœɐwə|sœɐə sørger=sœɐwɐ borger=bɒːwɐ borgere=bɒːwɐ borgerne=bɒːwɐnə borg=bɒːw farve=fɑːvə farver=fɑːvɐ energi=enɛɐɡiː mor=moɐ
regne=ʁɑjnə tegne=tɑjnə løgn=lʌjn døgn=dʌjn døgnet=dʌjnəð egn=ɑjn fugl=fuːl fugle=fuːlə fuglen=fuːlən regel=ʁɛːəl|ʁɛjəl regler=ʁɛːlɐ|ʁɛjlɐ reglerne=ʁɛːlɐnə|ʁɛjlɐnə læge=lɛːə læger=lɛːɐ lægen=lɛːən
rige=ʁiːə riger=ʁiːɐ række=ʁakə rækker=ʁakɐ ret=ʁat rette=ʁatə rettigheder=ʁatiheːðɐ træ=tʁɛː træer=tʁɛːɐ frem=fʁam fremtid=fʁamtið fremtiden=fʁamtiːðən fremme=fʁamə fred=fʁɛð bred=bʁɛð bredt=bʁɛt rejse=ʁɑjsə rejser=ʁɑjsɐ rejsende=ʁɑjsənə
gade=ɡæːðə gaden=ɡæːðən bade=bæːðə glad=ɡlað mad=mað maden=maðən båd=bɔːð både=bɔːðə|bɔːə blod=bloːð død=døːð|døð døde=døːðə døden=døːðən rød=ʁœð røde=ʁœːðə brød=bʁœð fod=foːð|foð fødder=føðɐ hed=heːð hedder=heðɐ hvid=við hvide=viːðə
plads=plas pladsen=plasən pladser=plasɐ vidt=vit midt=met midten=metən midte=metə trods=tʁʌs kreds=kʁɛːs gods=ɡʌs råd=ʁɔːð|ʁɔð råder=ʁɔːðɐ område=ʌmʁɔːðə området=ʌmʁɔːðəð områder=ʌmʁɔːðɐ områderne=ʌmʁɔːðɐnə områdets=ʌmʁɔːðəðs flåde=flɔːðə flåden=flɔːðən
soldater=soldæːtɐ soldat=soldæːt soldaterne=soldæːtɐnə standard=standɑːd student=studɛnt studerende=studeːɐnə studerede=studeːɐðə studere=studeːɐ universitet=univɛɐsiteːt universitetet=univɛɐsiteːtəð
ske=skeː dyrt=dyɐt biler=biːlɐ bil=biːl billede=beləðə|beləð billeder=beləðɐ billedet=beləðəð skib=skiːb skibe=skiːbə skibet=skiːbəð spille=spelə spiller=spelɐ spil=spel spillet=speləð spillere=spelɐ spillede=speləðə
film=film filmen=filmən milliard=miljɑːd frit=fʁit fri=fʁiː friheden=fʁiheːðən zealand=siːlan tur=tuɐ ture=tuːɐ turist=tuʁist turister=tuʁistɐ turisme=tuʁismə kontrol=kʌntʁʌl
sky=skyː sol=soːl solen=soːlən is=iːs isen=iːsən ild=il ilden=ilən milde=milə vild=vil vilde=vilə vildt=vilt hurtig=hoɐti hurtigt=hoɐtit hurtige=hoɐtiːə hurtigere=hoɐtiːɐ hurtigst=hoɐtist vælge=vɛljə vælger=vɛljɐ valgt=valt valgte=valtə valg=valw|valj salg=salw|salj bælge=bɛljə sulten=sultən
og=ʌ(w)|ɔ at=a(T)|æ(T)|ʌ|ɛ er=ɛ(ɐ)|æ|ɑ der=dɛ(ɐ)|dɑ af=æ|ɛ|a|æːv for=fʌ|fɒ|foɐ|fʌɐ med=mɛ(ð)|me(ð) ved=ve(ð) mod=mo(ð)|moːð det=de|deː|dɛ de=di|diː
et=et|ed|ɛd jeg=jɑj|jɑ|ja var=vɑ(ː)|vɑː have=hæː(və)|hæ havde=hæː(ð)ə|hæðə giver=ɡiː(ɐ)|ɡiːvɐ|ɡiːɐ give=ɡiː|ɡiːə|ɡiːvə bliver=bliː(ɐ)|bliːvɐ|bliɐ
blive=bliː(ə)|bliːvə blev=ble(w)|bleːv nogle=noː(l)ə|noːwlə|noːn sagde=sæː|sæːðə|seː|sæ som=sʌm|sɔm eller=ɛlɐ|ɛlə efter=ɛftɐ|ɛftə tage=tæː(ə)|tæː
gange=ɡɑŋə fordi=fʌdi|fɒdiː ligner=liːnɐ ligne=liːnə lignede=liːnəðə lignende=liːnənə lignet=liːnəð slags=slɑɡs|slɑws vartegn=vɑːtɑjn morges=mɒːəs|mɒːs
utrolig=utʁoːli utroligt=utʁoːlit ord=oɐ|oːɐ ordene=oːɐnə tegn=tɑjn kort=kɒːt|kɔɐt tørre=tœːɐ|tœɐ før=føɐ|føːɐ tør=tœɐ stør=støːɐ syre=syːɐ svar=svɑː
fjerne=fjɛɐnə lade=læː|læːðə lagde=læː|læːðə dirigeret=diʁiɡeːɐəð dirigere=diʁiɡeːɐ dirigerer=diʁiɡeːɐ omdirigere=ʌmdiʁiɡeːɐ omdirigerer=ʌmdiʁiɡeːɐ
stridsvogne=stʁiðsvɔwnə stridsvogn=stʁiðsvɔwn vogn=vɔwn vogne=vɔwnə vognen=vɔwnən højtstående=hʌjtstɔːənə stående=stɔːənə gående=ɡɔːənə
gammeldags=ɡɑməldæːs sagsøge=sɑwsøːə sagsøger=sɑwsøːɐ sagsøgt=sɑwsøɡt prøve=pʁœːvə|pʁœːwə prøver=pʁœːvɐ prøvet=pʁœːvəð prøvede=pʁœːvəðə erfaret=ɛɐfɑːəð
erfaring=ɛɐfɑːeŋ erfaringer=ɛɐfɑːeŋɐ erfaren=ɛɐfɑːən erfarne=ɛɐfɑːnə rapporterede=ʁɑpɒteːɐəðə rapporteret=ʁɑpɒteːɐəð rapporterer=ʁɑpɒteːɐ
rapportere=ʁɑpɒteːɐ rapportering=ʁɑpɒteːʁeŋ transporteret=tʁɑnspɒteːɐəð transportere=tʁɑnspɒteːɐ transporterer=tʁɑnspɒteːɐ
transporterede=tʁɑnspɒteːɐəðə eksporterede=ɛkspɒteːɐəðə eksporteret=ɛkspɒteːɐəð eksporterer=ɛkspɒteːɐ importeret=empɒteːɐəð tørret=tœːɐəð
meteorregnen=meteoɐʁɑjnən regn=ʁɑjn regnen=ʁɑjnən meteorregn=meteoɐʁɑjn video=viːdjo|viːdeːo videoen=viːdjoən videoer=viːdjoɐ videoerne=viːdjoɐnə
fotoner=fotoːnɐ foton=fotoːn protoner=pʁotoːnɐ neutroner=nœwtʁoːnɐ elektroner=elɛktʁoːnɐ karakter=kɑʁɑktɛːɐ karakterer=kɑʁɑkteːɐ
karaktererne=kɑʁɑkteːɐnə krystaller=kʁystalɐ krystal=kʁystal normalt=nɒmæːlt normal=nɒmæːl normale=nɒmæːlə globalt=ɡlobæːlt lokalt=lokæːlt
nationalt=naɕonæːlt internationalt=entɐnaɕonæːlt web=wɛb world=wɔːld wide=wɑjd air=ɛːɐ school=skuːl law=lɔː card=kɑːd live=lɑjv time=tɑjm game=ɡɛjm
play=plɛj team=tiːm online=ʌnlɑjn show=ɕɔw charles=tɕɑːls john=djʌn james=djɛjms michael=mikæːl george=djɒːdj david=dæːvid peter=peːtɐ
canada=kanada kenya=kɛnja alonso=alʌnso alessandro=alɛsandʁo washington=wʌɕeŋtʌn hawaii=hawɑj miami=mɑjami harvard=hɑːvɑd westjet=wɛstdjɛt
microsoft=mɑjkʁosʌft youtube=juːtjuːb iphone=ɑjfʌwn facebook=fɛjsbuɡ usb=uːɛsbeː (a)=æː google=ɡuːɡəl boston=bʌstʌn bush=buɕ obama=obæːma clinton=klentʌn trump=tʁɔmp royal=ʁoːjæːl navy=nɛjvi air=ɛːɐ force=fɔːs
university=junivœːsiti corporation=kɒpoʁɛjɕən association=asosiɛjɕən state=stɛjt states=stɛjts united=junɑjtəd security=sekjuːʁiti blue=bluː black=blak
white=wɑjt enhver=enveɐ|envɛɐ ethvert=etvɛɐt enhvert=envɛɐt nævne=nɛwnə nævner=nɛwnɐ nævnt=nɛwnt nævnte=nɛwntə stævne=stɛwnə evne=ɛwnə evner=ɛwnɐ
evnen=ɛwnən revne=ʁɑwnə hævn=hɛwn nem=nɛm|nem nemt=nɛmt|nemt nemme=nɛmə|nemə tror=tʁoɐ talere=tæːlɐ taler=tæːlɐ rovdyr=ʁɒwdyɐ dyr=dyɐ|dyːɐ
dyrene=dyːɐnə dyret=dyːɐəð opret=ʌpʁat oprettet=ʌpʁatəð oprette=ʌpʁatə oprettede=ʌpʁatəðə opretter=ʌpʁatɐ oprettelse=ʌpʁatəlsə oprettelsen=ʌpʁatəlsən
pres=pʁas presse=pʁasə pressen=pʁasən presset=pʁasəð tilstedeværelse=tesdɛːðəvɛːɐəlsə tilstedeværelsen=tesdɛːðəvɛːɐəlsən tilstede=testɛːðə stede=stɛːðə
almindelig=almenəli almindelige=almenəliːə almindeligt=almenəlit almindeligvis=almenəliviːs små=smɔː radioaktivt=ʁɑːdjoɑktiwt radioaktiv=ʁɑːdjoɑktiw
radioaktive=ʁɑːdjoɑktiːvə radio=ʁɑːdjo radioen=ʁɑːdjoən radioer=ʁɑːdjoɐ overlæge=ɒwɐlɛːjə taktik=taktik takt=takt akt=akt kontakt=kʌntakt
kontakter=kʌntaktɐ kontakte=kʌntaktə kontaktet=kʌntaktəð fakta=fakta faktisk=faktisk fabrik=fabʁɛk praksis=pʁɑksis
alene=aleːnə magten=mɑɡtən fbi=ɛfbeːiː cia=seːiːæː dna=deːɛnæː nba=ɛnbeːæː usaf=uːɛsæːɛf utc=uːteːseː ceo=siːiːow ioc=iːoːseː aol=æːoːɛl ucla=uːseːɛlæː usgs=uːɛsɡeːɛs nasa=næːsa
jazz=djas jack=djak jeff=djɛf jefferson=djɛfɐsʌn jerry=djɛʁi joe=djɔw joseph=joːsɛf jason=djɛjsʌn jennifer=djɛnifɐ diabetes=diabeːtəs ihjel=ijɛl bevis=beviːs beviser=beviːsɐ anviser=anviːsɐ anviste=anviːstə
trettende=tʁatənə fjortende=fjoɐtənə femtende=fɛmtənə sekstende=sɑjstənə syttende=søtənə attende=atənə nittende=netənə december=desɛmbɐ årsag=ɒːsæː årsager=ɒːsæːɐ årsagen=ɒːsæːən hotel=hotɛl hoteller=hotɛlɐ hotellet=hotɛləð
kaffe=kɑfə forud=foːɐuð erobre=eʁoːbʁɐ erobrer=eʁoːbʁɐ erobret=eʁoːbʁəð erobrede=eʁoːbʁəðə erobring=eʁoːbʁeŋ erobringen=eʁoːbʁeŋən generobring=ɡɛneʁoːbʁeŋ generobringen=ɡɛneʁoːbʁeŋən generobre=ɡɛneʁoːbʁɐ
vaner=væːnɐ sne=sneː sneen=sneːən industri=endustʁiː industrien=endustʁiːən bureau=byʁoː bureauet=byʁoːəð bureauer=byʁoːɐ niveau=nivoː niveauer=nivoːɐ niveauet=nivoːəð fuldføre=fulføːɐ design=disɑjn designet=disɑjnəð
undgå=ɔnɡɔː undgår=ɔnɡɒː undgået=ɔnɡɔːəð undgik=ɔnɡik opnå=ʌpnɔː opnås=ʌpnɔːs opnår=ʌpnɒː opnået=ʌpnɔːəð opnåede=ʌpnɔːəðə opstå=ʌpstɔː opstår=ʌpstɒː opstået=ʌpstɔːəð opstod=ʌpstoːð forstå=fʌstɔː forstår=fʌstɒː bestå=bestɔː
billig=bili billige=biliːə billigt=bilit billigere=biliːɐ billigst=bilist billigste=bilistə villig=vili villige=viliːə villigt=vilit frivillig=fʁivili frivillige=fʁivilə|fʁiviliːə frivilligt=fʁivilit
fremmed=fʁaməð fremmede=fʁaməðə baser=bæːsɐ marker=mɑːkɐ noter=noːtɐ server=sœːvɐ|sɛɐvɐ glas=ɡlas tal=tal tallet=taləð tallene=talənə antal=antal antallet=antaləð flertal=fleːɐtal flertallet=fleːɐtaləð
haven=hæːvən havene=hæːvənə haver=hæːvɐ heraf=hɛɐæː herefter=hɛɐɛftɐ herover=hɛɐɒwɐ herunder=hɛɐɔnɐ hertil=hɛɐtel hermed=hɛɐmɛð herved=hɛɐveð herpå=hɛɐpɔː dertil=dɛɐtel derved=dɛɐveð derpå=dɛɐpɔː derimod=dɛɐimoːð
derudaf=dɛɐuðæː derhen=dɛɐhɛn hinanden=hinanən hinandens=hinanəns forbi=fʌbiː foran=fɒːɑn forår=fɒːɒː foråret=fɒːɒːəð elev=eleːw elever=eleːvɐ elevers=eleːvɐs elevens=eleːvəns eleven=eleːvən elevernes=eleːvɐnəs eleverne=eleːvɐnə
belgien=bɛlɡjən thailand=tɑjlan budget=bydɕɛt|byɕɛt budgettet=bydɕɛtəð|byɕɛtəð direkte=diʁɛktə|diːɐɛktə ordentlig=oɐdəntli|ɒːdəntli ordentligt=oɐdəntlit|ɒːdəntlit olie=oljə olien=oljən
interesseret=entʁəseːɐð interesserede=entʁəseːɐðə interesserer=entʁəseːɐ interessere=entʁəseːɐ interessant=entʁəsant|entʁəsɑŋ interessante=entʁəsantə|entʁəsɑŋtə leveres=leveːɐs leveret=leveːɐð leverede=leveːɐðə leverer=leveːɐ levering=leveːʁeŋ
overalt=ɒwɐalt partier=pɑtiːɐ partiet=pɑtiːəð partierne=pɑtiːɐnə visse=vesə mødte=møtə således=sʌleːðəs|sɔleːðəs kønnet=kœnəð stadigvæk=stæːðivɛk|stæːdivɛk metal=metal metaller=metalɐ metallet=metaləð
museum=musɛːɔm museet=musɛːəð museer=musɛːɐ museerne=musɛːɐnə jungle=djɔŋlə junglen=djɔŋlən resterende=ʁɛsteːɐnə frisk=fʁɛsk friske=fʁɛskə morgenmad=mɒːɒnmað kristen=kʁɛstən kristne=kʁɛstnə kristendom=kʁɛstəndʌm
unikke=unikə umiddelbare=umiðəlbɑːɑ|umiðəlbɑːɐ universet=univɛɐsəð glasset=ɡlasəð statens=stæːtəns stater=stæːtɐ staten=stæːtən staterne=stæːtɐnə hundrederne=hunɐðɐnə par=pɑː|pɑ mister=mestɐ miste=mestə mistet=mestəð mistede=mestəðə ellevte=ɛlftə tolvte=tʌltə
trettende=tʁatənə tyvende=tyːvənə tredivte=tʁaðvtə|tʁɛðvtə specialret=sbeɕæːlʁat bakterie=bakteːɐiə bakterier=bakteːɐiɐ bakterierne=bakteːɐiɐnə same=sæːmə samer=sæːmɐ samerne=sæːmɐnə samernes=sæːmɐnəs desuden=desuːðən legering=leɡeːʁeŋ legeringer=leɡeːʁeŋɐ
schweiz=svɑjts schweizisk=svɑjtsisk schweiziske=svɑjtsiskə email=iːmɛjl emails=iːmɛjls formiddag=fɒːmeda|fɒːmedæː formiddagen=fɒːmedæːən eftermiddag=ɛftɐmeda|ɛftɐmedæː eftermiddagen=ɛftɐmedæːən middagen=medæːən
armenien=ɑmeːniən brasilien=bʁɑsiːljən kroatien=kʁoæːtiən rumænien=ʁumɛːniən syrien=syːɐiən østrig=østʁi holland=hʌlan grækenland=ɡʁakənlan mexico=mɛksiko egypten=ɛɡyptən finland=fenlan fyrretyvende=fœɐtyːvənə
""")

# Stems with a reading of their own; the endings are regular. A stem also counts as a part of compounds.
STEMS = _table("""
arbejd=ɑːbɑjd forsk=fɒːsk forsker=fɒːskɐ forskning=fɒːskneŋ byge=byːə skælv=skɛlv vindu=vendu eventyr=ɛːvəntyɐ problem=pʁobleːm system=systeːm moderne=modɛɐnə adresse=adʁasə interesse=entʁasə angreb=anɡʁɛːb angrib=anɡʁiːb angiv=anɡiːv ankom=ankʌm ankomst=ankʌmst anklag=anklæː anklage=anklæːə angå=anɡɔː
studer=studeːɐ vurder=vuɐdeːɐ funger=fɔŋɡeːɐ marker=mɑkeːɐ noter=noteːɐ levere=leveːɐ server=sɛɐveːɐ reducer=ʁɛduseːɐ placer=plaseːɐ baser=baseːɐ varier=vɑʁieːɐ producer=pʁoduseːɐ bekræft=bekʁaft opret=ʌpʁat oprett=ʌpʁat indret=enʁat indrett=enʁat
bjerg=bjɛɐw borg=bɒːw sorg=sɒːw bord=boɐ jord=joɐ nord=noɐ ord=oɐ fjord=fjoɐ gård=ɡɒː hård=hɒː stor=stoɐ spor=spoɐ kor=koɐ flor=floɐ mor=moɐ
sprog=spʁɔw brug=bʁuː krig=kʁiː dag=dæː dage=dæːə lag=læː slag=slæː fag=fæː tag=tæː sag=sæː bag=bæː bage=bæːə mage=mæːə klag=klæː bog=bɔw krog=kʁɔw skov=skɒw tog=tɔw lov=lɒw stov=stɒw uge=uːə uger=uːɐ
øj=ʌj øje=ʌjə høj=hʌj støj=stʌj tøj=tʌj fløj=flʌj vej=vɑj sejr=sɑjɐ fejl=fɑjl nej=nɑj tegn=tɑjn regn=ʁɑjn egn=ɑjn løgn=lʌjn døgn=dʌjn vogn=vɔwn sogn=sɔwn segl=sɑjl fugl=fuːl nøgl=nʌjl spejl=spɑjl hund=hun rund=ʁɔn bund=bɔn grund=ɡʁɔn
mund=mɔn stund=stɔn sund=sɔn fund=fɔn pund=pun fuld=ful guld=ɡul skyld=skyl hul=hɔl kugle=kuːlə bil=biːl spil=spel spill=spel til=tel vil=vel ville=vilə vill=vil ild=il vild=vil mild=mil bild=bil billede=beləðə billed=beləð 
navn=nɑwn havn=hɑwn hav=hɑw liv=liw livs=liws gavn=ɡɑwn ravn=ʁɑwn skriv=skʁiːv skrev=skʁɛw skrevet=skʁɛːvəð driv=dʁiːv drev=dʁɛw drevet=dʁɛːvəð giv=ɡiːv bliv=bliːv brev=bʁɛw prøv=pʁœːv prøve=pʁœːvə lev=leːv kræv=kʁɛːv halv=hal selv=sɛl
tolv=tʌl sølv=søl gulv=ɡɔlv ulv=ulv elv=ɛlv arv=ɑːv kurv=kuɐv farv=fɑːv nerv=nɛɐv lav=læːv hav=hɑw grav=ɡʁɑːv grave=ɡʁɑːvə krav=kʁɑwə krav=kʁɑːv ov=ɒw over=ɒwɐ oven=ɒwən under=ɔnɐ efter=ɛftɐ for=fʌ fore=fɒːɐ om=ʌm op=ʌp ud=uð ind=en af=ɑw an=an på=pɔ
ved=veð med=mɛð til=tel fra=fʁɑ frem=fʁam sam=sɑm hjem=jɛm mis=mis und=ɔn imod=imoð mod=moð gen=ɡɛn bi=biː tid=tið sid=sið side=siːðə bred=bʁɛð bredde=bʁɛːdə fred=fʁɛð sted=stɛð stad=stað mad=mað glad=ɡlað blad=blað had=hað bad=bað rad=ʁɑːð grad=ɡʁɑːð
føde=føːðə født=føt fødsel=føsəl fødsler=føslɐ blod=bloð fod=foð mod=moð god=ɡoːð gud=ɡuð råd=ʁɔːð tråd=tʁɔːð båd=bɔːð gåde=ɡɔːðə nåde=nɔːðə skade=skæːðə skad=skæːð hed=heːð syd=syð lyd=lyːð betyd=betyːð betød=betøːð byd=byːð
møde=møːðə mød=møːð mødt=møt sidde=seðə sidd=seð bidd=bið red=ʁɛð redn=ʁɛðn plads=plas kunst=kɔnst kunstner=kɔnstnɐ punkt=pɔŋt frugt=fʁɔɡt flugt=flɔɡt bugt=bɔɡt brugt=bʁɔɡt nytt=nøt stykk=støk tryk=tʁœk trykk=tʁœk lykk=løk tyk=tyk byg=byɡ bygg=byɡ 
bygning=byɡneŋ skygge=skyɡə flyv=flyːv fly=flyː sky=skyː by=byː ny=nyː syg=syː syge=syːə sygdom=syːdʌm syn=syːn type=tyːpə typ=tyːp hytte=hytə stjerne=stjɛɐnə hjerne=jɛɐnə hjerte=jɛɐtə hjørne=jœɐnə værk=vɛɐk stærk=stɛɐk mærk=mɛɐk mark=mɑːk park=pɑːk
folk=fʌlk guld=ɡul kold=kʌl hold=hʌl hold=hʌl vold=vʌl indhold=enhʌl forhold=fɒːhʌl ophold=ʌphʌl told=tʌl sold=sʌl skold=skʌl solgt=sʌlt valg=valw salg=salw følg=følj helg=hɛlj vælg=vɛlj sælg=sɛlj hånd=hʌn ånd=ʌn sand=san land=lan strand=stʁan vand=van mand=man
kvinde=kvenə vind=ven vinde=venə vinder=venɐ vindue=vendu find=fen bind=ben sind=sen kind=ken ting=teŋ ring=ʁɛŋ spring=spʁɛŋ bring=bʁɛŋ konge=kʌŋə ung=ɔŋ tung=tɔŋ lunge=lɔŋə sprung=spʁɔŋ dreng=dʁɛŋ streng=stʁɛŋ
skib=skiːb løb=løːb køb=køːb håb=hɔːb gab=ɡæːb skab=skæːb krop=kʁʌp gruppe=ɡʁupə grupp=ɡʁup klub=klub klubb=klub skrift=skʁɛft drift=dʁɛft kraft=kʁɑft kræft=kʁaft kritik=kʁitik kritisk=kʁitisk fisk=fesk fiske=feskə vis=viːs hvid=við hval=væːl hvil=viːl
år=ɒː år=ɒː århundred=ɒːhunɐð hundred=hunɐð tusind=tuːsən million=miljoːn station=staɕoːn nation=naɕoːn national=naɕonal nationale=naɕonæːlə traditionel=tʁadiɕonɛl professionel=pʁofɛɕonɛl funktion=fɔŋɕoːn region=ʁɛɡioːn religion=ʁɛliɡioːn
religiøs=ʁɛliɡiøːs version=vɛɐɕoːn maskin=maskiːn maskine=maskiːnə benzin=bɛnsiːn medicin=medisiːn regn=ʁɑjn sejl=sɑjl ejer=ɑjɐ leg=lɑj steg=stɑj bjørn=bjœɐn barn=bɑːn stjern=stjɛɐn korn=koɐn horn=hoɐn tårn=tɒːn
sport=spɒːt transport=tʁɑnspɒːt port=poɐt form=fɒːm storm=stɒːm orm=oɐm norm=nɒːm start=stɑːt kart=kɑːt art=ɑːt part=pɑːt smart=smɑːt svært=svɛɐt vært=vɛɐt fart=fɑːt
arm=ɑːm varm=vɑːm larm=lɑːm time=tiːmə rum=ʁɔm rumm=ʁɔm dum=dɔm dumm=dɔm nummer=nɔmɐ sum=sɔm dom=dʌm domm=dʌm kom=kʌm komm=kʌm kamp=kɑmp lampe=lɑmpə
magt=mɑɡt mønster=mønstɐ mønstr=mønstʁ hotel=hotɛl hotell=hotɛl model=modɛl modell=modɛl ryg=ʁœɡ rygg=ʁœɡ tryg=tʁyɡ trygg=tʁyɡ sten=steːn ben=beːn gren=ɡʁeːn ren=ʁeːn scene=seːnə scen=seːn alen=aleːn
hule=huːlə huler=huːlɐ ulemp=uːlɛmp kort=kɒːt mord=moɐ job=djʌb jobb=djʌb kollega=kʌleːɡa komite=komiteː komité=komiteː moden=moːðən død=døːð rød=ʁœːð brød=bʁœːð nød=nøːð glød=ɡløːð diagnos=diɑɡnoːs diabetes=diabeːtəs
alarm=alɑːm abort=abɒːt karriere=kɑʁiɛːɐ klaver=klaveːɐ kvarter=kvɑteːɐ militær=militɛːɐ frø=fʁœː film=film union=unioːn plan=plæːn drøm=dʁœm drømm=dʁœm hoved=hoːəð
amerikansk=ameʁikæːnsk afrikansk=afʁikæːnsk italiensk=italjeːnsk japansk=japæːnsk anbefal=anbefæːl anbefaling=anbefæːleŋ anmeld=anmɛl anmelder=anmɛlɐ anerkend=anɐkɛn anvend=anvɛn avancer=avɑŋseːɐ dater=dateːɐ opdater=ʌpdateːɐ
baghold=bɑwhʌl bekymr=bekømʁ bekymring=bekømʁeŋ billet=bilɛt bibliotek=biblioteːk bogstav=bɔwstæːv bryllup=bʁœlʌp cykel=sykəl cykl=sykl cykler=syklɐ detalje=detaljə ekspert=ɛkspɛɐt eksport=ɛkspɒːt fornuft=fʌnɔft
fotograf=fotoɡʁɑːf gas=ɡas græs=ɡʁas pas=pas straf=stʁɑf stof=stʌf hof=hʌf bus=bus sol=soːl stat=stæːt støv=støw støvle=stœwlə hukommelse=hukʌməlsə individ=endivið intern=entɛɐn ekstern=ɛkstɛɐn koncert=kʌnsɛɐt patient=paɕɛnt
social=soɕæːl special=speɕæːl specialiser=speɕaliseːɐ specialist=speɕalist projekt=pʁoɕɛkt kampagne=kɑmpɑnjə kommentar=kʌmɛntɑː kommander=kʌmandeːɐ kommenter=kʌmɛnteːɐ kommuniker=kʌmunikeːɐ konkurrer=kʌŋkuʁeːɐ kontor=kʌntoɐ kopi=kopiː
kulstof=kɔlstʌf latin=latiːn latinsk=latiːnsk medie=meːðjə medicinsk=medisiːnsk metode=metoːðə middel=miðəl midler=miðlɐ midlertidig=miðlɐtiːði umiddelbar=umiðəlbɑː miljø=miljøː ministerium=ministeːɐiɔm ministerie=ministeːɐiə
mobil=mobiːl offentlig=ʌfəntli væsentlig=vɛsəntli orden=ɒːdən ordn=ɒːdn ordning=ɒːdneŋ passager=pasaɕeːɐ passage=pasæːɕə periode=peɐioːðə planet=planeːt plante=plantə princip=pʁinsip proces=pʁosɛs produkt=pʁodɔkt produktion=pʁodɔkɕoːn
profil=pʁofiːl protest=pʁotɛst provins=pʁovens reaktor=ʁeɑktɒ recept=ʁesɛpt redd=ʁɛð reform=ʁefɒːm rekord=ʁekɒːt reserve=ʁesɛɐvə samarbejd=sɑmɑːbɑjd sammenlign=sɑmənliːn satellit=satəlit skraber=skʁɑːbɐ specifik=spesifik stabil=stabiːl
strøm=stʁœm studie=stuːdjə stadie=stæːdjə succes=syksɛ sæson=sɛsʌŋ|sɛsʌn teknik=tɛknik temperatur=tɛmpʁɑtuɐ terræn=taʁɛŋ titel=titəl titl=titl toilet=toalɛt turist=tuʁist uafhængig=uɑwhɛŋi udelukkende=uːðəlɔkənə univers=univɛɐs vulkan=vulkæːn musiker=musikɐ tilsyneladende=telsyːnəlæːðənə kloster=klʌstɐ grøntsag=ɡʁœntsæː katastrofe=katastʁoːfə ambassade=ɑmbasæːðə hygiejne=hyɡiɑjnə europæer=œwʁopɛːɐ
australsk=ɑwstʁɑːlsk vaccine=vɑksiːnə teori=teoʁiː epidemi=epidemiː kategori=katəɡoʁiː garanti=ɡɑɑntiː industri=endustʁiː kemi=kemiː energi=enɛɐɡiː magi=maɡiː melodi=melodiː allergi=alɛɐɡiː strategi=stʁɑteɡiː
vågn=vɔwn overvågning=ɒwɐvɔwneŋ gør=ɡœɐ gøre=ɡœːɐ opfordr=ʌpfɒːdʁ opfordring=ʌpfɒːdʁeŋ enhed=eːnheːð langsigtet=lɑŋseɡtəð arkitekt=ɑkitɛkt fodbold=foðbʌld bold=bʌld hævd=hɛwd pege=pɑjə udpege=uðpɑjə stege=stɑjə lege=lɑjə kriterie=kʁiteːɐiə pleje=plɑjə plej=plɑj vel=vɛl drag=dʁɑw vrag=vʁɑw bidrag=bidʁɑw uddrag=uðdʁɑw foredrag=fɒːɐdʁɑw baggrund=bɑwɡʁɔn forårsag=fʌɒːsæː
""")

# Regular words that make compounds; the letter rules read them.
ROOTS = frozenset("""
aften aftale akt aktie alder alkohol angreb ansvar apparat areal avis baggrund bakke ball bane bank base ben benzin bibel bibliotek billet bit blanding blok bolig bombe bold bro brand brand bryst bruger buffet bus butik by bæk bær bølge børs celle center
damp dans data del dessert dragt drikke drøm due dykker dyr effekt egenskab eje ekspert eksport elev elite emne enhed erfaring energi fabrik fald familie fange fare fase fejl felt fest fil finale fisker fjeld fjende flag flamme flaske flok flugt fly flyver fløde forbund
forsker forskning fremmed fri front frugt frø fugle funktion fyr følelse gang gas gave gevær glas grad gren gruppe grænse græs grøn grøntsag guide gæst hal hals handel handling hastighed helse helikopter hest himmel historie hjelm hjælp hotel hud hul hus husholdning hær høj hytte
ide industri information insekt instrument interesse is jagt jern jet jul kabel kaffe kage kamera kammer kampagne kanal kandidat kant kapital kasse kat katastrofe kemi kilde kirke klasse klima klippe klæde klud knap kniv knogle koncert kontinent kontor kop koral krise kraft kreds krydse kryds krystal kul kultur kunde kurs kursus kvalitet kylling kyst
kæde kæmpe kærlighed kød køkken køn laks lager lampe landbrug lastbil ledelse leder led lejr linje liste litteratur loft luft lufthavn lufthavns luge lygte lyn lys lyst læder længde lærer læse løn løve mad magt maler mandag marked masse materiale maskine medie medlem mening metal miljø militær minde mine misbrug mobil mode model morgenmad motion motor mos mur museum musik mus muskel mælk mængde mærke møbel mønster mål måling måltid
natur nat navne net netværk niveau note nyhed nytte nål næse offer olie onkel opera operation oplysning opgave ordning orkan os ost pakke palads papir par park parti partner pas passager patient perle person pige pil pind plade plan plante plast plet politi post pose pris privat program projekt protest præst præmie prøve pumpe punkt
rad radio rand rapport regering regel regnskab rejse rekord religion rest restaurant ret rettighed revolution ribben ris risiko robot rolle rose rute ryg ræv røg rør saft sal salat salt samfund samling sand sang satellit seng serie side sikkerhed signal ski skat skatte skjold skridt skrift skade skole skrue skud skuespil skuespiller skulder skærm skønhed slange slot slutning smag smør smykke smerte snak soldat sommer sten stil stille forslag givning ændring finans begrænsning attraktion stemme sti stjerne stof stol storm straf strand strøm studie stue styrke støtte stål suppe svamp svin sving svømme sygdom sygehus symbol system sæde sæbe sæson sæt sø sølv søn søvn
tag tal tale tank tand tanke tegning teknik teknologi tekst telefon telt tempel teori test tilstand time tobak top torden torsk trafik trappe tråd træ træning tur turist type tårn uddannelse uge ulykke undersøgelse undervisning ungdom universitet valuta vandfald vane vare varme vask vej verden verdens vegetation viden videnskab videnskabs vikar vin vindues vinge vinter virus virksomhed visum vulkan vægt væg værelse værdi våben væske vækst væv
zone ægte æble æg økonomi øl ønske øre ørken årsag aktivitet aftens forsvar forsvars embeds medlems stats stat statens stads skibs arbejds fiskeri vindmølle skyts mølle selskab selskabs formand minister ministeriet ministerium kommune kommissionen bæltet reservat koloni hold holds banko klub hinde celle udvalg stykke stander klatring løber løb
""".split())

# Word parts at the end that keep a full vowel of their own.
_TAIL = {"hed": "heːð", "heden": "heːðən", "heder": "heːðɐ", "hederne": "heːðɐnə", "heds": "heːðs", "hedens": "heːðəns",
         "skab": "skæːb", "skabet": "skæːbəð", "skaber": "skæːbɐ", "skaberne": "skæːbɐnə", "skabs": "skæːbs", "skabelig": "skæːbəli", "skabelige": "skæːbəliːə", "skabeligt": "skæːbəlit",
         "løs": "løːs", "løst": "løːst", "løse": "løːsə", "fuld": "ful", "fuldt": "fult", "fulde": "fulə", "som": "sʌm", "somt": "sʌmt", "somme": "sʌmə",
         "bar": "bɑː", "bart": "bɑːt", "bare": "bɑːɐ", "mæssig": "mɛsi", "mæssige": "mɛsiːə", "mæssigt": "mɛsit", "agtig": "ɑɡti", "agtige": "ɑɡtiːə", "dom": "dʌm", "dommen": "dʌmən", "domme": "dʌmə",
         "vis": "viːs", "tion": "ɕoːn", "tionen": "ɕoːnən", "tioner": "ɕoːnɐ", "tionerne": "ɕoːnɐnə", "tions": "ɕoːns", "sion": "ɕoːn", "sionen": "ɕoːnən", "sioner": "ɕoːnɐ",
         "tional": "ɕonæːl", "tionale": "ɕonæːlə", "tionalt": "ɕonæːlt", "tionel": "ɕonɛl", "tionelle": "ɕonɛlə", "tionelt": "ɕonɛlt", "ering": "eːʁeŋ", "eringen": "eːʁeŋən", "eringer": "eːʁeŋɐ",
         "kaner": "kæːnɐ", "kanere": "kæːnɐ", "kanerne": "kæːnɐnə", "kanernes": "kæːnɐnəs",
         "eri": "əʁiː", "eriet": "əʁiːəð", "erier": "əʁiːɐ", "erierne": "əʁiːɐnə",
         **{a + e: b + x for a, b in (("logi", "loɡiː"), ("nomi", "nomiː"), ("grafi", "ɡʁɑfiː"), ("krati", "kʁatiː"))
            for e, x in (("", ""), ("en", "ən"), ("er", "ɐ"))},
         "ance": "ɑŋsə", "ancen": "ɑŋsən", "ancer": "ɑŋsɐ", "ence": "ɑŋsə", "encen": "ɑŋsən", "encer": "ɑŋsɐ",
         **{a + "iel" + b: "ɕɛl" + c for a in "cst" for b, c in (("", ""), ("t", "t"), ("le", "ə"))}}
# endings that take the stress, so that what stands before is unstressed: situation
_STRESSED_TAIL = re.compile(r"[ts]ion|ering|eri|kaner|logi|nomi|grafi|krati|[ae]nce|[cst]iel")
_ENDINGS = {"e": "ə", "en": "ən", "et": "əð", "er": "ɐ", "ene": "ənə", "ens": "əns", "ets": "əðs", "enes": "ənəs", "ers": "ɐs", "s": "s", "ere": "ɐ", "erne": "ɐnə", "ernes": "ɐnəs",
            "est": "əst", "este": "əstə", "t": "t", "te": "tə", "ig": "i", "ige": "iːə", "igt": "it", "lig": "li", "lige": "liːə", "ligt": "lit", "ligere": "liːɐ", "ligste": "listə", "ligst": "list",
            "ing": "eŋ", "ingen": "eŋən", "inger": "eŋɐ", "ingerne": "eŋɐnə", "ning": "neŋ", "ningen": "neŋən", "ninger": "neŋɐ", "ningerne": "neŋɐnə", "nings": "neŋs", "isk": "isk", "iske": "iskə",
            "ende": "ənə", "ede": "əðə", "eren": "ɐn", "erens": "ɐns", "eres": "ɐs", "es": "əs", "else": "əlsə", "elsen": "əlsən", "elser": "əlsɐ", "ne": "nə", "n": "n", "ns": "ns", "r": "ɐ", "de": "ðə", "elig": "əli", "eligt": "əlit", "elige": "əliːə"}

# Endings of loanwords that carry the stress.
_LOAN_STRESS = tuple("ansk ist isme itet em ogen ik el al ent ant ent ans ens ur ør ær at et iv om on oid gram graf log nom fon krat skop ment tek ese ose ine age iel id in ale".split())
_LOAN_END = ("", "en", "et", "er", "ene", "erne", "e", "s", "t", "ens", "ets", "ers", "lig", "ligt", "lige", "ere", "ne", "men", "ernes", "le", "ler", "ker", "ken", "ter")
_LATE_I = re.compile(r"[^aeiouyæøå](?:i)(?:en|er|erne|et|ens|)$")
# first parts of compounds that show themselves: uddannelses-program, sikkerheds-kontrol
_LINKED = re.compile(r"(.{2,}?(?:[^aeiouyæøå]ings|tions|sions|[^aeiouyæøå]heds|igheds|itets|elses|skabs|doms|ments))((?!$|en$|et$|er$|ene$)(?=.*[aeiouyæøå]).{3,})$")
_FIRST = {"af": "ɑw", "bag": "bɑw"}                      # as the first part of a word: afgang, bagside
_WEAK = frozenset("""else elses elser elsen elsens est este estes ens elt elte ent ente ens ends endt els elst eltes enhed enheden enheder edst
elsk elske elsket ently entlig entlige entligt""".split())
_NO_PART = frozenset("ret red rede reder ring rings ringen ringer ringerne ling linger lingen dring ningen ninger ning eret erede erer eres erede ering ede edes eder eden edet ene ens ere inde ende else este erne eren ing ingen inger ingerne lig isk ert elig enes endes elt ud et er en".split())
_PREFIX = re.compile(r"(gennem|over|under|efter|frem|fore|hoved|selv|inter|super|til|ind|mod|med|sam|gen|mis|ned|for|an|af|på|ud|op|om|und|bi|u)((?:(?<=[a-zæøå]{4})|(?=[^aeiouyæøå])).{3,})")
_NOT_PREFIX = re.compile(r"be(?:ds|dr|gg|in|n(?!yt)|r(?!øm|ør|øv|yg|egn|ett|et$|o[^l])|vis?$|ge|lt|nd)|ge(?:n|it|o|v)|er(?:e|t|l|m|st?$|k|$)|for(?:e|m|[aou]|r|t?$|k|d$|$|n)")
_ONSETS = frozenset("""b bl br bj d dr dj f fl fr fj g gl gr gj gn h hj hv j k kl kr kj kv kn l lj m mj n nj p pl pr pj ps r s sj sk skj skl skr skv sl sm sn sp spl spr spj st str stj sv t tr tj tv v vr c ch qu w z sh th""".split())

_VOWEL = {      # long; short; before the stress
    "a": ("æː", "a", "a"), "e": ("eː", "ɛ", "e"), "i": ("iː", "e", "i"), "o": ("oː", "ʌ", "o"), "u": ("uː", "ɔ", "u"),
    "y": ("yː", "y", "y"), "æ": ("ɛː", "ɛ", "ɛ"), "ø": ("øː", "ø", "ø"), "å": ("ɔː", "ʌ", "ɔ")}
_BEFORE_R = {"a": ("ɑː", "ɑː"), "e": ("eːɐ", "ɛɐ"), "i": ("iːɐ", "iɐ"), "o": ("oːɐ", "ɒː"), "u": ("uːɐ", "uɐ"), "y": ("yːɐ", "yɐ"), "æ": ("ɛːɐ", "ɛɐ"),
             "ø": ("øːɐ", "œɐ"), "å": ("ɒː", "ɒː")}
_AFTER_R = {"æː": "ɑː", "a": "ɑ", "ɛː": "ɛː", "ɛ": "a", "eː": "eː", "e": "ɛ", "ø": "œ", "øː": "œː", "y": "œ"}
_OPENS_NEXT = re.compile("[ptkbdgfv][rl]")            # consonants that go to the next syllable: de-mo-krati
_STOP = {"p": "p", "t": "t", "k": "k", "b": "b", "d": "d", "g": "ɡ"}


# endings with only weak vowels
_WEAK_END = {"erne": "ɐnə", "ernes": "ɐnəs", "erens": "ɐns", "eren": "ɐn", "eres": "ɐs", "erede": "ɐðə", "eret": "ɐð", "erende": "ɐnə",
             "ere": "ɐ", "er": "ɐ", "ers": "ɐs", "ende": "ənə", "endes": "ənəs", "en": "ən", "ene": "ənə", "ens": "əns", "enes": "ənəs", "et": "əð", "ets": "əðs", "ed": "əð",
             "eds": "əðs", "ede": "əðə", "edes": "əðəs", "eder": "əðɐ", "eden": "əðən", "edet": "əðəð"}


def _soft(prev: str, c: str, nxt: str) -> tuple[str, str] | None:
    """A vowel with the g, v or j after it: (what the two sound like, the letters left)."""
    if c == "j" or c[0] == "j" and c[1:2] not in ("",):
        return {"e": ("ɑj", c[1:]), "a": ("ɑj", c[1:]), "ø": ("ʌj", c[1:]), "o": ("ʌj", c[1:]), "u": ("uj", c[1:]), "i": ("iː", c[1:])}.get(prev)
    if c[:2] == "gn" and prev in "eæ":
        return "ɑj", c[1:]
    if c[:2] == "gn" and prev == "ø":
        return "ʌj", c[1:]
    if c[:2] == "gn" and prev == "o":
        return "ɔw", c[1:]
    if c[0] == "v" and c[1:2] in ("n", "l", "r", "s", "t", "d") and prev in "aoeæøi":
        return {"a": "ɑw", "o": "ɒw", "e": "ɛw", "æ": "ɛw", "ø": "œw", "i": "iw"}[prev], c[1:]
    if c == "v" and nxt == "" and prev in "aoeiy":
        return {"a": "æːv", "o": "ɒw", "e": "ew", "i": "iw", "y": "yw"}[prev], ""
    if c == "v" and prev == "o" and nxt == "e":
        return "ɒw", ""
    if c == "g" and (nxt in ("", "e")):
        return {"a": "æː", "e": "ɑj" if nxt == "" else "eː", "i": "iː", "o": "ɔw", "u": "uː", "y": "yː", "æ": "ɛː", "ø": "øː", "å": "ɔw"}[prev], ""
    if c[0] == "g" and c[1:2] in ("l", "s", "e") and prev in "auøeiæ" and c != "gg":
        return {"a": "ɑw" if c[1] == "l" else "æː", "u": "uː", "ø": "ʌj", "e": "ɑj", "i": "iː", "æ": "ɛː"}[prev], c[1:]
    return None


# The sounds as the speech model writes them: the usual symbol, then others it uses for the same sound.
# P T K are p t k after a vowel or s, where they sound like b d g; V is v between a long vowel and ə, often w.
HEARD = {
    "P": "b p", "V": "v w", "T": "d t", "K": "ɡ k", "t": "t ts", "ʁ": "ʁ r ɾ", "ɐ": "ɐ ɑ r", "ð": "ð l d", "ɕ": "ʃ s", "w": "w v ʊ",
    "ʌ": "ʌ ɔ o", "ɔ": "ɔ o", "ɔː": "ɔː oː", "ɒ": "ɒ ɔ o", "ɒː": "ɒː oː ɔː", "a": "a ɛ", "æ": "æ ɛ a", "æː": "æː ɛː eː", "ɛ": "ɛ e", "e": "e ɪ", "i": "i ɪ",
    "ɑ": "ɑ a", "ɑː": "ɑː aː a", "ɛː": "ɛː ɛ", "eː": "eː e", "iː": "iː i", "oː": "oː o", "uː": "uː u", "yː": "yː y", "øː": "øː ø", "œː": "œː œ", "ø": "ø œ", "œ": "œ ø"}
_HIATUS = re.compile("([aæɑɛeiɪouʊyøœɶɔʌɒɐ]ː?)(\\(?)(?=ə)")            # a vowel and ə side by side are two sounds
_SOUND = re.compile("|".join(sorted(HEARD, key=len, reverse=True)))


def _heard(ipa: str, k: int) -> str:
    """The word in the k-th choice of symbols."""
    def one(m):
        c = HEARD[m[0]].split()
        return c[min(k, len(c) - 1)] if k < 3 else c[0]
    return _HIATUS.sub(r"\1.\2", _SOUND.sub(one, ipa))


def _weaken(x: str) -> str:
    """p t k after s, or not before a full vowel; v at the end of a word; -re."""
    x = re.sub(r"([aæɑɛeiouyøœɶɔʌɒɐəːwjðnlŋmsɡfʁ])(\.?)([ptk])(?![aæɑɛeiouyøœɶɔʌɒʁlvj])", lambda m: m[1] + m[2] + m[3].upper(), x)
    x = re.sub(r"(?<=[ɡfɐ])t(?=i(?:ːə|ːɐ|[tT]|s[tT]|s[tT]ə)?$)", "T", x)               # vigtig, hurtigt
    x = re.sub(r"(?<=[aæɑɛeiouyøœɔʌɒɐː])v$", "w", x)                          # liv, krav, erhverv
    x = re.sub(r"(?<=[aæɑɛeiouyøœɔ]ː)v(?=[əɐ])", "V", x)                      # leve, prøver
    x = re.sub(r"(?<=[pbtdkɡfvsPTKjwðnml])ʁə", "ʁɐ", x)
    return re.sub(r"ɐ\.*[ɐə]+", "ɐ", re.sub(r"s([ptk])", lambda m: "s" + m[1].upper(), x))


_CLUSTERS = (("hv", "v"), ("hj", "j"), ("gj", "ɡj"), ("ng", "ŋ"), ("nk", "ŋK"), ("ndt", "nT"), ("nds", "ns"), ("nd", "n"), ("ldt", "lT"), ("lds", "ls"), ("ld", "l"), ("dt", "T"),
             ("dst", "sT"), ("ds", "s"), ("sch", "ɕ"), ("sj", "ɕ"), ("sh", "ɕ"), ("ch", "ɕ"), ("ck", "K"), ("ph", "f"), ("th", "t"), ("qu", "kv"), ("gt", "ɡT"), ("wh", "v"), ("gh", "ɡ"))
_TAILS = sorted(_TAIL, key=len, reverse=True)

_ORDINAL = dict(enumerate("""første anden tredje fjerde femte sjette syvende ottende niende tiende ellevte tolvte trettende fjortende
femtende sekstende syttende attende nittende tyvende""".split(), 1)) | {30: "tredivte"}

# short forms with a point inside come as two words: f.eks., bl.a., m.m.
_PAIR = {("f", "eks"): "for", ("f", "eksempel"): "for", ("bl", "a"): "blandt", ("bl", "a", ""): "andet", ("m", "m"): "med", ("m", "m", ""): "mere"}


# words inside numbers that may be left out, and the digit 1, said en or et
_IN_NUMBERS = {"(hundrede)": ["(h)(u)(n)(ɐ)(ð)", "(h)(u)(n)(ɐ)(l)"], "(og)": ["(ʌ)", "(ɔ)", "(ɑ)"],
               "(1)": ["en", "ɪd", "ɛt"]}


_TRUE_AA = re.compile("kana?an|baal|isaa[ck]|saab|maas|transvaal|salaam|afrika|haag$|aaron|israa|kaaba|aachen|saar")


class Danish(RuleG2P):
    lang = "da"
    SHORT = {"ca": "cirka", "kr": "kroner", "mia": "milliarder", "mio": "millioner", "pga": "på grund af", "dvs": "det vil sige", "evt": "eventuelt",
             "hhv": "henholdsvis", "jf": "jævnfør", "mv": "med videre", "mm": "med mere", "mfl": "med flere", "skt": "sankt", "eks": "eksempel",
             "inkl": "inklusive", "ekskl": "eksklusive", "ift": "i forhold til", "ifm": "i forbindelse med", "vedr": "vedrørende", "tlf": "telefon", "stk": "styk"}

    PARTS = {"1/2": "en halv", "1/3": "en tredjedel", "2/3": "to tredjedele", "1/4": "en fjerdedel", "3/4": "tre fjerdedele"}

    def number(self, digits: str) -> list[str] | None:
        n = super().number
        if re.fullmatch(r"1[1-9]\d\d", digits):                       # 1997: nitten hundrede syv og halvfems
            if digits[2:] == "00":
                return n(digits[:2]) + ["hundrede"]
            return n(digits[:2]) + ["(hundrede)"] + (["og"] + n(digits[3]) if digits[2] == "0" else n(digits[2:]))
        if digits == "1":                                              # formel et, but en meter
            return ["(1)"]
        if re.fullmatch(r"20[0-9][1-9]|20[1-9]0", digits):             # 2009: to tusind og ni
            return n(digits[0]) + ["tusind", "(og)"] + n(str(int(digits[2:])))
        if re.fullmatch(r"\d{1,2}\.\d\d", digits):                    # a time, 14.30
            return n(digits.split(".")[0]) + n(digits.split(".")[1])
        return n(digits)

    def _tokens(self, text):
        out = []
        for t, span, ps in super()._tokens(text):
            if t.isdigit() and len(t) < 3 and re.match(r"\. ?[a-zæøå]", text[span[1]:]):      # den 8. juli
                ps = self._ordinal(int(t)) or ps
            elif t == "A" and re.match(r"-?\d", text[span[1]:]):               # A4: the letter, not ampere
                ps = ["(a)"]
            out.append((t, span, ps))
        return out

    def _ordinal(self, n: int) -> list[str] | None:
        if n in _ORDINAL:
            return [_ORDINAL[n]]
        if 20 < n < 40:
            return super().number(str(n % 10)) + ["og", _ORDINAL[n - n % 10]]
        return None

    def _stressed(self, s: str, groups: list[str]) -> int:
        """Which vowel (counted from 0) carries the stress."""
        n = len(groups)
        if n <= 1:
            return 0
        count = lambda x: len(re.findall(r"[aeiouyæøå]", re.sub(r"eu|au", "a", x)))      # noqa: E731
        for suf in _LOAN_STRESS:
            for end in _LOAN_END:
                if not s.endswith(suf + end):
                    continue
                before = s[: len(s) - len(suf + end)]
                if len(before) < 2 or not any(ch in _V for ch in before):
                    continue
                if suf in ("el", "et", "in", "om", "on", "id", "at", "ur", "al", "ale", "ent", "ine", "ens", "ans", "ik") and (count(before) < (2 if suf in ("el", "et", "in", "on") else 1) or suf in ("el", "et") and end in ("", "s", "en")):
                    continue
                return min(n - 1, count(before) + (1 if suf in ("itet", "iel") else 0))
        if n >= 3 and re.search(r"[^aeiouyæøå]iske?$|[^aeiouyæøå]isket$", s):
            return n - (2 if s.endswith("isk") else 3)
        if _LATE_I.search(s) and s.endswith(("ogi", "afi", "omi", "eri", "osofi", "oni", "ati", "eti", "ori", "etri", "ogien", "omien", "erier", "eriet", "ofi", "rgi", "emi", "akti", "arti", "partiet")):
            return n - (1 if s[-1] == "i" else 2)
        m = re.search(r"er(erende|ende|ede|ingerne|ingens|ingen|inger|ing|er|et|es|e|t)$", s)
        if m and n >= 3 and not re.search(r"(?:[nldb]dr|obr)ere?$|^allerede$", s):
            stem = s[: m.start()]
            if m[1] == "er" and not re.search(r"[æøåe]$|^[^aeiouyæøå]*$", stem) or m[1] in ("ede", "ende") and re.search(r"[aeiouy].*[^aeiouyæøåd]$", stem) and s[-6:] != "tyrede":
                return count(stem)
            if (re.search(r"(?:[aeiouy][^aeiouyæøå]{1,2}|[iu]|[nks]tr|ss|ll)$", stem) and count(stem) >= 2 or re.search(r"(?:rd|rk|kt|nt|pt|ns|lt|rt|sk|st)$", stem) and m[1] not in ("e", "es") and count(stem)
                    or m[1] in ("et", "ede", "ing", "er", "ende") and count(stem) >= 1 and re.search(r"[aeiou][^aeiouyæøå]$", stem)) and not re.search(r"(?:ig|elig|nd|ed|el)$", stem):
                return count(stem)
        for p in ("be", "ge", "er", "for", "und"):
            if s.startswith(p) and len(s) > len(p) + 2 and not re.fullmatch(r"[^aeiouyæøå]+e[nrstd]{0,3}", s[len(p):]) and not _NOT_PREFIX.match(s) and s[len(p)] not in _V:
                return 1
        return 0

    def _letters(self, s: str, at: int | None = None) -> str:
        """One part of a word (no compound) by the letter rules; at: the number of the stressed vowel."""
        parts = re.findall(r"eu|au|[aeiouyæøå]|[^aeiouyæøå]+", s)
        vowels = [p for p in parts if p[0] in _V]
        at = self._stressed(s, vowels) if at is None else at
        out: list[str] = []
        v, k, n = -1, 0, len(parts)
        while k < n:
            u = parts[k]
            start = k == 0
            if u[0] not in _V:                                       # consonants that open a syllable or stand between vowels
                prev = parts[k - 1] if k else ""
                nxt = parts[k + 1] if k + 1 < n else ""
                out.append(self._consonants(u, prev, nxt, v, at, start))
                k += 1
                continue
            v += 1
            c = parts[k + 1] if k + 1 < n and parts[k + 1][0] not in _V else ""
            nxt = parts[k + 2] if c and k + 2 < n else ""
            last_v = v == len(vowels) - 1
            after_r = bool(out) and out[-1].endswith("ʁ")
            if v and out and k and parts[k - 1][0] in _V:
                out.append(".")
            if u in ("eu", "au"):
                out.append("œw" if u == "eu" else "ɑw")
                k += 1
                continue
            if v > at and u == "e":                                  # unstressed e
                tail = "".join(parts[k:])
                hit = _WEAK_END.get(tail)
                if hit:
                    out.append(hit)
                    return "".join(out)
                if c[:1] == "r":
                    out.append("ɐ")
                    parts[k + 1] = c[1:]
                    if not parts[k + 1]:
                        del parts[k + 1]
                        n -= 1
                    k += 1
                    continue
                out.append("ɛ" if len(c) > 1 and tail not in _WEAK else "ə")
                k += 1
                continue
            if v != at:                                              # other unstressed vowels
                if u == "i" and c in ("g", "gt", "gst", "gs") and nxt in ("", "e") and v > at:
                    out.append({"g": "i" if not nxt else "iː", "gt": "it", "gst": "ist", "gs": "is"}[c])
                    k += 2
                    continue
                if u == "u" and c == "m" and not nxt:                  # museum, publikum
                    out.append("ɔ")
                elif u == "i" and c[:2] == "ng":
                    out.append("e")
                elif u == "i":
                    out.append("e" if v == 0 and len(c) > 1 and re.match(r"i[mn][^mn]", s) else "i")     # information
                elif c[:1] == "r" and (len(c) > 1 or not nxt):
                    out.append({"a": "ɑ", "e": "ɛɐ", "o": "ɒ", "u": "uɐ", "i": "iɐ", "y": "yɐ", "æ": "ɛɐ", "ø": "øɐ", "å": "ɒ"}[u])
                    parts[k + 1] = c[1:]
                    if not parts[k + 1]:
                        del parts[k + 1]
                        n -= 1
                elif u == "e" and len(c) > 1 and not (_OPENS_NEXT.fullmatch(c) or v == 0 and s.startswith("be")):
                    out.append("ɛ")
                elif u == "o" and len(c) > 1 and not _OPENS_NEXT.fullmatch(c):
                    out.append("ʌ")
                elif u == "a" and (after_r or c[:1] in tuple("mpbfkgv") and len(c) > 1):
                    out.append("ɑ")
                else:
                    out.append(_VOWEL[u][2])
                k += 1
                continue
            # the stressed vowel
            if c:
                r = _soft(u, c, nxt)
                if r:
                    x = r[0]
                    out.append(_AFTER_R.get(x, x) if after_r else x)
                    if r[1]:
                        parts[k + 1] = r[1]
                    else:
                        del parts[k + 1]
                        n -= 1
                    k += 1
                    continue
            if c[:1] == "r":
                long = c == "r" and nxt == "e" or c == "r" and not nxt or c == "rr"
                x = _BEFORE_R[u][0 if long else 1]
                if c == "r" and nxt and nxt != "e":                  # r opens the next syllable
                    out.append(_VOWEL[u][0] if u != "a" else "ɑː")
                    k += 1
                    continue
                if u == "o" and c in ("rd", "rt", "rn") or u == "o" and c == "r" and not nxt:
                    x = "oɐ"
                rest = c[1:] if c != "rr" else ""
                if rest in ("d",) and (not nxt):
                    rest = ""
                if not rest and nxt == "e" and "".join(parts[k + 2:]) in ("e", "er", "ere", "es"):
                    out.append(x + ("s" if parts[-1] == "s" else ""))
                    return "".join(out) if x.endswith("ɐ") else "".join(out[:-1]) + x + "ɐ" + ("s" if parts[-1] == "s" else "")
                if not rest and nxt == "e" and x.endswith("ɐ"):
                    x = x + "."
                out.append(x)
                if rest:
                    parts[k + 1] = rest
                elif c:
                    del parts[k + 1]
                    n -= 1
                k += 1
                continue
            single = len(c) == 1 and c != "x"
            long = not c or u == "e" and c == "t" and k > 1 and parts[k - 1] in ("t", "lt") and parts[k - 2] == "i" or single and u in "iuyåæ" and c == "n" and s != "in" or single and (nxt != "" or c not in "mnk" and not (c in "tp" and u in "aeoiuæø"))
            long = long or u == "a" and c == "nsk" and v > 0        # cubansk
            x = _VOWEL[u][0 if long else 1]
            if not long:
                if u == "a" and (c[0] in "mpbfkgvx" or c[:2] in ("ng", "nk")):
                    x = "ɑ"
                elif u == "i" and (c[:2] in ("ll", "ld", "sk", "ss", "lt", "tt", "lm", "ks", "st") or not nxt and single and (c != "k" or v)):
                    x = "i"
                elif u == "i" and c == "kk" and v and not after_r:     # musikken
                    x = "i"
                elif u == "u" and (c[:2] in ("ll", "ld", "lt", "ss", "sk", "tt", "sl", "ks") or not nxt and single and c not in "mn"):
                    x = "u"
                elif u == "y" and c[:2] in ("nd", "ng", "kk", "nk", "gt", "ld", "mp"):
                    x = "ø"
                elif u == "ø" and c[0] in "nm":
                    x = "œ"
                elif u == "o" and c[:2] in ("st",):
                    x = "ʌ"
            if after_r:
                x = _AFTER_R.get(x, x)
            out.append(x)
            k += 1
        return "".join(out)

    def _consonants(self, c: str, prev: str, nxt: str, v: int, at: int, start: bool) -> str:
        """A stretch of consonant letters; v is the number of the vowel before it."""
        front = nxt[:1] in tuple("eiyæø") and nxt != ""
        end = not nxt
        strong = start or v + 1 == at or nxt[:1] in tuple("aiouyæøå") and nxt != "" and not end      # the syllable it opens has a full vowel
        out, i, n = [], 0, len(c)
        while i < n:
            r = c[i:]
            first = i == 0
            if len(r) > 1 and r[0] == r[1] and r[0] != "d":
                i += 1
                if r[0] == "c":
                    out.append("ks" if front else "k")
                    i += 1
                continue
            for g, y in _CLUSTERS:
                if not r.startswith(g):
                    continue
                if g == "hv" or g == "hj" or g == "gj" or g == "lj":
                    if not (first and start):
                        continue
                    y = {"hv": "v", "hj": "j", "gj": "ɡj", "lj": "lj"}[g]
                elif g == "nd":
                    if r[2:3] == "r" or nxt and nxt[0] not in "e" and not r[2:]:
                        continue
                    if prev in ("", None):
                        continue
                elif g == "ld":
                    if r[2:3] == "r" or nxt and nxt[0] not in "e" and not r[2:]:
                        continue
                elif g == "ds" and not prev:
                    continue
                elif g == "ti":
                    continue
                elif g == "sj" or g == "ch" or g == "sh":
                    y = "k" if g == "ch" and r[2:3] in ("r", "l") else "ɕ"
                elif g == "ng" and r[2:3] == "" and nxt and nxt[0] in "aou":
                    y = "ŋɡ"
                out.append(y)
                i += len(g)
                break
            else:
                x = r[0]
                opens = strong and (first and (start or not end) and len(r) >= 1 or not first)
                if x == "d":
                    if r[1:2] == "r" and prev not in ("e", "æ") or r[1:2] == "r" and v < at:
                        y = "d"
                    elif r[:2] == "dd":
                        y = "ð"
                        i += 1
                    elif first and prev and not (strong and nxt and v + 1 == at) and (end or nxt or len(r) > 1) and not (len(r) == 1 and nxt and nxt[0] not in "e" and strong and v != at):
                        y = "ð"
                    else:
                        y = "d"
                elif x in "ptkbg":
                    y = _STOP[x]
                    if x == "g" and first and prev and end and len(r) == 1 and v != at:
                        y = ""
                    if x in "ptk" and not (strong and (i + 1 >= n or r[1:2] in ("r", "l", "j", "v")) and not (i and c[i - 1] == "s")) and not start:
                        y = {"p": "P", "t": "T", "k": "K"}[x]
                    elif x in "ptk" and i and c[i - 1] == "s":
                        y = {"p": "P", "t": "T", "k": "K"}[x]
                elif x == "c":
                    y = "s" if front and len(r) == 1 else "K" if end else "k"
                elif x == "q":
                    y = "k"
                elif x == "x":
                    y = "s" if start and first else "Ks"
                elif x == "z":
                    y = "s"
                elif x == "w":
                    y = "v"
                elif x == "h":
                    y = "h" if len(r) == 1 and not end else ""
                elif x == "v":
                    y = "v"
                elif x == "r":
                    y = "ʁ" if not end else "ɐ"
                else:
                    y = x
                out.append(y)
                i += 1
        return "".join(out)

    def _part(self, s: str) -> tuple[str, ...] | None:
        """A known stem with a regular ending."""
        if s in STEMS:
            return STEMS[s]
        of = lambda x: STEMS.get(x) or (WORDS.get(x) if len(x) > 4 else None)      # noqa: E731
        for k in range(min(7, len(s) - 2), 0, -1):
            stem, end = s[:-k], s[-k:]
            if end not in _ENDINGS:
                continue
            e = _ENDINGS[end]
            r = of(stem)
            if not r and end[0] == "e" and of(stem + "e"):
                r = tuple(x[:-1] if x[-1] == "ə" else x for x in of(stem + "e"))
            if not r and len(stem) > 3 and stem[-1] == stem[-2]:
                r = of(stem[:-1])
            if not r:
                continue
            if end[0] == "e" and k > 0:                              # a short vowel before soft d opens: tið, tiːðən
                r = tuple(re.sub(r"([aɛeiouyøœɔ])(ð|w)$", lambda m: {"a": "æː"}.get(m[1], m[1] + "ː") + m[2], x) if stem not in ("fred", "bred", "sted", "hav") else x for x in r)
            return tuple(x + e for x in r)
        return None

    def _known(self, s: str) -> bool:
        if s in STEMS or s in ROOTS or s in _TAIL or s in WORDS and len(s) > 3:
            return True
        for k in range(1, min(6, len(s) - 2)):
            stem, end = s[:-k], s[-k:]
            if end in _ENDINGS and (stem in STEMS or stem in ROOTS or end[0] == "e" and (stem + "e" in ROOTS or stem + "e" in STEMS)
                                    or len(stem) > 3 and stem[-1] == stem[-2] and (stem[:-1] in STEMS or stem[:-1] in ROOTS)):
                return True
        return False

    def _split(self, s: str) -> tuple[str, str] | None:
        """The two halves of a compound: both known, or the first known and the second splits again."""
        best = None
        has = lambda x: x in STEMS or x in ROOTS or len(x) > 3 and x in WORDS      # noqa: E731
        for linked in (False, True):                    # klasse-side before klasses-ide
            for k in range(len(s) - 2, 1, -1):
                a, b = s[:k], s[k:]
                onset = re.match(r"[^aeiouyæøå]*", b).group()
                if onset and onset not in _ONSETS or not any(ch in _V for ch in b):
                    continue
                if has(a) == linked:
                    continue
                if linked and a[-1] == "e" and len(b) < 4:
                    continue
                if linked and not (a[-1] in "se" and len(a) > 3 and has(a[:-1]) or a.endswith("er") and len(a) > 3 and has(a[:-2])):
                    continue
                if self._known(b) and (len(b) > 2 or b in ("ø", "by", "is", "år", "sø")) and b not in _NO_PART:
                    return a, b
                if len(a) >= 4 and len(b) >= 5 and best is None and b[0] not in _V and self._split(b):
                    best = (a, b)
        return best

    @functools.cached_property
    def _lex(self):
        return C.load_lexicon("da.tsv.gz")[0]

    def _listed(self, s: str) -> tuple[str, ...]:
        """The dictionary's pronunciations of a word, or of the known words it is made of."""
        r = self._lex.get(s)
        if r:
            return tuple(r.split("|"))
        if len(s) > 3 and s[-1] == "s" and (r := self._lex.get(s[:-1])):       # a genitive
            return tuple(x + "s" for x in r.split("|"))
        best = None
        for k in range(3, len(s) - 2):                              # a compound, with or without s or e between
            b = self._lex.get(s[k:]) or s[-1] == "s" and len(s) - k > 4 and (self._lex.get(s[k:-1]) or "").replace("|", "s|") + "s"
            if not b or b == "s" or not any(ch in _V for ch in s[k:]):
                continue
            for a, link, cost in ((s[:k], "", 0), (s[:k - 1], s[k - 1], 1)):
                r = self._lex.get(a) if len(a) > 2 and (not link or link in "se") else None
                if r and any(ch in _V for ch in a):
                    c = cost + 6 * (min(len(a), len(s) - k) < 4) - min(len(a), len(s) - k) / 9
                    if best is None or c < best[0]:
                        best = c, r.split("|")[0] + {"": "", "s": "s", "e": "ə"}[link] + "." + b.split("|")[0]
        return (best[1],) if best else ()

    @functools.lru_cache(maxsize=20000)
    def _read(self, s: str) -> tuple[str, ...]:
        """The pronunciations of a word on its own."""
        return WORDS.get(s) or self._listed(s) or self._ruled(s)

    @functools.lru_cache(maxsize=20000)
    def _ruled(self, s: str) -> tuple[str, ...]:
        """By the spelling rules."""
        if s in _TAIL:
            return (_TAIL[s],)
        r = self._part(s)
        if r:
            return r
        piece = lambda x: (_FIRST[x],) if x in _FIRST and x != s else STEMS.get(x) or self._read(x)      # noqa: E731
        if s not in ROOTS:
            m = _LINKED.match(s)
            p = m.groups() if m and re.match(r"[^aeiouyæøå]*", m[2]).group() in _ONSETS | {""} else self._split(s)
            if p:
                a, b = (piece(x) for x in p)
                return tuple(a[min(k, len(a) - 1)] + "." + b[min(k, len(b) - 1)] for k in range(min(max(len(a), len(b)), 3)))
        for t in _TAILS:
            if s.endswith(t) and len(s) > len(t) + 1 and any(ch in _V for ch in s[:-len(t)]):
                if t.startswith("ering") and not re.search(r"[aeiouyæøå][^aeiouyæøå]+$|i$", s[:-len(t)]) or s in ROOTS and t in ("som", "vis", "bar", "løs", "eri"):
                    continue
                stem = s[:-len(t)]
                full = not _STRESSED_TAIL.match(t) or stem in STEMS or _PREFIX.match(stem)
                return tuple(x + "." + _TAIL[t] for x in (self._read(stem) if full else (self._letters(stem, 99),)))
        m = re.match(r"for(?=and|ans|ene|ure|ær|æl|år|ag|arg|åb)(.{3,})", s)
        if m:                                                        # forandre, forening
            return tuple("fʌ." + y for y in self._read(m[1])[:3])
        m = _PREFIX.match(s)
        if m and re.match(r"[^aeiouyæøå]*", m[2]).group() in _ONSETS and (m[1] not in ("for", "om", "an", "mis", "bi", "sam", "u", "gen", "und") or m[1] == "mod" and m[2][:1] != "n" or self._known(m[2])):
            a = {"u": "u", "inter": "entɐ", "super": "suːpɐ", "af": "ɑw"}.get(m[1]) or piece(m[1])[0]
            return tuple(a + "." + y for y in self._read(m[2])[:3])
        return (self._letters(s),)

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        if word in _IN_NUMBERS:
            return _IN_NUMBERS[word]
        if word in WORDS and word[0] == "(":
            return list(WORDS[word])
        s = re.sub(r"[^a-zæøå]", "", word.translate(_FOLD))
        if "aa" in s and s not in WORDS and s not in self._lex and not _TRUE_AA.search(s):       # the spelling before 1948: paa, gaar
            s = s.replace("aa", "å")
        s = _PAIR.get((s, after), _PAIR.get((before, s, ""), s))
        if not s:
            return []
        if not any(ch in _V for ch in s):
            r = (".".join(self._letter_names[ch] for ch in s),)
        else:
            r = self._read(s)
        r = [_weaken(x) for x in r]
        return list(dict.fromkeys(_heard(r[min(k, len(r) - 1)] if k > 1 else r[0], k) for k in range(4)))

    _letter_names = dict(b="beː", c="seː", d="deː", f="ɛf", g="ɡeː", h="hɔː", j="jʌð", k="kɔː", l="ɛl", m="ɛm", n="ɛn", p="peː", q="kuː",
                         r="ɛɐ", s="ɛs", t="teː", v="veː", w="dʌbəlveː", x="ɛks", z="sɛt")


def build() -> Danish:
    return Danish()
