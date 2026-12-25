"""Norwegian text front-end: Bokmål as read aloud in Urban East Norwegian (Oslo and around).

A word is read in this order: the table of irregular words, the word list (data/lex/nb.tsv.gz: words
that the rules read in another way than the NST lexicon, see scripts/build_nordic_lexicon.py), an
irregular stem with a regular ending, a compound of known parts, and the letter rules. The rules
find the stressed vowel first, because length and quality hang on it. r joins a following t, d, n,
l or s to one retroflex sound, also across words.
"""
from __future__ import annotations

import functools
import re

from . import _eu_common as C
from . import _nl_names as names
from ._rules import RuleG2P

_V = "aeiouyæøå"
_FOLD = str.maketrans({"ä": "æ", "ö": "ø", "ü": "y", "à": "a", "á": "a", "â": "a", "ã": "a", "è": "e", "ê": "e", "ë": "e",
                       "í": "i", "î": "i", "ï": "i", "ó": "o", "ò": "o", "ô": "o", "õ": "o", "ú": "u", "û": "u",
                       "ç": "s", "ñ": "n", "š": "s", "č": "c", "ž": "s", "ø": "ø", "ð": "d", "þ": "t"})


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
xray=ɛksɾæɪ youtube=jʉːtjʉːb iphone=ɑɪfʊn facebook=fæɪsbʊk e-post=eːpɔst email=iːmæɪl e-mail=iːmæɪl www=veː.veː.veː
sikkerhet=sɪkəɾheːt sikkerheten=sɪkəɾheːtən enhet=eːnheːt enheten=eːnheːtən enheter=eːnheːtəɾ enhetene=eːnheːtənə uavhengighet=ʉː.ɑːvhɛŋiheːt
tjenestemann=tjeːnəstəmɑn tjenestemenn=tjeːnəstəmɛn atlanterhavet=ɑtlɑntəɾhɑːvə(t) stillehavet=stɪləhɑːvə(t) etterpå=ɛtəɾpoː foregå=foːɾəɡoː foregår=foːɾəɡoːɾ gjennomgå=jɛnɔmɡoː gjennomgår=jɛnɔmɡoːɾ tiår=tiː.oːɾ tiårene=tiː.oːɾənə
reisebyrå=ɾæɪsəbyɾoː byrå=byɾoː innså=ɪnsoː platå=plɑtoː innpå=ɪnpoː bakpå=bɑːkpoː dinosaurer=dinusæʉɾəɾ dinosaurene=dinusæʉɾənə kopi=kupiː kopier=kupiːəɾ sovjetunionen=sɔvjətʉniuːnən sovjetunionens=sɔvjətʉniuːnəns
bakterie=bɑkteːɾiə bakterier=bɑkteːɾiəɾ bakterien=bɑkteːɾiən bakteriene=bɑkteːɾiənə materie=mɑteːɾiə materien=mɑteːɾiən arterier=ɑʈeːɾiəɾ imperiet=ɪmpeːɾiə(t) imperium=ɪmpeːɾiʉm ministeriet=minɪsteːɾiə(t) kavaleriet=kɑvɑləɾiːə(t)
armenia=ɑɾmeːniɑ slovenia=ʂluveːniɑ nigeria=niɡeːɾiɑ karenia=kɑɾeːniɑ algerie=ɑlʃəɾiː slakterier=ʂlɑktəɾiːəɾ slakteriene=ʂlɑktəɾiːənə malerier=mɑːləɾiːəɾ hulemalerier=hʉːləmɑːləɾiːəɾ veggmalerier=vɛɡmɑːləɾiːəɾ trykkeriet=tɾʏkəɾiːə(t)
seriøs=sæɾiøːs seriøst=sæɾiøːst seriøse=sæɾiøːsə billigere=bɪliəɾə dynastiet=dynɑstiːə(t) dynasti=dynɑstiː østerrike=œstəɾiːkə kolonien=kuluniːən koloni=kuluniː kolonier=kuluniːəɾ forhåpentligvis=fɔɾhoːpəntliviːs
halvkule=hɑlkʉːlə halvkulen=hɑlkʉːlən krigføring=kɾiːɡføːɾɪŋ krigføringen=kɾiːɡføːɾɪŋən lovgivningen=loːvjiːvnɪŋən lovgivning=loːvjiːvnɪŋ lovforslaget=loːvfɔʂlɑːɡə(t) lovforslag=loːvfɔʂlɑːɡ håndskrift=hɔnskɾɪft
cyanursyre=syː.ɑnʉːɾsyːɾə cyanurinsyre=syː.ɑnʉɾiːnsyːɾə sikkerhets=sɪkəɾheːts brasil=bɾɑsiːl alaska=ɑlɑskɑ molekylene=muləkyːlənə molekyler=muləkyːləɾ vannmolekyler=vɑnmuləkyːləɾ 
og=ɔ|ɔɡ i=iː|i jeg=jæɪ|jɛɪ meg=mæɪ|mɛɪ deg=dæɪ|dɛɪ seg=sæɪ|sɛɪ det=deː|de|dɛ de=diː|di dem=dɛm er=æːɾ|æɾ|ɛɾ en=eːn|ən|ɛn
et=ɛt|ət|eːt ett=ɛt én=eːn av=ɑː(v)|ɑ(v)|ɑːv til=tɪl|te på=poː|pɔ å=oː|ɔ som=sɔm at=ɑt har=hɑːɾ|hɑɾ ha=hɑː den=dɛn
han=hɑn hun=hʉn ham=hɑm vi=viː|vi du=dʉː|dʉ dere=deːɾə hva=vɑː|vɑ hvem=vɛm hvor=vʊɾ|vuːɾ hvorfor=vʊɾfɔɾ
hvordan=vʊɖɑn|vʊɾdɑn hver=væːɾ|væɾ hvert=væʈ hvis=vɪs hvilken=vɪlkən hvilket=vɪlkət hvilke=vɪlkə når=nɔɾ|noːɾ
nå=noː|nɔ da=dɑː|dɑ så=soː|sɔ der=dæːɾ|dæɾ her=hæːɾ|hæɾ derfor=dæɾfɔɾ dermed=dæɾmeː|dæɾmeːd
dersom=dæʂɔm herfra=hæːɾfɾɑ derfra=dæːɾfɾɑ med=meː(d)|mɛ(d)|meː ved=veː|veːd|vɛ om=ɔm for=fɔɾ fra=fɾɑː|fɾɑ
mot=muːt|mut men=mɛn ikke=ɪkːə ikkje=ɪçːə eller=ɛlːəɾ enn=ɛn inn=ɪn ut=ʉːt opp=ɔp|ʊp ned=neːd|neː oss=ɔs vår=voːɾ
vårt=voʈ|vɔʈ våre=voːɾə min=miːn|mɪn din=diːn|dɪn sin=siːn|sɪn mitt=mɪt ditt=dɪt sitt=sɪt mine=miːnə dine=diːnə
sine=siːnə noe=nuːə noen=nuːən noensinne=nuːənsɪnːə annet=ɑːnt|ɑnːət annen=ɑnːən andre=ɑndɾə alle=ɑlːə alt=ɑlt
også=ɔsːɔ|ɔɡsɔ over=oːvəɾ under=ʉnːəɾ etter=ɛtːəɾ mellom=mɛlːɔm gjennom=jɛnːɔm være=væːɾə vært=væʈ var=vɑːɾ|vɑɾ
ble=bleː|ble blir=bliːɾ|blɪɾ blitt=blɪt bli=bliː skal=skɑl kan=kɑn vil=vɪl må=moː|mɔ ville=vɪlːə skulle=skʉlːə|skʊlːə
kunne=kʉnːə kunnet=kʉnːət måtte=mɔtːə hadde=hɑdːə hatt=hɑt gjør=jøːɾ gjøre=jøːɾə gjort=juːʈ|jɔʈ gjorde=juːɾə|juːɖə
får=foːɾ|fɔɾ få=foː fått=fɔt går=ɡoːɾ gå=ɡoː gått=ɡɔt gikk=jɪk gir=jiːɾ gi=jiː ga=ɡɑː gav=ɡɑːv gitt=jɪt gis=jiːs
fikk=fɪk si=siː sier=siːəɾ sa=sɑː sagt=sɑkt sagde=sɑ ser=seːɾ se=seː så=soː|sɔ sett=sɛt står=stoːɾ sto=stuː stod=stuː
mer=meːɾ mest=meːst|mɛst mye=myːə myk=myːk mange=mɑŋːə flere=fleːɾə flest=fleːst|flɛst få=foː denne=dɛnːə dette=dɛtːə
disse=dɪsːə hans=hɑns hennes=hɛnːəs henne=hɛnːə deres=deːɾəs dets=deːts dens=dɛns selv=sɛl sjøl=ʃœl selve=sɛlvə
siden=siːdən sida=siːdɑ før=føːɾ|fœɾ hos=hʊs uten=ʉːtən blant=blɑnt bare=bɑːɾə mens=mɛns fordi=fɔɖiː|fɔɾdiː slik=ʂliːk|sliːk
slike=ʂliːkə|sliːkə to=tuː tre=tɾeː fire=fiːɾə fem=fɛm seks=sɛks sju=ʃʉː syv=syːv åtte=ɔtːə ni=niː ti=tiː elleve=ɛlːvə|ɛlvə
tolv=tɔl|tɔlv tretten=tɾɛtːən fjorten=fjuʈən femten=fɛmtən seksten=sæɪstən|sɛkstən sytten=sœtːən|sʏtːən atten=ɑtːən
nitten=nɪtːən tjue=çʉːə tyve=tyːvə tretti=tɾɛti førti=fœʈi|føːʈi femti=fɛmti seksti=sɛksti sytti=sœtːi|sʏtːi åtti=ɔti
nitti=nɪti hundre=hʉndɾə tusen=tʉːsən første=fœʂtə først=fœʂt andre=ɑndɾə tredje=tɾeːdjə fjerde=fjæːɾə sjette=ʃɛtːə
sjuende=ʃʉːənə|ʃʉːəndə åttende=ɔtənə|ɔtəndə niende=niːənə|niːəndə tiende=tiːənə|tiːəndə millioner=mɪliuːnəɾ
million=mɪliuːn milliard=mɪljɑɖ|mɪliɑɾd milliarder=mɪljɑɖəɾ|mɪliɑɾdəɾ ja=jɑː nei=næɪ jo=juː nok=nɔk noka=nuːkɑ
aldri=ɑldɾi alltid=ɑltiːd|ɑltiː ofte=ɔftə igjen=ijɛn hjem=jɛm hjemme=jɛmːə inne=ɪnːə ute=ʉːtə oppe=ɔpːə nede=neːdə
fram=fɾɑm frem=fɾɛm langs=lɑŋs samt=sɑmt både=boːdə enten=ɛntən verken=væɾkən samme=sɑmːə egen=eːɡən eget=eːɡət
egne=eːɡnə|æɪnə egentlig=eːɡəntli deretter=dæːɾɛtəɾ|dæɾɛtːəɾ dessuten=dɛsʉːtən dessverre=dɛsværːə likevel=liːkəvɛl ifølge=ifœlɡə man=mɑn poeng=pʊ.ɛŋ poenget=pʊ.ɛŋə ol=uːɛl generelt=ɡenəɾɛlt|ʃenəɾɛlt generell=ɡenəɾɛl|ʃenəɾɛl generelle=ɡenəɾɛlə|ʃenəɾɛlə cirka=sɪɾkɑ show=ʃɔv|ʃɔʊ design=dɪsɑɪn oktober=ɔktuːbəɾ
kanskje=kɑnʃə|kɑnʃɛ nesten=nɛstən nettopp=nɛtɔp|nɛtʊp sammen=sɑmːən tilbake=tɪlbɑːkə omtrent=ɔmtɾɛnt mindre=mɪndɾə
minst=mɪnst større=stœɾːə størst=stœʂt største=stœʂtə bedre=beːdɾə|bɛdɾə best=bɛst beste=bɛstə eldre=ɛldɾə lenger=lɛŋːəɾ
verre=væɾə verst=væʂt verste=væʂtə gode=ɡuːə|ɡuːdə god=ɡuː|ɡuːd godt=ɡɔt gutt=ɡʉt ung=ʊŋ unge=ʊŋːə tung=tʊŋ tunge=tʊŋːə
kom=kɔm komme=kɔmːə kommer=kɔmːəɾ kommet=kɔmːət tok=tuːk lot=luːt dro=dɾuː lo=luː slo=ʂluː|sluː tro=tɾuː tror=tɾuːɾ
trodde=tɾʊdːə bodde=bʊdːə bor=buːɾ bo=buː ord=uːɾ vet=veːt vite=viːtə visste=vɪstə las=lɑːs la=lɑː legge=lɛɡːə lagt=lɑkt
sin=siːn|sɪn burde=bʉɖə|bʉːɾdə bør=bœɾ|bøːɾ tør=tœɾ|tøːɾ hvorvidt=vʊɾvɪt hvorav=vʊɾɑːv hvorpå=vʊɾpoː hvite=viːtə
hvit=viːt hvitt=vɪt ganger=ɡɑŋːəɾ gang=ɡɑŋ ingen=ɪŋːən ingenting=ɪŋːəntɪŋ intet=ɪntət hverandre=værɑndɾə hverken=væɾkən
hverdag=væːɾdɑːɡ mannen=mɑnːən uke=ʉːkə uken=ʉːkən uker=ʉːkəɾ dag=dɑːɡ dager=dɑːɡəɾ|dɑːəɾ dagen=dɑːɡən dagens=dɑːɡəns
søndag=sœndɑːɡ|sœndɑ mandag=mɑndɑːɡ|mɑndɑ tirsdag=tiːʂdɑːɡ|tiʂdɑ onsdag=ʊnsdɑːɡ|ʊnsdɑ torsdag=tuːʂdɑːɡ|tɔʂdɑ
fredag=fɾeːdɑːɡ|fɾeːdɑ lørdag=løːɖɑːɡ|løːɾdɑ januar=jɑnʉɑːɾ februar=febɾʉɑːɾ mars=mɑʂ april=ɑpɾiːl mai=mɑɪ juni=jʉːni
juli=jʉːli august=æʉɡʉst september=sɛptɛmbəɾ oktober=ɔktuːbəɾ november=nuvɛmbəɾ desember=dəsɛmbəɾ|desɛmbəɾ
norge=nɔɾɡə norges=nɔɾɡəs norsk=nɔʂk norske=nɔʂkə nordmenn=nuːɾmɛn|nʊɾmɛn oslo=ʊʂlu|ʊslu bergen=bæɾɡən sverige=sværiə|sværjə
svensk=svɛnsk danmark=dɑnmɑɾk england=ɛŋlɑn engelsk=ɛŋəlsk engelske=ɛŋəlskə tyskland=tʏsklɑn frankrike=fɾɑŋkɾiːkə
usa=ʉːɛsɑː uk=jʉːkeːɪ|ʉːkoː eu=eːʉː fn=ɛfɛn tv=teːveː nato=nɑːtu cd=seːdeː dvd=deːveːdeː pc=peːseː bbc=biːbiːsiː|beːbeːseː
europa=æʉɾuːpɑ|œʉɾuːpɑ europeisk=æʉɾupeːɪsk|œʉɾupeːɪsk europeiske=æʉɾupeːɪskə|œʉɾupeːɪskə afrika=ɑːfɾikɑ asia=ɑːsiɑ
amerika=ɑmeːɾikɑ australia=æʉstɾɑːliɑ kina=çiːnɑ|ʃiːnɑ japan=jɑːpɑn india=ɪndiɑ russland=ɾʉslɑn new=njʉː york=jɔɾk|jɔːɾk
paris=pɑɾiːs london=lɔndɔn berlin=bæɭiːn|bæɾliːn washington=vɔʃɪŋtɔn the=də|ðə of=ɔv|əv and=ænd|ɛn
nummer=nʊmːəɾ sum=sʉm dum=dʊm dumme=dʊmːə munn=mʊn munnen=mʊnːən tunnel=tʉnɛl sukker=sʊkːəɾ
verden=væɖən|værdən verdens=væɖəns|værdəns verdenskrig=væɖənskɾiːɡ|værdənskɾiːɡ gjerne=jæːɳə stjerne=stjæːɳə|ʃæːɳə
stjerner=stjæːɳəɾ|ʃæːɳəɾ stjernen=stjæːɳən|ʃæːɳən jern=jæːɳ jernbane=jæːɳbɑːnə fjern=fjæːɳ fjerne=fjæːɳə fjernet=fjæːɳət
barn=bɑːɳ barna=bɑːɳɑ barnet=bɑːɳə barns=bɑːɳs gård=ɡoːɾ hard=hɑːɾ hardt=hɑʈ harde=hɑːɾə sammenheng=sɑmːənhɛŋ
kvinne=kvɪnːə venn=vɛn venner=vɛnːəɾ sønn=sœn sønner=sœnːəɾ datter=dɑtːəɾ far=fɑːɾ mor=muːɾ bror=bɾuːɾ søster=sœstəɾ
foreldre=fɔɾɛldɾə mennesker=mɛnəskəɾ menneske=mɛnəskə menneskelig=mɛnəskəli menneskelige=mɛnəskəliə
gammel=ɡɑmːəl gamle=ɡɑmlə gammelt=ɡɑmːəlt liten=liːtən lite=liːtə litt=lɪt lille=lɪlːə små=smoː stor=stuːɾ stort=stuːʈ
store=stuːɾə vei=væɪ veien=væɪən veier=væɪəɾ øy=œʏ øya=œʏɑ øyer=œʏəɾ øyene=œʏənə øye=œʏə øyne=œʏnə høy=hœʏ høyt=hœʏt høye=hœʏə
høyre=hœʏɾə høyere=hœʏəɾə høyest=hœʏəst høyeste=hœʏəstə venstre=vɛnstɾə tog=toːɡ|tuːɡ toget=tuːɡə|toːɡə lov=loːv loven=loːvən
lover=loːvəɾ dog=dɔɡ bok=buːk bøker=bøːkəɾ foten=fuːtən føtter=fœtːəɾ hode=huːdə|huːə hodet=huːdə|huːə hoder=huːdəɾ
nord=nuːɾ sør=søːɾ øst=œst|øst vest=vɛst nordlig=nuːɾli nordlige=nuːɾliə sørlige=søːɾliə sørlig=søːɾli fjord=fjuːɾ
jord=juːɾ jorden=juːɾən|juːɖən jorda=juːɾɑ jordens=juːɾəns|juːɖəns bord=buːɾ bort=bʊʈ borte=bʊʈə bra=bɾɑː kort=kɔʈ korte=kɔʈə
fort=fʊʈ sort=sʊʈ port=pʊʈ vond=vʊn vondt=vʊnt ost=ʊst onkel=ʊŋkəl orm=ʊɾm tom=tʊm tomt=tʊmt tomme=tʊmːə rom=ɾʊm rommet=ɾʊmːə
borger=bɔɾɡəɾ ovenfor=oːvənfɔɾ sove=soːvə sover=soːvəɾ sov=soːv åpen=oːpən åpent=oːpənt åpne=oːpnə åpnet=oːpnət
rundt=ɾʉnt grunn=ɡɾʉn lenge=lɛŋːə ekte=ɛktə skjønt=ʃœnt gjerde=jæːɾə ferd=fæːɾ verd=væːɾ|væɾd verdt=væʈ
stund=stʉn munk=mʊŋk junk=jʉŋk ungdom=ʊŋdɔm sjanse=ʃɑnsə|ʃɑŋsə restaurant=ɾɛstʉɾɑŋ|ɾɛstæʉɾɑŋ restauranter=ɾɛstʉɾɑŋəɾ
regi=ɾeʃiː energi=enæɾɡiː|enæɾʃiː strategi=stɾɑteɡiː teknologi=teknuluɡiː regime=ɾeʃiːmə regimet=ɾeʃiːmə geni=ʃeniː
regissør=ɾeʃɪsøːɾ ingeniør=ɪnʃənjøːɾ ingeniører=ɪnʃənjøːɾəɾ sjef=ʃeːf sjefen=ʃeːfən genre|sjanger=ʃɑŋəɾ journalist=ʃuɳɑlɪst|ʃuɾnɑlɪst
journalister=ʃuɳɑlɪstəɾ|ʃuɾnɑlɪstəɾ general=ɡenəɾɑːl generalen=ɡenəɾɑːlən logo=luːɡu foto=fuːtu video=viːde.u radio=ɾɑːdiu
studio=stʉːdiu studie=stʉːdiə studien=stʉːdiən studier=stʉːdiəɾ serie=seːɾiə serien=seːɾiən serier=seːɾiəɾ ferie=feːɾiə
linje=lɪnjə linjer=lɪnjəɾ familie=fɑmiːliə familier=fɑmiːliəɾ familien=fɑmiːliən historie=hɪstuːɾiə historien=hɪstuːɾiən
historier=hɪstuːɾiəɾ historisk=hɪstuːɾɪsk historiske=hɪstuːɾɪskə teori=te.uɾiː teorien=te.uɾiːən kategori=kɑteɡuɾiː
periode=pæɾiuːdə perioden=pæɾiuːdən perioder=pæɾiuːdəɾ metode=metuːdə metoder=metuːdəɾ episode=epɪsuːdə
politi=pʊlɪtiː politiet=pʊlɪtiːə politiets=pʊlɪtiːəts politiske=pʊliːtɪskə politisk=pʊliːtɪsk politikk=pʊlɪtɪk
politikken=pʊlɪtɪkːən politiker=pʊliːtɪkəɾ politikere=pʊliːtɪkəɾə musikk=mʉsɪk musikken=mʉsɪkːən fysikk=fysɪk
økonomi=økʊnʊmiː økonomien=økʊnʊmiːən økonomisk=økʊnuːmɪsk økonomiske=økʊnuːmɪskə demokrati=demʊkɾɑtiː akademi=ɑkɑdemiː
program=pɾʊɡɾɑm programmet=pɾʊɡɾɑmːə programmer=pɾʊɡɾɑmːəɾ problem=pɾʊbleːm problemer=pɾʊbleːməɾ problemet=pɾʊbleːmə
problemene=pɾʊbleːmənə system=sʏsteːm systemet=sʏsteːmə systemer=sʏsteːməɾ systemene=sʏsteːmənə presse=pɾɛsːə
person=pæʂuːn personer=pæʂuːnəɾ personen=pæʂuːnən personlig=pæʂuːnli kontor=kʊntuːɾ kontoret=kʊntuːɾə konge=kɔŋːə
president=pɾɛsɪdɛnt presidenten=pɾɛsɪdɛntən minister=mɪnɪstəɾ statsminister=stɑːtsmɪnɪstəɾ vitenskap=viːtənskɑːp
virus=viːɾʉs viruset=viːɾʉsə meter=meːtəɾ kilometer=çɪlumeːtəɾ|çiːlumeːtəɾ kilo=çiːlu centimeter=sɛntimeːtəɾ millimeter=mɪlimeːtəɾ
prosent=pɾʊsɛnt grader=ɡɾɑːdəɾ dollar=dɔlɑɾ euro=œʉɾu|æʉɾu liter=liːtəɾ klokka=klɔkːɑ klokken=klɔkːən komma=kɔmɑ null=nʉl
grad=ɡɾɑːd kvadrat=kvɑdɾɑːt celsius=sɛlsiʉs minutt=mɪnʉt minutter=mɪnʉtːəɾ time=tiːmə timer=tiːməɾ sekund=sekʉnd|sekʉn
sekunder=sekʉndəɾ hotell=hʊtɛl hoteller=hʊtɛlːəɾ hotellet=hʊtɛlːə modell=mʊdɛl modeller=mʊdɛlːəɾ milepæl=miːləpæːl
sykdom=syːkdɔm sykdommen=syːkdɔmːən sykdommer=syːkdɔmːəɾ rikdom=ɾiːkdɔm kristendom=kɾɪstəndɔm død=døː|døːd døde=døːdə
døden=døːdən drept=dɾɛpt mulig=mʉːli mulighet=mʉːliheːt nødvendig=nødvɛndi nødvendige=nødvɛndiə
fortsatt=fɔʈsɑt fortsette=fɔʈsɛtːə fortsetter=fɔʈsɛtːəɾ fortsatte=fɔʈsɑtːə fortelle=fɔʈɛlːə forteller=fɔʈɛlːəɾ fortalte=fɔʈɑːltə
allerede=ɑləɾeːdə imidlertid=imɪdləʈiːd|imɪdləɾtiːd likeledes=liːkəleːdəs spesielt=spesiɛlt spesiell=spesiɛl spesielle=spesiɛlːə
særlig=sæːɭi|sæːɾli ulike=ʉːliːkə ulik=ʉːliːk ulikt=ʉːliːkt utenfor=ʉːtənfɔɾ innenfor=ɪnənfɔɾ istedenfor=isteːdənfɔɾ
istedet=isteːdə foran=fɔɾɑn forbi=fɔɾbiː overfor=oːvəɾfɔɾ ovenpå=oːvənpɔ ettersom=ɛtːəʂɔm selvom=sɛlɔm såkalte=soːkɑltə såkalt=soːkɑlt
ettermiddag=ɛtːəɾmɪdɑːɡ|ɛtːəɾmɪdɑ middag=mɪdɑːɡ|mɪdɑ frokost=fɾuːkɔst idag=idɑːɡ igår=iɡoːɾ imorgen=imɔːɳ morgen=mɔːɳ|mɔːɾən
morgenen=mɔːɳən|mɔːɾənən kveld=kvɛl kvelden=kvɛlːən natt=nɑt natten=nɑtːən netter=nɛtːəɾ sted=steːd steder=steːdəɾ stedet=steːdə
stedene=steːdənə steds=stɛts side=siːdə|siːə sider=siːdəɾ tid=tiːd|tiː tiden=tiːdən tider=tiːdəɾ tidlig=tiːli tidlige=tiːliə
tidligere=tiːliəɾə tidligst=tiːlɪst tidspunkt=tɪtspʊŋkt|tiːdspʊŋkt vidt=vɪt vid=viː blod=bluː blodet=bluːə brød=bɾøː rød=ɾøː rødt=ɾœt
røde=ɾøːdə|ɾøːə bred=bɾeː|bɾeːd bredt=bɾɛt glad=ɡlɑː glade=ɡlɑːdə|ɡlɑːə rad=ɾɑːd råd=ɾoːd|ɾoː området=ɔmɾoːdə område=ɔmɾoːdə
områder=ɔmɾoːdəɾ områdene=ɔmɾoːdənə områdets=ɔmɾoːdəts gud=ɡʉːd bilde=bɪldə bilder=bɪldəɾ bildet=bɪldə bildene=bɪldənə
soldater=sʊldɑːtəɾ soldat=sʊldɑːt soldatene=sʊldɑːtənə handler=hɑndləɾ handle=hɑndlə handel=hɑndəl handelen=hɑndələn
handling=hɑndlɪŋ handlinger=hɑndlɪŋəɾ standard=stɑndɑɾd standarder=stɑndɑɾdəɾ student=stʉdɛnt studenter=stʉdɛntəɾ
fly=flyː flyet=flyːə by=byː byen=byːən byer=byːəɾ byene=byːənə byens=byːəns ny=nyː nye=nyːə nytt=nʏt nyheter=nyːheːtəɾ
drevet=dɾeːvət skrevet=skɾeːvət blå=bloː grå=ɡɾoː skjer=ʃeːɾ skje=ʃeː skjedde=ʃɛdːə skjedd=ʃɛd skjønner=ʃœnːəɾ
seier=sæɪəɾ seieren=sæɪəɾən eier=æɪəɾ leder=leːdəɾ ledere=leːdəɾə lederen=leːdəɾən leger=leːɡəɾ lege=leːɡə legen=leːɡən
regel=ɾeːɡəl regler=ɾeːɡləɾ reglene=ɾeːɡlənə nivå=nivoː nivået=nivoːə nivåer=nivoːəɾ allikevel=ɑliːkəvɛl trafikk=tɾɑfɪk
medlem=meːdlɛm medlemmer=meːdlɛməɾ medlemmene=meːdlɛmənə medlemmet=meːdlɛmə medlemmers=meːdlɛməʂ
storbritannia=stuːɾbɾitɑːniɑ diabetes=diɑbeːtəs fakultet=fɑkʉlteːt fakultetet=fɑkʉlteːtə majestet=mɑjesteːt potet=pʊteːt poteter=pʊteːtəɾ
sikkert=sɪkːəʈ kikkert=çɪkːəʈ vinters=vɪntəʂ konsert=kʊnsæʈ konserter=kʊnsæʈəɾ ekspert=ɛkspæʈ eksperter=ɛkspæʈəɾ robert=ɾɔbəʈ albert=ɑlbəʈ desserter=dɛsæːɾəɾ
fortalt=fɔʈɑːlt europeere=æʉɾʊpeːəɾə europeer=æʉɾʊpeːəɾ europeerne=æʉɾʊpeːəɳə ørering=øːɾəɾɪŋ forberede=fɔɾbəɾeːdə forbereder=fɔɾbəɾeːdəɾ forberedt=fɔɾbəɾeːt forberedelse=fɔɾbəɾeːdəlsə forberedelser=fɔɾbəɾeːdəlsəɾ forberedelsen=fɔɾbəɾeːdəlsən
underlig=ʉndəɭi underlige=ʉndəɭiə verdensomspennende=væɖənsɔmspɛnːənə internett=ɪntəɳɛt internettet=ɪntəɳɛtːə nyttig=nʏti nyttige=nʏtiə
anerkjent=ɑneɾçɛnt anerkjenner=ɑneɾçɛnːəɾ anerkjenne=ɑneɾçɛnːə anerkjennelse=ɑneɾçɛnːəlsə anser=ɑnseːɾ anses=ɑnseːs anse=ɑnseː samarbeide=sɑmɑɾbæɪdə
forskjellig=fɔʂɛli forskjellige=fɔʂɛliə forskjell=fɔʂɛl forskjeller=fɔʂɛlːəɾ forskjellen=fɔʂɛlːən motorsykkel=muːtʊʂʏkːəl
nabo=nɑːbu naboer=nɑːbuəɾ belgia=bɛlɡiɑ belgisk=bɛlɡɪsk beijing=bæɪdʒɪŋ angola=ɑŋɡuːlɑ medisin=medɪsiːn medisinen=medɪsiːnən medisiner=medɪsiːnəɾ medisinsk=medɪsiːnsk medisinske=medɪsiːnskə
billett=bɪlɛt billetter=bɪlɛtːəɾ billettene=bɪlɛtːənə billetten=bɪlɛtːən animasjon=ɑnimɑʃuːn overnatte=oːvəɳɑtːə biolog=biuloːɡ biologi=biuluɡiː biologiske=biuloːɡɪskə biologisk=biuloːɡɪsk
nyåret=nyːoːɾə nyttår=nʏtoːɾ angående=ɑnɡoːənə uteksaminert=ʉːtɛksɑmineːʈ protestere=pɾʊtɛsteːɾə
egypt=eɡʏpt egypten=eɡʏptən israel=ɪsɾɑəl irak=iɾɑːk iran=iɾɑːn tyrkia=tʏɾkiɑ hellas=hɛlːɑs roma=ɾuːmɑ romerske=ɾuːməʂkə
""")

# Stems with a reading of their own; the endings are regular. A stem also counts as a part of compounds.
STEMS = _table("""
forsk=fɔʂk hjerne=jæːɳə kjerne=çæːɳə fremmed=fɾɛmːəd erobr=eɾuːbɾ jordisk=juːɾdɪsk bevar=bevɑːɾ beholder=behɔləɾ skraper=skɾɑːpəɾ tilgjengelig=tɪljɛŋəli utilgjengelig=ʉːtɪljɛŋəli benytt=benʏt bekreft=bekɾɛft beskytt=beʂʏt bestem=bestɛm bestemm=bestɛm bestill=bestɪl bestilling=bestɪlːɪŋ
skjelv=ʃɛlv fugl=fʉːl stikk=stɪk samarbeid=sɑmɑɾbæɪd undersøk=ʉnːəʂøːk undersøkelse=ʉnːəʂøːkəlsə nyttår=nʏtoːɾ forfatter=fɔɾfɑtːəɾ medisin=medɪsiːn billett=bɪlɛt ekspert=ɛkspæʈ område=ɔmɾoːdə
anbefal=ɑnbəfɑːl anbefaling=ɑnbəfɑːlɪŋ berøm=bəɾœm berømm=bəɾœm beregn=beɾæɪn begrens=beɡɾɛns lagr=lɑːɡɾ arrangement=ɑɾɑŋʃəmɑŋ departement=depɑʈəmɑŋ
rengjør=reːnjøːr epost=eːpɔst gård=ɡoːɾ hard=hɑːɾ jord=juːɾ nord=nuːɾ ord=uːɾ bord=buːɾ fjord=fjuːɾ ferd=fæːɾ sverd=sværd|svæːɾ verd=værd barn=bɑːɳ jern=jæːɳ stjern=stjæːɳ|ʃæːɳ
fjern=fjæːɳ bjørn=bjøːɳ|bjœːɳ gjern=jæːɳ hjørn=jœːɳ|jøːɳ kvern=kvæːɳ farlig=fɑːɾli|fɑːɭi perl=pæːɭ gård=ɡoːɾ vær=væːɾ
hjem=jɛm rom=ɾʊm romm=ɾʊmː lam=lɑm dom=dɔm domm=dɔmː dommer=dɔmːəɾ sommer=sɔmːəɾ som=sɔm klubb=klʉb kropp=kɾɔp kort=kɔʈ sport=spɔʈ
transport=tɾɑnspɔʈ import=ɪmpɔʈ rapport=ɾɑpɔʈ hovedstad=huːvədstɑːd|huːədstɑː hoved=huːvəd|huːəd hode=huːdə stad=stɑːd|stɑː sted=steːd
tid=tiːd|tiː side=siːdə|siːə blod=bluː|bluːd brød=bɾøː|bɾøːd rød=ɾøː|ɾøːd død=døː|døːd nød=nøːd|nøː råd=ɾoːd|ɾoː tråd=tɾoː|tɾoːd bred=bɾeː|bɾeːd
fred=fɾeːd gud=ɡʉːd bad=bɑːd|bɑː glad=ɡlɑː|ɡlɑːd ved=veː|veːd god=ɡuː|ɡuːd mod=muːd|muː flod=fluːd|fluː ned=neːd|neː med=meːd|meː skred=skɾeːd|skɾeː
folk=fɔlk skog=skuːɡ bok=buːk krok=kɾuːk klok=kluːk ro=ɾuː bo=buː tro=tɾuː bro=bɾuː sko=skuː ko=kuː fot=fuːt rot=ɾuːt mot=muːt not=nuːt
stol=stuːl skole=skuːlə sol=suːl pol=puːl jordbruk=juːɾbɾʉːk stor=stuːɾ mor=muːɾ bror=bɾuːɾ kor=kuːɾ spor=spuːɾ chlor=kluːɾ klor=kluːɾ rolig=ɾuːli
hovne=hɔvnə tog=toːɡ|tuːɡ lov=loːv sov=soːv ov=oːv love=loːvə vogn=vɔŋn sogn=sɔŋn kontroll=kʊntɾɔl kontrakt=kʊntɾɑkt konsert=kʊnsæʈ
kunst=kʉnst ung=ʊŋ tung=tʊŋ lunge=lʊŋə lukk=lʊk sukk=sʊk drukk=dɾʊk trukk=tɾʊk bukk=bʊk hukk=hʊk plukk=plʊk trykk=tɾʏk stykk=stʏk
flukt=flʉkt frukt=fɾʉkt bukt=bʊkt duft=dʉft luft=lʉft lufthavn=lʉfthɑvn havn=hɑvn navn=nɑvn tomt=tʊmt post=pɔst kost=kɔst|kʊst frost=fɾɔst
morgen=mɔːɳ|mɔːɾən ordre=ɔɖɾə arbeid=ɑɾbæɪd|ɑɾbæɪ arbeide=ɑɾbæɪdə håndball=hɔnbɑl hånd=hɔn hund=hʉn land=lɑn strand=stɾɑn rand=ɾɑn sand=sɑn
brann=bɾɑn vind=vɪn kind=çɪn sind=sɪn bind=bɪn ild=ɪl kald=kɑl kveld=kvɛl gjeld=jɛl gjeldende=jɛlːənə|jɛlːəndə skyld=ʃʏl uskyldig=ʉːʃʏldi
fold=fɔl mold=mʊl hold=hɔl innhold=ɪnhɔl forhold=fɔɾhɔl vold=vɔl kraftig=kɾɑfti gull=ɡʉl guld=ɡʉl rund=ɾʉn grunn=ɡɾʉn grund=ɡɾʉn sund=sʉn
mund=mʉn stund=stʉn mind=mɪn mann=mɑn munn=mʊn milits=mɪlɪts nasjonal=nɑʃʊnɑːl internasjonal=ɪntəɳɑʃʊnɑːl|ɪntəɾnɑʃʊnɑːl
regjering=ɾejeːɾɪŋ regjer=ɾejeːɾ regn=ɾæɪn tegn=tæɪn egn=æɪn løgn=lœʏn døgn=dœʏn mage=mɑːɡə dag=dɑːɡ lag=lɑːɡ slag=ʂlɑːɡ|slɑːɡ
høg=høːɡ saker=sɑːkəɾ sak=sɑːk språk=spɾoːk båt=boːt sjø=ʃøː sne=sneː snø=snøː øy=œʏ syk=syːk bil=biːl fly=flyː by=byː ny=nyː
sikker=sɪkːəɾ sikr=sɪkɾ vakker=vɑkːəɾ vakr=vɑkɾ hovedsak=huːvədsɑːk|huːədsɑːk hundre=hʉndɾə tusen=tʉːsən million=mɪliuːn år=oːɾ
århundre=oːɾhʉndɾə tjeneste=tjeːnəstə|ʈeːnəstə tjen=tjeːn stjel=stjeːl stjål=stjoːl tjæn=tjæːn ytre=ʏtɾə indre=ɪndɾə midt=mɪt
mellom=mɛlːɔm mot=muːt over=oːvəɾ under=ʉnːəɾ etter=ɛtːəɾ til=tɪl fra=fɾɑː opp=ɔp inn=ɪn ut=ʉːt av=ɑːv på=poː ved=veːd om=ɔm for=fɔɾ
frem=fɾɛm fram=fɾɑm hjerte=jæʈə hjert=jæʈ smert=smæʈ vert=væʈ kart=kɑʈ start=stɑʈ part=pɑʈ art=ɑːʈ fart=fɑʈ hjelp=jɛlp hjul=jʉːl
spesial=spesiɑːl sosial=susiɑːl militær=mɪlitæːɾ tradisjonell=tɾɑdɪʃʊnɛl profesjonell=pɾʊfɛʃʊnɛl region=ɾeɡiuːn religion=ɾelɪɡiuːn
religiøs=ɾelɪɡiøːs union=ʉniuːn legion=leɡiuːn magi=mɑɡiː magisk=mɑːɡɪsk passasjer=pɑsɑʃeːɾ garasje=ɡɑɾɑːʃə tur=tʉːɾ turist=tʉɾɪst
nummer=nʊmːəɾ hvit=viːt hval=vɑːl hvil=viːl hvet=veːt sjel=ʃeːl sjelden=ʃɛldən sjeldn=ʃɛldn selskap=sɛlskɑːp selv=sɛl sølv=sœl|sœlv
halv=hɑl tolv=tɔl elv=ɛlv kalv=kɑlv gulv=ɡʉlv ulv=ʉlv nerv=næɾv sju=ʃʉː tjue=çʉːə kjemisk=çeːmɪsk kjemi=çemiː kino=çiːnu kilde=çɪldə
kiste=çɪstə kirke=çɪɾkə kyst=çʏst kylling=çʏlːɪŋ kyss=çʏs kinesisk=çɪneːsɪsk kineser=çɪneːsəɾ gift=jɪft gyldig=jʏldi begynn=bejʏn begyn=bejʏn planet=plɑneːt maskin=mɑʃiːn teori=te.uɾiː video=viːde.u alfabet=ɑlfɑbeːt arranger=ɑɾɑŋʃeːɾ engasjer=ɑŋɡɑʃeːɾ gjest=jɛst
begivenhet=bejiːvənheːt giv=jiːv gi=jiː gjør=jøːɾ gjen=jɛn gjennom=jɛnːɔm nærhet=næːɾheːt nær=næːɾ svær=svæːɾ følg=føl fuktig=fʊkti
følge=følːə|følɡə følg=føl selge=sɛlːə|sɛlɡə selg=sɛl spørr=spœɾ spør=spœɾ galaks=ɡɑlɑks galakse=ɡɑlɑksə atom=ɑtuːm elektron=elɛktɾuːn
dyr=dyːɾ fyr=fyːɾ styr=styːɾ ansikt=ɑnsɪkt utsikt=ʉːtsɪkt vekt=vɛkt makt=mɑkt oversikt=oːvəʂɪkt hensikt=hɛnsɪkt uavhengig=ʉːɑːvhɛŋi
hver=væːɾ jul=jʉːl vann=vɑn måned=moːnəd|moːnt måneder=moːnədəɾ måne=moːnə sone=suːnə tone=tuːnə zone=suːnə krone=kɾuːnə person=pæʂuːn
telefon=teləfuːn mikrofon=mikɾufuːn patron=pɑtɾuːn betong=betɔŋ ballong=bɑlɔŋ karantene=kɑɾɑnteːnə olympisk=ulʏmpɪsk olje=ɔljə
""")

# Regular words that make compounds; the letter rules read them.
ROOTS = frozenset("""
adel administrasjon akt aksje alder alv amerikansk angrep ansikt ansvar apparat arbeid areal arm art avis avtale bak bakke ball bane bank base bein bekk ben
bensin berg bevegelse bevis bibliotek bil bilde binding biologi bit blad blanding blekk blikk blokk bolig bom bombe bonde brann brems brev bris bruk bruker
bryter bue buk bunn buss bygd bygg bygning bølge børs celle dal damp dans data del deltaker demning diett dikt diktat dose drakt drift drikk drikke drøm due
duk dybde dyp dyrk egenskap eie eiendom eksamen eksempel eksperiment eksport elev elskere endring ende eng eple ess etat fabrikk fag fall familie fang fange fare farge farger fart fat
feil felt fest fett fil film finans finne fisk fiske fjell flamme flate flagg flaske flokk flom flukt flyt fløy form forsker forskning fremmed fri fritid front frø fugl
funn funksjon fyr følelse førstehånd første gang garn gate gave gevær gitar gjeng glass glede gods golf grad gran gras gren grense grep gress gris grop grotte gruppe
grunnlag grønn grønnsak guide gulv gutt hage hall hals handel handling havne hav hatt hall hel heis helse hest hind hjelm hjerne holde hopp hotell hud hull hus hushold hylle hær høst høyde
idrett ide indeks industri informasjon innsats innsjø instrument interesse is jakt jente jobb kabel kaffe kamera kam kamp kanal kant kapital kasse kaste katt kjede kjeller kjemper kjerne kjole
kjøkken kjøp kjør kjøtt klasse klatring kle klima klippe klær knapp kne kniv koffert konge konkurranse kontakt kopp korn kors kraft kran krav kreft krig krise krets kryss kreditt kull kultur kunde kunnskap kupp
kurs kurv kutt kveg kvinne kvalitet kylling kyst kø lager lakk lampe lang langs last last lastebil lav ledelse leder lege lek leke lengde lenke lese lett leve lever lik linje liste liv logg loft
luke lunsj lyd lyn lys løp løper løsning løype makt maler maleri marked mark markeds maskin masse mat material matte medisin medlem mel melding melk melke mengde merke metall middel miljø
mineral minne misbruk mobil mote motor mur museum musikk muskel mus mål måling måte møte mønster mørk natt natur nes nese nett nettverk nivå nyhet nytt nytte nøkkel område offer olje onkel
operasjon oppgave oppdrag orkan pakke papir park parti pasient pass penge penger pil pilot pinne pipe plan plante plass plate politi politikk port potet prest pris prosess prosjekt prøve psykologi pumpe punkt
rad radio rand rase redning redsel regel regn reise rekke rekord rekt rektor rente rest rett rettighet revolusjon rike rike ring ris risiko robot rolle rute rute rygg rytme røyk røyke rør rådgiver
saft sal salg salt samfunn samling sang satellitt sats seil sekk sekt seksjon selger sement senter serie seng sesong sete sikkerhet sikring signal sirkel sjanse sjåfør sjokk skade skatt skip skipet ski
skikk skinn skjerm skjorte skole skrift skriver skudd skulder skuespill skuespiller sky slange slott slutt smak smerte smør soldat sone spiller spill spise sport spor språk sprøyte spøk stamme standard stasjon stat stats stav steg
stein stemme sten sterk stil sti stikk stjerne stoff stopp storm straff stream stress strek strøm studie studio studium stund styrke styrke støtte støv sukker suppe svar sveise sving svømme sykdom sykkel sykehus syke symbol system syn
søker sønn søppel søster søvn tak tale tank tanke tau tegn teknikk teknologi tekst telt temperatur teori test ting time tips titt tjeneste topp torg trafikk tre trekk trening trener trinn trygd trykk trygg trommel trær
tråd tur turisme turn type tyngde ull ulykke undersøkelse undervisning ungdom universitet uke utdanning utgang utslipp utstyr utvikling vakt valg valuta vaksine vann vare varme varsel vegg vei vekst vekt veksel vektor verden verdens verk verktøy
verdi vest vin vindu vinge vinter visning visum vitenskap vogn vokse voks våpen vår økonomi økning ønske øre ørken øvelse øvre åpning åpen årsak ånd forsvar tilbud besøk beskyttelse fører kjører setter holder taker bærer haver giver tid tids livs
øye øyne eigedom anlegg apparat atmosfære bidrag blomst blomster botanikk brann bredde brett buss bølge data dato digital display distrikt eiendom ekspert ekstra elektro ener enkelt enorm fartøy fengsel fengsels ferge festival figur flerdags fly folke
foster fot fotball fotograf fram fri fremtid fremtids fødsel fødsels gass gift glass global gudstjeneste gård halvdel halvøy hemmelig hendelse hendelses hensikts hindu hjemme hjerne hovedstad hundeår husholdnings hverdags høyde høyre håndverk illustrasjon insekt internett invasjon
jordskjelv kjæle påske landings kameraet kamera kampanje kategori kirsebær klokke knute kommando kommisjon konferanse konsert konstruksjon kosmonaut kropp kropps kyoto kyst landskap landsby lands leilighet leir linse litteratur lokal luft lufthavn lungen løsning mars mellom merke middels minister modell molekyl morder mord mords
nabo narkotika nasjon neste nobel nordvest objekt omfatte oppholds ordfører organ organisasjon osean parkerings parlament parlaments partikkel passkontroll pest pilegrims plantasje planet program programvare provins publikum pyramide radar regjerings reaksjon reklame republikk ressurs ressurser resultat rett retts romfart rom sats sentral sentrum selv service sirkus skjelv skjelvs skredder skudd skyte skyts sluttresultat
slott snø spesial stadion statsborger stoff straffe streik strid strids svin sykehus sykkel symfoni søknad søknads tall teater telefon temperatur tempel terror tidevann tidsskrift tiltak trafikk tradisjon transport tsunami uavhengighet universitets urfolk utlands utenriks utenlands utviklings vandrer vannkraft varsling vekst verdens verktøy vern video vilt villmark voll værelse værelses yndling yndlings ytter økosystem
konstabel gruppe senter orkester system problem jobb rapport skade periode stat situasjon region størrelse produkt produksjon industri program material analyse direktør myndighet aktivitet organisasjon rettighet turnering billett forhandling forbindelse forbruker opplevelse arrangement leverandør visum
arbeider leverandør utvalg kommisjon komite kommune departement direktør ledd ledning grense gjenger kasting passasjer seng
""".split())

# Word parts at the end that keep a full vowel of their own.
_TAIL = {"het": "heːt", "heten": "heːtən", "heter": "heːtəɾ", "hetene": "heːtənə", "hets": "heːts", "hetens": "heːtəns",
         "skap": "skɑːp", "skapet": "skɑːpə", "skapen": "skɑːpən", "skaper": "skɑːpəɾ", "skapene": "skɑːpənə", "skaps": "skɑːps", "skapelig": "skɑːpəli", "skapelige": "skɑːpəliə",
         "løs": "løːs", "løst": "løːst", "løse": "løːsə", "full": "fʉl", "fullt": "fʉlt", "fulle": "fʉlːə", "som": "sɔm", "somt": "sɔmt", "somme": "sɔmːə",
         "bar": "bɑːɾ", "bart": "bɑːʈ", "bare": "bɑːɾə", "messig": "mɛsi", "messige": "mɛsiə", "aktig": "ɑkti", "aktige": "ɑktiə",
         "dom": "dɔm", "dommen": "dɔmːən", "dommer": "dɔmːəɾ", "vis": "viːs", "vise": "viːsə", "vern": "væɾn"}
# Short words after a prefix or a preposition (opp-nå, til-bud, bi-dra): stressed there, so their vowel keeps its length.
_AFTER = _table("""
nå=noː når=noːɾ nås=noːs nådd=nɔd nådde=nɔdːə slå=ʂloː slår=ʂloːɾ slås=ʂloːs slo=ʂluː slått=ʂlɔt slag=ʂlɑːɡ dra=dɾɑː drar=dɾɑːɾ dras=dɾɑːs dro=dɾuː dratt=dɾɑt drag=dɾɑːɡ
ta=tɑː tar=tɑːɾ tas=tɑːs tok=tuːk tatt=tɑt tak=tɑːk byr=byːɾ by=byː bys=byːs bud=bʉːd budt=bʉt valgt=vɑlkt latt=lɑt bød=bøːd valg=vɑlɡ gir=jiːɾ gi=jiː gis=jiːs ga=ɡɑː gitt=jɪt ser=seːɾ se=seː ses=seːs så=soː sett=sɛt
syn=syːn lå=loː stå=stoː står=stoːɾ sto=stuː stod=stuː stått=stɔt gå=ɡoː går=ɡoːɾ gås=ɡoːs gått=ɡɔt gikk=jɪk lot=luːt lat=lɑːt løp=løːp lov=loːv kom=kɔm legg=lɛɡ lagt=lɑkt bli=bliː blir=bliːɾ ble=bleː blitt=blɪt
slipp=ʂlɪp styr=styːɾ dørs=dœʂ lands=lɑns tid=tiːd kjør=çøːɾ gjør=jøːɾ gjort=juːʈ trekk=tɾɛk trykk=tɾʏk spill=spɪl skudd=skʉd svar=svɑːɾ sats=sɑts satt=sɑt satte=sɑtːə stilt=stɪlt hold=hɔl holdt=hɔlt
kast=kɑst sikt=sɪkt takt=tɑkt vei=væɪ lag=lɑːɡ laget=lɑːɡə rop=ɾuːp vik=viːk vis=viːs vist=vɪst løst=løːst ført=føːʈ hør=høːɾ før=føːɾ lyst=lyːst drev=dɾeːv skrev=skɾeːv grep=ɡɾeːp brøt=bɾøːt brudd=bɾʉd
trakk=tɾɑk falt=fɑlt delt=deːlt talt=tɑːlt tale=tɑːlə bakt=bɑkt far=fɑːɾ fant=fɑnt funn=fʉn
""")
_NO_PART = frozenset("ene ens ere inne ende else este ing ingen inger ingene eren lig isk este ert elig enes endes elt ut et er en".split())
_TAILS = sorted(_TAIL, key=len, reverse=True)
_ENDINGS = {"": "", "e": "ə", "en": "ən", "et": "ə(t)", "er": "əɾ", "ene": "ənə", "ens": "əns", "ets": "əts", "enes": "ənəs", "ers": "əʂ", "s": "s",
            "a": "ɑ", "ere": "əɾə", "erne": "əɳə", "est": "əst", "este": "əstə", "t": "t", "te": "tə", "ig": "i", "ige": "iə", "lig": "li", "lige": "liə", "lig": "li",
            "ligere": "liəɾə", "ligste": "lɪkstə", "ligst": "lɪkst", "ing": "ɪŋ", "ingen": "ɪŋən", "inger": "ɪŋəɾ", "ingene": "ɪŋənə", "ning": "nɪŋ", "isk": "ɪsk", "iske": "ɪskə",
            "ende": "ənə", "el": "əl", "elen": "ələn", "eres": "əɾəs", "es": "əs", "ede": "ədə", "eren": "əɾən",
            "else": "əlsə", "elsen": "əlsən", "elser": "əlsəɾ", "elsene": "əlsənə", "elses": "əlsəs"}

# Endings of loanwords that carry the stress: letters before the stressed vowel, the vowel, the rest of the word.
_LOAN_STRESS = tuple("""
sjonalist sjonell sjonal sjon isme ist itet ikk ell elt ess ett ant ent ans ens ur ør ær iv oid gram graf log nom fon krat skop ment ept ekt flikt strikt tek ese ose ine asje at al ator
""".split())
_LOAN_END = ("", "en", "et", "er", "ene", "e", "s", "t", "ens", "ets", "enes", "ers", "lig", "elt")
_PREFIX = ("be", "ge", "er", "for")
# first parts of compounds that show themselves: utdannings-program, sikkerhets-kontroll
_LINKED = re.compile(r"(.{2,}?(?:[^aeiouyæøå]ings|sjons|[^aeiouyæøå]hets|itets|elses|skaps|doms|ments|ighets))((?!$|en$|et$|er$|ene$)(?=.*[aeiouyæøå]).{3,})$")
_NOT_PREFIX = re.compile(r"be(?:st|dr|gg|in|nk|r|vre|ge|lte|nd)|ge(?:n|it|o|v)|er(?:e|t|l|m|st?$|k)|for(?:e|m|[aou]|r|t[e]?$|k|d$|$|n)")
_ONSETS = frozenset("""b bl br bj d dr dj f fl fr fj g gl gr gj gn h hj hv j k kl kr kj kv kn l lj m mj n nj p pl pr pj r s sj sk skj skl skr skv sl sm sn sp spl spr spj st str stj sv t tr tj tv v vr c ch qu w z sh th""".split())
_LONG_OK = frozenset(("rd", "rn", "rl"))
_BACK = "aouå"

_VOWEL = {      # long and stressed, short and stressed, before the stress or after it
    "a": ("ɑː", "ɑ", "ɑ"), "e": ("eː", "ɛ", "e"), "i": ("iː", "ɪ", "i"), "o": ("uː", "ɔ", "ʊ"), "u": ("ʉː", "ʉ", "ʉ"),
    "y": ("yː", "ʏ", "y"), "æ": ("æː", "æ", "æ"), "ø": ("øː", "œ", "ø"), "å": ("oː", "ɔ", "ɔ")}
_DIPH = {"ei": "æɪ", "eg": "æɪ", "øy": "œʏ", "au": "æʉ", "ai": "ɑɪ", "oi": "ɔʏ", "eu": "æʉ", "oy": "ɔʏ", "ay": "ɑɪ", "ey": "æɪ", "øg": "œʏ", "ou": "uː"}
_RETRO = {"t": "ʈ", "d": "ɖ", "n": "ɳ", "l": "ɭ", "s": "ʂ"}


# The sounds as the speech model writes them: the usual symbol, then others it uses for the same sound.
HEARD = {
    "ɾ": "r ɾ", "ə": "ə e ɛ", "ɪ": "ɪ i", "ɔ": "ɔ o", "ʊ": "ʊ u o", "ʉ": "ʉ y", "ʉː": "ʉː yː y", "eː": "eː e ɛ", "iː": "iː i", "oː": "oː o", "uː": "uː u",
    "ɑː": "ɑː ɑ a", "ɑ": "ɑ a", "æː": "æː a aː", "æ": "æ a ɛ", "øː": "øː œ œː", "œ": "œ ø ɛ", "yː": "yː y", "ʏ": "ʏ y", "ɛ": "ɛ e",
    "sl": "sl ʂl ʃl", "u": "u o", "ʈ": "ʈ t", "ɖ": "ɖ d", "ɳ": "ɳ n", "ɭ": "ɭ l", "ʂ": "ʂ ʃ s", "ç": "ç ʃ", "æɪ": "æj aj ɛj", "ɛɪ": "ɛj æj", "œʏ": "œj øj ɔj", "æʉ": "æʊ̯ aʊ̯ ɑʊ̯", "ɑɪ": "ɑj aj", "ɔʏ": "ɔj oj", "ɔʊ": "ɔʊ̯ oʊ̯"}
_SOUND = re.compile("|".join(sorted(HEARD, key=len, reverse=True)))


def _heard(ipa: str, k: int) -> str:
    """The word in the k-th choice of symbols."""
    def one(m):
        c = HEARD[m[0]].split()
        return c[min(k, len(c) - 1)] if k < 3 else c[0]
    return _SOUND.sub(one, ipa)


_WEAK = frozenset("""ende endes erne ernes else elses elser elsen elsene elsens est este estes ens ers els elt elte ent ente ert erte ets enes erte ert ens eng ente ens etsk
enhet enheten elsesverdig erlig erlige entlig entlige elig elige elsk elske ernt""".split())


_PAIR = {("f", "kroner"): "før", ("f", "kroner", ""): "kristus", ("e", "kroner"): "etter", ("e", "kroner", ""): "kristus", ("f", "eks"): "for", ("f", "eksempel"): "for", ("bl", "a"): "blant", ("bl", "a", ""): "annet", ("m", "m"): "med", ("m", "m", ""): "mer"}


_BEFORE = re.compile("(gjennom|gjen|over|under|etter|fram|frem|fore|fast|inn|unn|opp|til|mot|med|sam|del|mis|an|av|på|ut|om|bi|be|for)(.{2,7})$")
_BEFORE_SAID = {"gjennom": "jɛnːɔm", "gjen": "jɛn", "fram": "fɾɑm", "frem": "fɾɛm", "fore": "foːɾə", "fast": "fɑst", "unn": "ʉn", "opp": "ɔp", "til": "tɪl", "med": "meː(d)",
                "sam": "sɑm", "del": "deːl", "mis": "mɪs", "an": "ɑn", "bi": "biː", "be": "be", "for": "fɔɾ"}
_APART = re.compile("(?:opp|ut|inn|til(?!t$)|under|over|etter|jord|bi(?=drag)|an(?=legg|svar)|frem|sam|lands|hoved|bil(?!de))[^aeiouyæøå]..")


def _units(s: str) -> list[tuple[str, bool]]:
    """The word as vowel letters (or diphthongs) and stretches of consonant letters."""
    out, i, n = [], 0, len(s)
    while i < n:
        if s[i] in _V:
            two = s[i:i + 2]
            if two in _DIPH and (two not in ("eg", "øg") or (s[i + 2:i + 3] == "n" and s[i + 3:i + 4] not in ("a", "i", "o"))) \
                    and not (two == "eu" and s[i + 2:i + 3] in ("m", "s")) and not (two == "ei" and s[i + 2:] in ("sk", "ske")):
                out.append((two, True))
                i += 2
            else:
                out.append((s[i], True))
                i += 1
        else:
            j = i
            while j < n and s[j] not in _V:
                j += 1
            out.append((s[i:j], False))
            i = j
    return out


def _consonants(c: str, prev: str, nxt: str, start: bool, end: bool) -> str:
    """A stretch of consonant letters between the vowels prev and nxt ("" at the word's ends)."""
    front = nxt[:1] in tuple("iyeæø") and nxt != ""
    soft = nxt[:1] in ("i", "y") or nxt in ("ei", "øy")
    out, i, n = [], 0, len(c)
    while i < n:
        r, first, rest = c[i:], i == 0, n - i
        if r[0] == r[1:2] and r[0] != "g" or r[:2] == "gg":     # doubled: one sound (a following pair counts from its second letter)
            i += 1
            r, rest, first = c[i:], n - i, False
            if r[0] == "l" and r[:2] == "ld":
                out.append("l"); i += 2; continue
            if r[0] in "kg" and rest == 1:
                out.append({"k": "k", "g": "ɡ"}[r[0]]); i += 1; continue
        for k in (4, 3, 2):
            g = r[:k]
            if len(g) < k:
                continue
            if g == "sh" and prev and nxt:
                continue
            if g in ("skj", "sch", "sh", "sj") or (g == "stj" and start and first):
                out.append("ʃ" if g != "stj" else "stj"); break
            if g == "sk" and soft and first and start and rest == 2:
                out.append("ʃ"); break
            if g == "sk" and nxt == "øy" and rest == 2:
                out.append("ʃ"); break
            if g == "kj" or (g == "tj" and start and first and nxt == "u"):
                out.append("ç"); break
            if g in ("gj", "hj", "lj") and first and start:
                out.append("j"); break
            if g == "hv" and first and start:
                out.append("v"); break
            if g == "gj" and rest == 2:
                out.append("j"); break
            if g == "ch":
                out.append("k" if r[2:3] in ("r", "l") else "ʃ"); break
            if g in ("rh", "gh", "wh", "th", "ph") and prev and not (g in ("th", "ph") and first) and nxt:
                continue
            if g in ("ck", "qu", "ph", "th", "wh", "rh", "gh"):
                out.append({"ck": "k", "qu": "kv", "ph": "f", "th": "t", "wh": "v", "rh": "ɾ", "gh": "ɡ"}[g]); break
            if g == "ng":
                hard = r[2:3] == "" and nxt[:1] in tuple("aou") and not end and nxt != "" and prev not in ("a", "e", "i", "å") or r[2:3] == "r" and prev == "u"
                out.append("ŋɡ" if hard else "ŋ"); break
            if g == "nk":
                out.append("ŋk"); break
            if g == "gn" and not (first and start):
                out.append("n" if prev in ("eg", "øg") else "ŋn"); break
            if g == "nd" and (rest == 2 or r[2:3] in ("s", "t", "l", "b", "f", "h", "m", "k", "v")) and r[2:3] != "r":
                out.append("n" if end or r[2:3] or nxt == "e" else "nd"); break
            if g == "ld" and (r[2:3] in ("s", "t") or end and rest == 2):
                out.append("l"); break
            if g == "rd" and end and rest == 2:
                out.append("ɾ" if prev in ("o", "å", "a") else "ɾd"); break
            if g == "dt" or (g == "ds" and end and prev):
                out.append("t" if g == "dt" else "ds"); break
            if g == "gt":
                out.append("kt"); break
        else:
            x = r[0]
            y = x
            if x == "c":
                y = "s" if front and rest == 1 else "k"
            elif x == "g":
                y = "j" if first and start and soft and rest == 1 else "ɡ"
            elif x == "k":
                y = "ç" if first and start and soft and rest == 1 else "k"
            elif x == "x":
                y = "s" if first and start else "ks"
            elif x == "q":
                y = "k"
            elif x == "z":
                y = "s"
            elif x == "w":
                y = "v"
            elif x == "r":
                y = "ɾ"
            elif x == "h" and not (first and (start or prev)) and rest > 1:
                y = ""
            out.append(y)
            i += 1
            continue
        i += len(g)
    return "".join(out)


def _stressed(units: list[tuple[str, bool]], s: str) -> int:
    """Which vowel (counted from 0) carries the stress."""
    n = sum(v for _, v in units)
    if n <= 1:
        return 0
    for suf in _LOAN_STRESS:
        for end in _LOAN_END:
            if s.endswith(suf + end) and len(s) > len(suf + end) + 1:
                before = s[: len(s) - len(suf + end)]
                if not any(ch in _V for ch in before):
                    continue
                if suf in ("al", "at", "ur", "ans", "ens", "ent", "ine", "ell", "ett", "ant", "ist", "log", "ør", "ær", "om") and end in ("", "e", "er", "en", "et") and len(before) < 3:
                    continue
                k = sum(v for _, v in _units(before))
                if suf == "itet":
                    return k + 1
                if suf in ("sjonalist",):
                    return n - 1 - (1 if end in ("en", "er", "ene", "ens", "ers", "e") else 0) - (end == "ene")
                if suf in ("sjonell", "sjonal"):
                    return k + 1
                return k
    if re.search(r"[^aeiouyæøå]ee[nt]s?$", s):
        return n - 2
    if re.search(r"[^aeiouyæøå](?:i|e)$", s) and s.endswith(("ogi", "afi", "omi", "eri", "osofi", "oni", "ati", "eki", "ori", "etri", "oné", "é")):
        return n - 1
    m = _ER.fullmatch(s)
    if m and _verb(s):
        return n - {"t": 1, "te": 2, "e": 2, "er": 2, "es": 2, "s": 1, "ing": 2, "ingen": 3, "inger": 3, "ingene": 4, "ende": 3}.get(m[1], 2)
    m = re.search(r"(?:an|ien)er(e|ne|en|s|es|nes|ens)?$", s)          # amerikanere, italiener
    if m and n >= (4 if m[1] in ("e", "ne", "en", "es", "nes", "ens") else 3):
        return n - (3 if m[1] in ("e", "ne", "en", "es", "nes", "ens") else 2)
    if re.search(r"i(?:sk|ske|ker|kere|keren|kerne)$", s) and n >= (3 if s.endswith(("isk", "iske", "iker")) else 4):
        return n - (2 if s.endswith("isk") else 3 if s.endswith(("iske", "iker")) else 4)
    for p in _PREFIX:
        if s.startswith(p) and len(s) > len(p) + 2 and not _NOT_PREFIX.match(s) and s[len(p)] not in _V:
            return 1
    return 0


# Loan verbs in -ere whose stem has one syllable, and native stems of longer words in -er(e): people and comparatives.
_LOAN_VERB = frozenset("""stud fung plass park mark lans rang pass bas sit dikt krypt sentr lev dat kur form norm sort not kopi send fiks frustr migr spas pos rot serv blokk marsj suppl summ spand skiss kass mont sign grad
kod klass filtr vurd turn garn sond eks regl test duell fris kontr akt spill port donn dress rekr sler inform formul""".split()) - {"test", "spill", "lev"}
_IGERE = re.compile("(?:korr|red|dir|nav|obl|irr|kastr|delj?|invest|fat)ig$")
_NATIVE = re.compile("""(?:bygg|arbeid|øv|forsk|fatt|hold|handl|obr|løp|gjeng|gynn|tak|skriv|skrap|spill|vokt|søk|jeg|gjet|sov|hav|bevar|sett|hør|elsk|kjemp|titt|fisk|sørg|vandr|vinn|bær|før|kjør|bruk|leg|læs|les
|bo|byg|and|snekk|arv|mål|danse?|hopp|svømm|jakt|hog|lag|tenk|lytt|trekk|løs|virk|kjenn|hent|høy|dypp?|breg|lev|tett|lett|sterk|svak|rask|rik|varm|lav|billig|lig|som|full|løst|del|hjelp|skap|bak|dykk|klatr|smugl|plyndr
|borg|angrip|send|heng|bytt|flytt|spis|drikk|røyk|vask|mur|sag|slip|strikk|rød|hvit|sang|dømm|eig|skyt|kast|utgiv|lån|rådgiv|giv)$""".replace("\n", ""))
_ER = re.compile("(?:.+)er(ende|ingene|ingens|ingen|inger|ing|er|es|te|e|t|s)")


def _stem(s: str) -> str:
    """studer-er -> stud; the word itself when it has no such ending."""
    m = _ER.fullmatch(s)
    return s[:m.start(1) - 2] if m else s


def _verb(s: str) -> bool:
    """-ere at the end of a loan verb (studere, plassert), not of a comparative or a person (større, lærere)."""
    stem = _stem(s)
    if stem == s or s.endswith("ers"):
        return False
    if stem in _LOAN_VERB or _IGERE.search(stem) or stem == "lev" and not s.endswith("ere"):
        return True
    if sum(v for _, v in _units(stem)) < 2 or _NATIVE.search(stem) or not s.endswith(("ert", "erte")) and re.search("(?:[ae]n|ien|[^dbr]ik)$", stem):
        return False
    return stem[-1] not in "gæøå" or stem.endswith("eng")


_ORDINAL = dict(enumerate("""første andre tredje fjerde femte sjette sjuende åttende niende tiende ellevte tolvte trettende
fjortende femtende sekstende syttende attende nittende tjuende""".split(), 1)) | {30: "trettiende"}


_AFTER_LETTERS = frozenset("s en et er ene ens ets".split())
_UNITS = {"km": "kilometer", "km2": "kvadratkilometer", "m2": "kvadratmeter", "kg": "kilo", "cm": "centimeter", "mm": "millimeter", "m": "meter", "kilometer": "kilometer", "mbit": "megabit", "mb": "megabyte", "gbit": "gigabit", "miles": "miles", "mi": "miles", "l": "liter"}
_PER = {"t": "i timen", "h": "i timen", "time": "i timen", "s": "i sekundet", "sek": "i sekundet", "min": "i minuttet"}
# English sounds in the mouth of a Norwegian.
_ENGLISH = {"ɹ": "ɾ", "l̴": "l", "ɜ˞": "øːɾ", "ə˞": "əɾ", "eɪ": "ɛɪ", "oʊ": "ɔʊ", "aɪ": "ɑɪ", "aʊ": "æʉ", "ɔɪ": "ɔʏ", "i": "iː", "u": "uː", "w": "v", "z": "s", "ʒ": "ʃ", "θ": "t", "ð": "d",
            "g": "ɡ", "a": "ɑ", "o": "ɔ", "əa": "ɑ", "əo": "ɔ", "əi": "ɪ", "əu": "œ", "ʌ": "œ"}


class Norwegian(RuleG2P):
    lang = "nb"
    SHORT = {"ca": "cirka", "kr": "kroner", "mrd": "milliarder", "mill": "millioner", "pga": "på grunn av", "dvs": "det vil si", "evt": "eventuelt",
             "hhv": "henholdsvis", "jf": "jamfør", "mm": "med mer", "mfl": "med flere", "st": "sankt", "eks": "eksempel"}
    UNIT = {"mi": "miles", "mph": "miles i timen", "USD": "dollar", "mi2": "kvadratmiles", "mm2": "kvadratmillimeter", "cm2": "kvadratcentimeter"}
    SIGN = {"&": "og", "=": "er", "+": "pluss", "¥": "yen"}

    def number(self, digits: str) -> list[str] | None:
        n = super().number
        if re.fullmatch(r"1[1-9]\d\d", digits):                       # 1997: nitten nittisju
            rest = digits[2:]
            return n(digits[:2]) + (["hundre"] if rest == "00" else ["hundre", "og"] + n(rest[1]) if rest[0] == "0" else n(rest))
        if re.fullmatch(r"\d{1,2}\.\d\d", digits):                    # a time, 14.30
            return n(digits.split(".")[0]) + n(digits.split(".")[1])
        return n(digits)

    def _tokens(self, text):
        out = []
        for t, span, ps in super()._tokens(text):
            if t.isdigit() and 0 < int(t) < 40 and len(t) < 3 and re.match(r"\. ?[a-zæøå]", text[span[1]:]):    # 21. mars
                n = int(t)
                ps = [_ORDINAL[n]] if n in _ORDINAL else [("tjue" if n < 30 else "tretti") + _ORDINAL[n % 10]]
            elif out and names.roman(t):                                                        # Elizabeth II
                n = names.roman(t)
                ps = ["den", _ORDINAL[n]] if n in _ORDINAL else ps
            out.append((t, span, ps))
        out = names.rates(out, text, _UNITS, _PER, "ganger", {"1/2": "en halv", "1/3": "en tredjedels", "1/4": "en fjerdedels", "1/5": "en femtedels", "2/3": "to tredjedeler", "3/4": "tre fjerdedeler"})
        return names.marked(out, text, lambda w: w in WORDS or w in STEMS or w in ROOTS, _AFTER_LETTERS, frozenset())

    def _letters(self, s: str) -> str:
        """One part of a word (no compound) by the letter rules."""
        units = _units(s)
        at = _stressed(units, s)
        out, v = [], -1
        nv = sum(x for _, x in units)
        for k, (u, is_v) in enumerate(units):
            prev = units[k - 1][0] if k else ""
            nxt = units[k + 1][0] if k + 1 < len(units) else ""
            if not is_v:
                out.append(_consonants(u, prev, nxt, k == 0, k == len(units) - 1))
                continue
            v += 1
            if v and out and units[k - 1][1]:
                out.append(".")
            rest = s[sum(len(x) for x, _ in units[:k + 1]):]
            if u in _DIPH:
                out.append(_DIPH[u])
            elif v != at:
                if u == "e" and v > at:
                    out.append("ɛ" if len(nxt) > 1 and "e" + rest not in _WEAK else "ə")
                elif u == "e" and v == 0 and s.startswith(("be", "ge")) and at == 1:
                    out.append("ə" if s[0] == "g" else "e")
                elif u == "e" and nxt[:1] == "r" and nxt != "r":
                    out.append("æ")
                elif u == "e" and len(nxt) > 1:
                    out.append("ɛ")
                elif u == "i" and len(nxt) > 1:
                    out.append("ɪ")
                elif u == "o" and (v > at or len(nxt) > 1 and nxt[0] in "rsfl"):
                    out.append("ɔ" if nxt else "u")
                else:
                    out.append(_VOWEL[u][2])
            else:
                long = nxt == "" or (len(nxt) == 1 and nxt != "x" and not (nxt == "m" and not rest[1:]) and nxt != "j") or nxt in _LONG_OK or nxt == "sj"
                x = _VOWEL[u][0 if long else 1]
                if u == "e" and nxt == "rt" and rest[2:] in ("", "e") and at and v == at:      # etablert
                    x, long = "eː", True
                if u == "e" and nxt[:1] == "r" and not long:
                    x = "eː" if nxt == "r" and rest[1:] else "æː" if nxt in ("rn", "rd", "rl") else "æ" if len(nxt) > 1 else "eː"
                elif u == "o" and long and nxt == "v":
                    x = "oː"
                elif u == "o" and not long and nxt[:1] == "m" and nv == 1:
                    x = "ʊ"
                elif u == "u" and not long and nxt[:2] in ("kk", "ng", "nk", "mm", "pp"):
                    x = "ʊ"
                out.append(x)
        ipa = "".join(out)
        if len(s) > 2 and s.endswith("ig") and at < nv - 1:
            ipa = ipa[:-2] + "i"
        return ipa

    def _ending(self, s: str) -> str:
        """Regular endings that the letter rules do not see."""
        ipa = self._letters(s)
        ipa = re.sub(r"ii?ɡ(?=ə|ɪ|st|s$|$)", "i", ipa) if re.search(r"ig(?:e|es|ere|st|ste|het|s)?$", s) and len(s) > 4 else ipa
        if re.search(r"(?:[^aeiouyæøå]|i)et$", s) and len(s) > 3 and ipa.endswith("ət"):
            ipa = ipa[:-1] + "(t)"
        return ipa

    def _part(self, s: str) -> tuple[str, ...] | None:
        """A known stem with a regular ending."""
        if s in STEMS:
            return STEMS[s]
        of = lambda x: STEMS.get(x) or (WORDS.get(x) if len(x) > 4 else None)      # noqa: E731
        for k in range(min(6, len(s) - 2), 0, -1):
            stem, end = s[:-k], s[-k:]
            if end not in _ENDINGS:
                continue
            e = _ENDINGS[end]
            r = of(stem)
            if not r and end[0] == "e" and of(stem + "e"):
                r = tuple(x[:-1] for x in of(stem + "e"))
            if not r and len(stem) > 3 and stem[-1] == stem[-2]:
                r = of(stem[:-1])
            if not r:
                continue
            if e == "t":
                r = tuple(re.sub("(ɪd|ed|d)$", "", x) for x in r)
            return tuple(x + e for x in r)
        return None

    def _known(self, s: str) -> bool:
        if s in STEMS or _stem(s) in ("rapport", "transport", "eksport", "import", "produs", "kontroll", "organis") or s in ROOTS or s in _TAIL or s in WORDS and len(s) > 3:
            return True
        for k in range(1, min(5, len(s) - 2)):
            stem, end = s[:-k], s[-k:]
            if end in _ENDINGS and (stem in STEMS or stem in ROOTS or end[0] == "e" and (stem + "e" in ROOTS or stem + "e" in STEMS)
                                    or len(stem) > 3 and stem[-1] == stem[-2] and stem[:-1] in STEMS):
                return True
        return False

    def _split(self, s: str) -> tuple[str, str] | None:
        """The two halves of a compound: both known, or the first known and long."""
        best = None
        has = lambda x: x in STEMS or x in ROOTS      # noqa: E731
        for linked in (False, True):                    # klasse-side before klasses-ide
            for k in range(len(s) - 2, 1, -1):
                a, b = s[:k], s[k:]
                onset = re.match(r"[^aeiouyæøå]*", b).group()
                if onset and onset not in _ONSETS or not any(ch in _V for ch in b):
                    continue
                if has(a) == linked or a[-1] == "e" and re.match("ring(en|er|ene|s)?$", b):          # plasse-ring is plasser-ing
                    continue
                if linked and not (a[-1] in "se" and len(a) > 3 and has(a[:-1]) or a.endswith("er") and len(a) > 3 and has(a[:-2])):
                    continue
                if self._known(b) and (len(b) > 2 or b in ("øy", "by", "is", "år", "ro", "bo")) and b not in _NO_PART:
                    return a, b
                if len(a) >= 4 and len(b) >= 5 and best is None and b[0] not in _V and self._split(b):
                    best = (a, b)
        return best

    @functools.cached_property
    def _lex(self):
        return C.load_lexicon("nb.tsv.gz")[0]

    @functools.lru_cache(maxsize=20000)
    def _read(self, s: str) -> tuple[str, ...]:
        """The pronunciations of a word on its own."""
        if s in WORDS:
            return WORDS[s]
        if s in _TAIL:
            return (_TAIL[s],)
        r = self._lex.get(s)
        if r or len(s) > 4 and s[-1] == "s" and self._lex.get(s[:-1]):       # listed, or the genitive of a listed word
            return (r or self._lex.get(s[:-1]) + "s",)
        r = self._part(s)
        if r:
            return r
        m = re.match("for(?=andr|urens|utse|utsatt|enkl|ent|ener|elsk|eld)(.+)", s)          # for- before a vowel is a syllable of its own
        if m and not s.startswith("foreldre"):
            return tuple("fɔɾ." + x for x in self._read(m[1]))
        m = re.match(r"(uten|innen|sammen)(?=[^aeiouyæøå]|om)(.{4,})", s)
        if m and s not in ROOTS:
            return tuple({"uten": "ʉːtən", "innen": "ɪnən", "sammen": "sɑmən"}[m[1]] + "." + x for x in self._read(m[2]))
        m = _BEFORE.match(s)
        for k in range(len(m[2]) - 1 if m else -1, 1, -1):          # opp-nå, be-står; also with an ending: til-bud-et
            r, e = m[2][:k + 1], m[2][k + 1:]
            if r in _AFTER and (not e or e in _ENDINGS and _AFTER[r][0][-1] not in "ːɾ" and len(r) > 2):
                return (_BEFORE_SAID.get(m[1], WORDS.get(m[1], ("",))[0]) + "." + _AFTER[r][0] + _ENDINGS[e],)
        if s not in ROOTS or _APART.match(s):
            m = _LINKED.match(s)
            p = m.groups() if m and re.match(r"[^aeiouyæøå]*", m[2]).group() in _ONSETS | {""} else self._split(s)
            if p:
                a, b = (self._read(x) for x in p)
                n = max(len(a), len(b))
                return tuple(a[min(k, len(a) - 1)] + "." + b[min(k, len(b) - 1)] for k in range(min(n, 3)))
            for t in _TAILS:
                if s.endswith(t) and len(s) > len(t) + 2 and any(ch in _V for ch in s[:-len(t)]) and s[-len(t) - 1] != t[0]:
                    return tuple(x + "." + _TAIL[t] for x in self._read(s[:-len(t)]))
            m = re.match(r"(gjennom|gjen|over|under|etter|fram|frem|fore|hoved|selv|fast|unn|inter|super|inn|opp|til|mot|med|sam|van|ned|mis|for|an|av|på|ut|om|bi|u)(?=[^aeiouyæøå])(.{4,})", s)
            if m and re.match(r"[^aeiouyæøå]*", m[2]).group() in _ONSETS and m[1] not in ("for", "om", "an", "mis", "van", "bi", "sam", "med", "u") or m and m[1] in ("u", "an", "om", "mis", "sam", "med") and self._known(m[2]):
                a = {"u": "ʉː", "an": "ɑn", "mis": "mɪs", "van": "vɑn", "bi": "biː", "sam": "sɑm", "fore": "foːɾə", "inter": "ɪntəɾ", "super": "sʉːpəɾ", "gjennom": "jɛnːɔm"}.get(m[1])
                return tuple((a or x) + "." + y for x in self._read(m[1])[:1] for y in self._read(m[2])[:3])
        return (self._ending(s),)

    def plain(self, s: str) -> list[str]:
        """The readings of a word on its own, for the build of the word list."""
        return [self._finish(x) for x in self._read(s)]

    @staticmethod
    def _finish(ipa: str) -> str:
        """r with a following t, d, n, l, s, inside the word."""
        ipa = re.sub(r"ɾ(\.?)([tdnls])(?!j)", lambda m: m[1] + _RETRO[m[2]], ipa)
        ipa = re.sub(r"([ʈɖɳɭʂ])([tdnls])", lambda m: m[1] + (_RETRO[m[2]] if m[2] in "tdns" else m[2]), ipa)
        ipa = re.sub(r"([ptkbdɡfvsʃçmnŋlɾjʈɖɳɭʂ])ː", r"\1", ipa)     # doubled consonants are not long
        ipa = re.sub(r"([ptkbdɡfvsʃçmnŋlɾj])(\.?)\1", r"\2\1", ipa)
        return ipa

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        before = before.rstrip("~=")
        if word[-1:] == "~":                                         # an English name
            ipa = self._finish(names.said(word[:-1], _ENGLISH))
            return list(dict.fromkeys(_heard(ipa, k) for k in range(4)))
        if "=" in word:                                              # letters: "tv=en"
            a, _, e = word.partition("=")
            ipa = ".".join("veː" if a == "bmw" and c == "w" else self._letter_names.get(c) or _VOWEL[c][0] for c in a) + ("." if e[:1] == "e" else "") + _ENDINGS.get(e, "")
            return list(dict.fromkeys(_heard(ipa, k) for k in range(4)))
        s = re.sub(r"[^a-zæøå]", "", word.replace("é", "é").translate(_FOLD).replace("é", "e"))
        if not s:
            return []
        s = _PAIR.get((s, after), _PAIR.get((before, s, ""), s))       # f.eks. and the like come as two words
        r = self._read(s) if any(ch in _V for ch in s) or s in WORDS else (".".join(self._letter_names[ch] for ch in s),)
        r = [self._finish(x) for x in r]
        if after[:1] in ("t", "d", "n", "l", "s"):                  # har du: one retroflex sound instead of r + d
            r = [x[:-1] + "(ɾ)" if x.endswith("ɾ") else x for x in r]
        if before.endswith("r") and s[0] in "tdn" and r[0][0] in "tdn":
            r = [r[0]] + [_RETRO[x[0]] + x[1:] for x in r if x[0] in _RETRO]
        elif before.endswith("r") and s[0] == "s" and r[0][0] in "sʂ":
            r = [r[0]] + ["ʂ" + x[1:] for x in r]
        return list(dict.fromkeys(_heard(r[min(k, len(r) - 1)] if k > 1 else r[0], k) for k in range(4)))

    _letter_names = dict(b="beː", c="seː", d="deː", f="ɛf", g="ɡeː", h="hoː", j="jɔd", k="koː", l="ɛl", m="ɛm", n="ɛn", p="peː", q="kʉː",
                         r="æɾ", s="ɛs", t="teː", v="veː", w="dɔbəltveː", x="ɛks", z="sɛt")


def build() -> Norwegian:
    return Norwegian()
