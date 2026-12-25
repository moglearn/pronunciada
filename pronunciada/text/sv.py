"""Swedish text front-end: spelling to sounds by rule. Standard Central Swedish.

A word is cut into its parts (compounds, particles, prefixes), and each part into a stem and its
endings. The stem has the stress: on its only vowel, on the first one in native words, near the end
in loans. The stressed vowel is long before one consonant and short before two; the others are short.
Words that these rules read in another way than the NST lexicon are listed in data/lex/sv.tsv.gz
(scripts/build_nordic_lexicon.py). Then r melts with a following t, d, n, s, l into one sound, also across parts and words. Last every
sound gets the ways it is commonly said (WAYS_OF). Where the speech model writes a neighbouring
symbol for a sound that is right, that symbol is one of the ways: ʃ for both sj- and tj-, yː for ʉː.
"""
from __future__ import annotations

import functools
import re

from . import _eu_common as C
from . import _nl_names as names
from ._rules import RuleG2P

LETTER = "aeiouyåäöéèêàáâãíìîïóòôõøúùûüýæəœëāēīōūıăėęąőű"
FLAT = {ord(c): b for a, b in (x.split("=") for x in "ëèêēėę=e ïíìîīı=i áàâãāăą=a óòôõō=o úùûūů=u ýÿü=y æ=ä øœő=ö ñń=n çć=c šş=s žźż=z ř=r ł=l đ=d ğ=g ť=t".split()) for c in a}
LONG = {"a": "ɑː", "e": "eː", "i": "iː", "o": "uː", "u": "ʉː", "y": "yː", "å": "oː", "ä": "ɛː", "ö": "øː"}
SHORT = {"a": "a", "e": "ɛ", "i": "ɪ", "o": "ɔ", "u": "ɵ", "y": "ʏ", "å": "ɔ", "ä": "ɛ", "ö": "œ"}
WEAKER = {**SHORT, "e": "E", "o": "U"}                      # unstressed: E as in gatEn, U between ʊ and ɔ
VOWEL = "aeiouyɑɛɪʊɔɵʏœøʉæəEUO"
SOUND = re.compile(r"\((.)\)|[aɛɔ]͡.|.ː|.")
MELT = {"t": "ʈ", "d": "ɖ", "n": "ɳ", "s": "ʂ", "l": "ɭ"}

# Words and stems that do not read by rule: spelled the way they are said, or in sounds after a "/".
AS = """
särskilt /sæːrɧɪlt; särskild /sæːrɧɪld; särskilda /sæːrɧɪlda; nära /næːra; utanför /ʉːtanfœːr; viss /vɪs; media /meːdɪ.a; medier /meːdɪ.Er; medierna /meːdɪ.Eɳa; mediet /meːdɪ.Et; års /oːrs; sågs /soːgs;
tusentals /tʉːsEntɑːls; miljontals /mɪljuːntɑːls; hundratals /hɵndratɑːls; dussintals /dɵsɪntɑːls; tiotals /tiːʊtɑːls; tiotusentals /tiːʊtʉːsEntɑːls; ettusen /ɛtʉːsEn; cent /sɛnt; frankrike /fraŋkriːkE; frankrikes /fraŋkriːkEs; österrike /œstErriːkE;
föräldrarna /fœrɛldraɳa; bolag /buːlɑːg; bostad /buːstɑːd; bostads /buːstɑːds; bostäder /buːstɛːdEr; mena /meːna; menar /meːnar; menade /meːnadE; menat /meːnat; menas /meːnas; ensam /ɛnsam; ensamma /ɛnsama; format /fɔrmɑːt; hårddisk /hoːɖɪsk;
bakterie /bakteːrɪ.E; bakterier /bakteːrɪ.Er; bakterien /bakteːrɪ.En; privilegiet /prɪvɪleːgɪ.Et; privilegier /prɪvɪleːgɪ.Er; kanadensisk /kanadɛnsɪsk; kanadensiska /kanadɛnsɪska; huruvida /hʉːrɵviːda; tokyo /toːkɪ.ʊ; singapore /sɪŋapoːr; libyen /liːbɪ.En;
tredimensionell /treːdɪmɛnɧʊnɛl; tredimensionella /treːdɪmɛnɧʊnɛla; tredimensionellt /treːdɪmɛnɧʊnɛlt; stereotyp /steːrɛ.ʊtyːp; medie /meːdɪ.E; doktor /dɔktʊr; show /ɧɔ͡ʊ; kontor /kɔntuːr; tideräkning /tiːdErɛːknɪŋ; x-ray /ɛksrɛ͡j; youtube /jʉːtjʉːb; iphone /a͡jfɔ͡ʊn; whatsapp /vɔtsap; www /veː.veː.veː; strikt /strɪkt; strikta /strɪkta; samling /samlɪŋ; samlingar /samlɪŋar; samlingen /samlɪŋEn; organism /ɔrganɪsm; organismen /ɔrganɪsmEn; klagomål /klɑːgʊmoːl;
hushåll /hʉːshɔl; hushållet /hʉːshɔlEt; hushållen /hʉːshɔlEn; självhushåll /ɧɛlvhʉːshɔl; lägenhet /lɛːgEnheːt; lägenheten /lɛːgEnheːtEn; lägenheter /lɛːgEnheːtEr; nigeria /nɪgeːrɪa; katolik /katʊliːk; katoliker /katʊliːkEr;
diagnos /dɪagnoːs; diagnosen /dɪagnoːsEn; diagnoser /dɪagnoːsEr; nuförtiden /nʉːfœʈiːdEn; frigör /friːjœːr; frigöra /friːjœːra; barca /barsa; ungerns /ɵŋEɳs; välskött /vɛːlɧœt; snowboard /snɔʊbɔːɖ; snowboardåkning /snɔʊbɔːɖoːknɪŋ;
hushållskemikalier /hʉːshɔlsɕEmɪkɑːlɪEr; självhushållsjordbruk /ɧɛlvhʉːshɔlsjuːɖbrʉːk; lillebror /lɪlEbruːr; storebror /stuːrEbruːr; väsentlig /vɛsɛntlɪ(g); väsentligt /vɛsɛntlɪ(k)t; väsentliga /vɛsɛntlɪga;
och /ɔ(k); att /a(t); i /iː; en /ɛn; ett /ɛt; av /ɑːv; är /æːr; på /poː; för /fœr; det /deː(t); de /dɔm; den /dɛn; dem /dɔm; till /tɪl; med /meː(d); har /hɑːr; kan /kan; om /ɔm; du /dʉː; inte /ɪntE; från /froːn; var /vɑːr; vart /vaʈ; sig /sɛ͡j; mig /mɛ͡j; dig /dɛ͡j;
han /han; hon /hʊn; honom /hɔnɔm; henne /hɛnE; hennes /hɛnEs; hans /hans; man /man; men /mɛn; min /mɪn; din /dɪn; sin /sɪn; mitt /mɪt; ditt /dɪt; sitt /sɪt; mina miina; dina diina; sina siina; vi /viː; ni /niː; jag /jɑː(g); nu /nʉː; hur /hʉːr; vad /vɑː(d); sade /sa; sa /sɑː; säga /sɛja; säger /sɛjEr; sägs /sɛjs; sagt /sakt; lägga lägga; lägger lägger;
som /sɔm; någon /noːɡɔn; något /noːɡɔt; några /noːɡra; någonsin /noːɡɔnsɪn; någonstans /noːɡɔnstans; någonting /noːɡɔntɪŋ; sådan /soːdan; sådana /soːdana; sådant /soːdant; också /ɔksɔ; mycket /mʏkE(t); gammal /gamal; dag /dɑː(g); idag /ɪdɑː(g); igår /ɪɡoːr; igen /ɪjɛn; igenom /ɪjeːnɔm; genom /jeːnɔm; hade /hadE; skulle /skɵlE; ska /skɑː; skall /ska(l); bli /bliː; blir /bliːr; blev /bleːv; blivit bliivit; 
än /ɛn; ens /eːns; vän /vɛn; igång /ɪɡɔŋ; ihop /ɪhuːp; ihåg /ɪhoːɡ; iväg /ɪvɛːɡ; ifrån /ɪfroːn; ibland /ɪblan(d); istället /ɪstɛlEt; hem /hɛm; hemma hemma; rum /rɵm; kom /kɔm; fem /fɛm; dom /dɔm; tom /tʊm; bott /bʊt; ur /ʉːr; un /ɵn; hos /huːs; vilka vilka; vars /vaʂ; dess /dɛs; deras /deːras; där /dæːr; här /hæːr; när /næːr; bara baara; utan uutan; sedan /seːdan; mellan mellan; innan innan; annan annan; redan /reːdan; nästan nästan; medan /meːdan; sällan sällan; samman samman; tillsammans /tɪlsamans; annars /anaʂ;
kyrka /ɕʏrka; människa /mɛnɪɧa; människan /mɛnɪɧan; människor /mɛnɪɧUr; människorna /mɛnɪɧʊɳa; mänsklig /mɛnsklɪ(g); världen /væːɖEn; värld /væːɖ; världens /væːɖEns; världs /væːɖs; karl /kɑːr; karlar /kɑːrar; stjärna /ɧæːɳa; stjärn /ɧæːɳ; bjuda bjuuda;
åtta åtta; sju /ɧʉː; sjutton /ɧɵtɔn; sjuttio /ɧɵtɪ(ʊ); fyrtio /fœʈɪ(ʊ); förti /fœʈɪ; förtio /fœʈɪ(ʊ); tjugo /ɕʉːɡʊ; tjugi /ɕʉːɡɪ; tjuge /ɕʉːɡE; tio /tiː(ʊ); nio /niː(ʊ); trettio /trɛtɪ(ʊ); femtio /fɛmtɪ(ʊ); sextio /sɛkstɪ(ʊ); åttio /ɔtɪ(ʊ); nittio /nɪtɪ(ʊ); femton /fɛmtɔn; sexton /sɛkstɔn; arton /ɑːʈɔn; nitton /nɪtɔn; tretton /trɛtɔn; fjorton /fjuːʈɔn; elva elva; tolv /tɔlv; tusen /tʉːsEn; hundra hundra; miljon /mɪljuːn; miljoner /mɪljuːnEr; miljard /mɪljɑːɖ; miljarder /mɪljɑːɖEr; elfte /ɛlftE; tolfte /tɔlftE; sjätte /ɧɛtE; femte /fɛmtE; sjuttonde /ɧɵtɔndE; stycken /stʏkEn; kronor /kruːnUr; dylikt /dyːliːkt; första /fœʂta; förste /fœʂtE; först /fœʂt; tredje /treːdjE; fjärde /fjæːɖE; sjunde /ɧɵndE; en-/ɛn;
morgon /mɔr(g)ɔn; morgonen /mɔr(g)ɔnEn; imorgon /ɪmɔr(g)ɔn; vatten vatten; mor /muːr; far /fɑːr; bror /bruːr; moder mooder; bonde /bʊndE; blomma /blʊma; blommor /blʊmUr; blom /blʊm; ost /ʊst; onsdag /ʊnsdɑː(g); moster /mʊstEr; ord /uːɖ; ort /ʊʈ; orter /ʊʈEr; ormar /ʊrmar; orm /ʊrm; fort /fʊʈ; bort /bɔʈ; borta /bɔʈa; stor /stuːr; son /soːn; sova /soːva; lova /loːva; lov /loːv; lovar /loːvar; hov /hoːv; kol /koːl; ov /oːv; oväder /uːvɛːdEr; ovan /oːvan; ovanför /oːvanfœr; 
gör /jœːr; göra /jœːra; gjorde /juːɖE; gjort /juːʈ; ger /jeːr; ge /jeː; gav /ɡɑːv; gett /jɛt; givit jiivit; gick /jɪk; gång /ɡɔŋ; gärna /jæːɳa; går /ɡoːr; få /foː; får /foːr; fick /fɪk; kör /ɕœːr; köra /ɕœːra; hör /hœːr; höra /hœːra; gillar jillar; gilla jilla; gille jille;
egen /eːɡEn; egna /eːŋna; eget /eːɡEt; egentligen /ɪjɛntlɪ(g)En; längre /lɛŋrE; längst /lɛŋst; yngre /ʏŋrE; yngst /ʏŋst; högt /hœkt; högst /hœkst; störst /stœʂt; större /stœrE; största /stœʂta; bättre bättre; bäst bäst; mindre mindre; minst minst; nära nära; närmare närmare; nästa nästa; hellre hellre;
enligt /eːnlɪ(k)t; möjlig /mœjlɪ(g); möjligt /mœjlɪ(k)t; möjliga /mœjlɪɡa; möjligen /mœjlɪɡEn; roligt /ruːlɪ(k)t; troligt /truːlɪ(k)t; troligen /truːlɪgEn; trolig /truːlɪ(g); roliga /ruːlɪga; 
arbete /arbeːtE; arbeta /arbeːta; arbetar /arbeːtar; arbetare /arbeːtarE; arbets /arbeːts; arbet /arbeːt; huvud /hʉːvɵd; huvudet /hʉːvɵdEt; början börjann; medelhavet /meːdElhɑːvEt;
restaurang /rɛstUraŋ; hotell /hUtɛl; hotellet /hUtɛlEt; station /staɧuːn; nation /natɧuːn; energi /ɛnærʃiː; energin /ɛnærʃiːn; regering /rEjeːrɪŋ; regeringen /rEjeːrɪŋEn; regeringens /rEjeːrɪŋEns; regeringar /rEjeːrɪŋar; regera /rEjeːra; religion /rElɪɡɪ|juːn; religioner /rElɪjuːnEr; region /rEɡɪuːn; ingenjör /ɪnɧEnjøːr; ingenjörer /ɪnɧEnjøːrEr; projekt /prʊɧɛkt; projektet /prʊɧɛktEt; objekt /ɔbjɛkt; objektiv /ɔbjEktiːv; journalist /ɧʊɳalɪst; journalister /ɧʊɳalɪstEr; garage /ɡarɑːɧ; genre /ɧaŋEr; geni /jEniː; general /jEnErɑːl; generation /jEnEraɧuːn; genererar /jEnEreːrar; generera /jEnEreːra; generell /jEnErɛl; generellt /jEnErɛlt; generellt /jEnErɛlt; giraff /ɧɪraf; bagage /baɡɑːɧ; passagerare /pasaɧeːrarE; miljö /mɪljøː; chaufför /ɧɔføːr; regissör /rEɧɪsøːr; 
person /pæʂuːn; personer /pæʂuːnEr; personen /pæʂuːnEn; personal /pæʂʊnɑːl; personlig /pæʂuːnlɪ(g); personliga /pæʂuːnlɪɡa; telefon /tElEfoːn; zon /suːn; ton /tuːn; period /pɛrɪuːd; europa /EʊrUːpa; europeisk /EʊrUpeːɪsk; europeiska /EʊrUpeːɪska; president /prEsɪdɛnt; problem /prʊbleːm; problemet /prʊbleːmEt; problemen /prʊbleːmEn; system /sʏsteːm; systemet /sʏsteːmEt; program /prʊɡram; programmet /prʊɡramEt; exempel /ɛksɛmpEl; politik /pʊlɪtiːk; polis /pʊliːs; polisen /pʊliːsEn; politisk /pʊliːtɪsk; politiska /pʊliːtɪska; politiker /pʊliːtɪkEr; musik /mɵsiːk; kilometer /ɕɪlʊmeːtEr; kilo /ɕiːlʊ; meter /meːtEr; meters /meːtEʂ; centimeter /sɛntɪmeːtEr; millimeter /mɪlɪmeːtEr; procent /prʊsɛnt;
japan /jɑːpan; kina /ɕiːna; kinesisk /ɕɪneːsɪsk; kinesiska /ɕɪneːsɪska; sverige /sværjE; sveriges /sværjEs; svensk /svɛnsk; amerika /ameːrɪka; amerikansk /amErɪkɑːnsk; amerikanska /amErɪkɑːnska; afrika /ɑːfrɪka; afrikansk /afrɪkɑːnsk; afrikanska /afrɪkɑːnska; asien /ɑːsɪEn; australien /aʊstrɑːlɪEn; italien /ɪtɑːlɪEn; frankrike /fraŋkriːkE; england /ɛŋland; engelsk /ɛŋElsk; engelska /ɛŋElska; tyskland /tʏskland; spanien /spanɪEn; turkiet /tɵrkiːEt; kanada /kanada; indien /ɪndɪEn; norge /nɔrjE; danmark /danmark; finland /fɪnland; stockholm /stɔkhɔlm; göteborg /jœtEbɔrj; paris /pariːs; london /lɔndɔn; berlin /bæɭiːn; mexiko /mɛksɪkʊ; australiensisk /aʊstralɪɛnsɪsk; australiensiska /aʊstralɪɛnsɪska; 
januari /janʊɑːrɪ; februari /fEbrʊɑːrɪ; mars /maʂ; april /aprɪl; maj /maj; juni /jʉːnɪ; juli /jʉːlɪ; augusti /aʊɡɵstɪ; september /sɛptɛmbEr; oktober /ɔktuːbEr; november /nʊvɛmbEr; december /dEsɛmbEr; måndag /mɔndɑː(g); tisdag /tiːsdɑː(g); torsdag /tuːʂdɑː(g); fredag /freːdɑː(g); lördag /lœːɖɑː(g); söndag /sœndɑː(g);
team /tiːm; teamet /tiːmEt; internet /ɪntænɛt; online /ɔnla͡jn; website /vɛbsa͡jt; show /ɧɔʊ; jobb /jɔb; design /dEsa͡jn; image /ɪmɪdʃ; the /dE; of /ɔv; and /ɛnd; new /njʉː; york /jɔrk; city /sɪtɪ; john /jɔn; george /jɔrj; radio /rɑːdɪʊ; video /viːdEʊ; foto /fuːtʊ; bio /biːʊ; studio /stʉːdɪʊ; historia /hɪstuːrɪa; historien /hɪstuːrɪEn; kille /kɪlE; kille /kɪlE; kex /kɛks; kö /køː; familj /famɪlj; familjer /famɪljEr; linje linje; terrass terrass; maskin /maɧiːn; maskiner /maɧiːnEr; 
tidning tiidning; tidningen tiidningen; tidningar tiidningar; väl /vɛːl; väldigt /vɛldɪ(k)t; väldig /vɛldɪ(g); ganska ganska; kanske /kanɧE; alltid /altiːd; aldrig /aldrɪ(g); aldrig /aldrɪ(g); ytterligare ytterligare; dock /dɔk; trots /trɔts; vidare viidare; antingen antingen; eller eller; heller heller; samt samt; samma samma; även /ɛːvEn; hela heela; helt /heːlt; hel /heːl; fint /fiːnt; lite liite; litet liitet; vit /viːt; vitt vitt; igenom /ɪjeːnɔm; omkring /ɔmkrɪŋ; dessutom /dɛsʉːtɔm; utom /ʉːtɔm; inom /ɪnɔm; förutom /fœrʉːtɔm; eftersom /ɛftEʂɔm; därför /dæː(r)fœr; varför /varfœr; varje varje; vilket vilket; vilken vilken; 
cykel /sʏkEl; cyklar /sʏklar; cykla /sʏkla; åtminstone /ɔtmɪnstɔnE; framför /framfœr; jämfört /jɛmfœːʈ; sen /sɛn; ner /neːr; ned /neː(d); upp /ɵp; ut /ʉːt; över /øːvEr; under /ɵndEr; efter /ɛftEr; skola skoola; skol /skuːl; solen soolen; sol /suːl; stora stoora; stort /stuːʈ; väg /vɛːɡ; vägen /vɛːɡEn; vägar /vɛːɡar; varit vaarit; vara vaara; gemensam /jEmeːnsam; gemensamt /jEmeːnsamt; gemensamma /jEmeːnsama; självklart /ɧɛlvklɑːʈ;
barn /bɑːɳ; gård /ɡoːɖ; hård /hoːɖ; bord /buːɖ; jord /juːɖ; nord /nuːɖ; nordlig /nuːɖlɪ(g); mord /muːɖ; norra norra; borde /buːɖE; bor /buːr; bo /buː; skog /skuːɡ; bok /buːk; bra /brɑː; glas /ɡlɑːs; ögon /øːɡɔn; öga ööga; öra /œːra; pojke /pɔjkE; pojk /pɔjk; flicka flicka; folk /fɔlk; konung konung; honung /hoːnɵŋ; träd /trɛː(d); trädgård /trɛ(d)ɡoːɖ; huvudstad /hʉːvɵ(d)stɑː(d); stad /stɑː(d); staden /stɑːdEn; god /ɡuː(d); goda gooda; gott /ɡɔt; röd /røːd; bröd /brøː(d); blad /blɑːd; ved /veːd; tid /tiːd; tiden /tiːdEn; sida siida; 
sken /ɧeːn; skina /ɧiːna; själv /ɧɛlv; själva /ɧɛlva; stjäla /ɧɛːla; hjälp /jɛlp; hjälpa /jɛlpa; hjälper /jɛlpEr; ljus /jʉːs; djup /jʉːp; djur /jʉːr; hjul /jʉːl; skjuta /ɧʉːta; människ /mɛnɪɧ; människo /mɛnɪɧU; läsa lääsa; språk /sproːk; ledde ledde; dött dött; död /døːd; döda dööda; sätt sätt; nöt nööt; 
universitet /ɵnɪvæʂɪteːt; universitetet /ɵnɪvæʂɪteːtEt; situation /sɪtɵaɧuːn; situationen /sɪtɵaɧuːnEn; information /ɪnfUrmaɧuːn; international /ɪntEɳatɧUnɑːl; internationell /ɪntEɳatɧUnɛl; internationella /ɪntEɳatɧUnɛla; nationell /natɧUnɛl; nationella /natɧUnɛla; traditionell /tradɪɧUnɛl; traditionella /tradɪɧUnɛla; speciell /spEsɪɛl; speciella /spEsɪɛla; speciellt /spEsɪɛlt; officiell /ɔfɪsɪɛl; officiella /ɔfɪsɪɛla; kommersiell /kɔmæʂɪɛl; social /sʊsɪɑːl; sociala /sʊsɪɑːla; special /spEsɪɑːl; material /matErɪɑːl; materialet /matErɪɑːlEt; premiärminister /prEmjæːrmɪnɪstEr; minister /mɪnɪstEr; 

senare /seːnarE; senast /seːnast; senaste /seːnastE; sent /seːnt; sena seena; helst /hɛlst; kunskap /kɵnskɑːp; högre /høːgrE; förrän /fœrɛn; månad /moːnad; månaden /moːnadEn; månader /moːnadEr; månaderna /moːnadEɳa; hawaii /hava͡jɪ; taiwan /ta͡jwan; modern /mʊdæːɳ; moderna /mʊdæːɳa; modernt /mʊdæːɳt; romersk /rʊmEʂk; romerska /rʊmEʂka; romerskt /rʊmEʂkt;
son /soːn; män /mɛn; mäns /mɛns; männen männen; bön /bøːn; medborgare /meːdbɔrjarE; medborgar /meːdbɔrjar; borgare /bɔrjarE; ansikte ansikte; ansvar /ansvɑːr; anledning /anleːdnɪŋ; paus /pa͡ʊs; tema teema; bo /buː; tro /truː; ro /ruː; två /tvoː; tre /treː; fyra fyyra; fy /fyː; sex /sɛks; nej /nɛ͡j; hej /hɛ͡j; ja /jɑː; ju /jʉː; så /soː; då /doː; nå /noː; stå /stoː; slå /sloː; må /moː; ha /hɑː; ta /tɑː; tar /tɑːr; tog /tuːg; dra /drɑː; drar /drɑːr; drog /druːg; se /seː; ser /seːr; sett sett; ske /ɧeː; sker /ɧeːr; skedde /ɧɛdE; skett /ɧɛt; le /leː; be /beː; ber /beːr; bad /bɑːd; dö /døː; dör /dœːr; tå /toː; ko /kuː; sko /skuː; skor /skuːr; ske /ɧeː;
bred /breːd; stopp /stɔp; plan /plɑːn; planen /plɑːnEn; roman /rʊmɑːn; organ /ɔrgɑːn; tal /tɑːl; hot /huːt; mod /muːd; kust /kɵst; brist /brɪst; präst /prɛst; lista lista; äta ääta; åt /oːt; 
peter /peːtEr; martin /maʈɪn; cupen /kɵpEn; rugby /rɵgbɪ; rock /rɔk; team /tiːm; hockey /hɔkɪ; whisky /vɪskɪ; mail /mɛ͡jl; e-post /eːpɔst; by /byː; byn /byːn; star /stɑːr; park /park; central /sɛntrɑːl; schweiz /ɧvɛ͡jts; österrike /œstErriːkE; danska danska; norska /nɔʂka; norsk /nɔʂk; ryssland rysland; polen poolen; spanska spanska; spansk /spansk; kinas /ɕiːnas; indisk /ɪndɪsk; indiska /ɪndɪska;beteende /bEteː.EndE; beteendet /bEteː.EndEt; beteenden /bEteː.EndEn; religiös /rElɪɧøːs; religiösa /rElɪɧøːsa; religiöst /rElɪɧøːst; emellertid /EmɛlEʈiːd; skeptisk /skɛptɪsk; skelett /skElɛt; exemplar /ɛksEmplɑːr; minska minska; minskar minskar; minskade minskade; minskat minskat; populär /pʊpɵlæːr; uppkomst /ɵpkɔmst; ankomst /ankɔmst; inkomst /ɪnkɔmst; hårdrock /hoːɖrɔk; mission /mɪɧuːn; mormor /mʊrmʊr; morbror /mʊrbrʊr; morfar /mʊrfar; farmor /farmʊr; farbror /farbrʊr; banan /banɑːn; bananer /banɑːnEr; glass /glas; choklad /ɧʊklɑːd; handske /hanskE; handskar /hanskar; orange /ʊranɧ; tjej /ɕɛ͡j; tjejer /ɕɛ͡jEr; jeans /djiːns;
skymning /ɧʏmnɪŋ; köpman /ɕøːpman; vistas viistas; sova soova; erik /eːrɪk; karin /kɑːrɪn; kerstin /ɕæʂʈɪn; johan /juːan; johannes /jʊhanEs; maria /mariːa; sven /svɛn; gustav /gɵstav; astrid /astrɪd; ingrid /ɪŋrɪd; örebro /œːrEbruː; linköping /lɪnɕøːpɪŋ; umeå /ʉːmEoː; tänder /tɛndEr; vad /vɑː(d); vems /vɛms; vem /vɛm; hel /heːl; veta /veːta; vet /veːt; ifall /ɪfal; kärlek /ɕæːɭEk; huvudsaklig /hʉːvɵ(t)sɑːklɪ(g); huvudsakligen /hʉːvɵ(t)sɑːklɪgEn; hemmet hemmet;mɪɧuːn; missionen /mɪɧuːnEn; passion /paɧuːn; pension /paŋɧuːn; sjuk /ɧʉːk; sjuka /ɧʉːka; sjukt /ɧʉːkt; sjukdom /ɧʉːkdʊm; mästare mästare; slut /slʉːt; gjut /jʉːt; gjuta /jʉːta; mån /moːn; fortsatte /fʊʈsatE; fortsatt /fʊʈsat; fortsätter /fʊʈsɛtEr; storlek /stuːɭeːk; storleken /stuːɭeːkEn; allmän /almɛn; allmänna /almɛna; allmänhet /almɛnheːt; huvud /hʉːvɵ(d); huvuds /hʉːvɵ(t)s; föra /fœːra; förs /fœʂ; fört /fœːʈ; förde /fœːɖE; förd /fœːɖ; fördes /fœːɖEs; förare /fœːrarE; föring /fœːrɪŋ; förts /fœːʈs; fordon /fuːɖuːn; just /jɵst; justera /jɵsteːra; takt /takt; kredit /krEdiːt; profit /prUfiːt; polsk /poːlsk; polska /poːlska;
offentlig /ɔfɛntlɪ(g); offentliga /ɔfɛntlɪga; offentligt /ɔfɛntlɪ(k)t; tekniker /tɛknɪkEr; maning /mɑːnɪŋ; orkan /ɔrkɑːn; titan /tɪtɑːn; fortfarande /fʊʈfɑːrandE; farande /fɑːrandE; egypten /EjʏptEn; egyptisk /Ejʏptɪsk; egyptiska /Ejʏptɪska; levt /leːft; skridsko /skrɪskʊ; skridskor /skrɪskʊr; skridskorna /skrɪskʊɳa; domare /dʊmarE; dussin /dɵsɪn; dussintals /dɵsɪntɑːls; förenta /fœreːnta;
allting /altɪŋ; ingenting /ɪŋEntɪŋ; ingen /ɪŋEn; inget /ɪŋEt; inga /ɪŋa; valde /vɑːldE; vald /vɑːld; valda /vɑːlda; ägde /ɛːgdE; sålde sålde; såld såld; höll höll; hål /hoːl; sist /sɪst; helig /heːlɪ(g); livet /liːvEt; livets /liːvEts; liv /liːv; levde /leːvdE; styrd /stʏɖ; styrde /stʏɖE; hoppa hoppa; drygt /drʏkt; tryggt /trʏkt; lågt /loːkt; vågrätt /voːgrɛt; kemisk /ɕeːmɪsk; kemiska /ɕeːmɪska; atom /atoːm; atomer /atoːmEr; ström /strœm; dröm /drœm; söm /sœm; tom /tʊm; fartyg /fɑːʈyːg; art /ɑːʈ; arter /ɑːʈEr; start /stɑːʈ; kung /kɵŋ; tung /tɵŋ; ung /ɵŋ; tunga /tɵŋa;
hästar hästar; stormakt /stuːrmakt; storm /stɔrm; stormar /stɔrmar; form /fɔrm; norm /nɔrm; kort /kɔʈ; sport /spɔʈ; port /pʊʈ; korn /kuːɳ; horn /huːɳ; torn /tuːɳ; björn /bjœːɳ; hörn /hœːɳ; stjärt /ɧæʈ; ört /œʈ; värt /væːʈ; värd /væːɖ; färd /fæːɖ; svärd /svæːɖ; härd /hæːɖ; herde /heːɖE; vård /voːɖ; vårda /voːɖa; gärde /jæːɖE; börda /bœːɖa; börd /bœːɖ; mörda /mœːɖa; jorden /juːɖEn; ordna /oːɖna; ordning /oːɖnɪŋ; svart /svaʈ; hjärta /jæʈa; smärta /smæʈa; fart /fɑːʈ; karta /kɑːʈa; parti /paʈiː; artikel /aʈɪkEl; konsert /kɔnsæːr; expert /ɛkspæʈ; kvart /kvaʈ; kvarter /kvaʈeːr; 
kungen /kɵŋEn; drottning drottning; vetenskap /veːtEnskɑːp; vetenskaplig /veːtEnskɑːplɪ(g); vetenskapliga /veːtEnskɑːplɪga; vetenskapligt /veːtEnskɑːplɪ(k)t; egenskap /eːgEnskɑːp; landskap /landskɑːp; ledarskap /leːdarskɑːp; mästerskap /mɛstEʂkɑːp; vänskap /vɛnskɑːp; budskap /bʉːdskɑːp;
varandra /varandra; varandras /varandras; alldeles aldeeles; aldeles /aldeːlEs; faktiskt faktiskt; absolut /apsUlʉːt; direkt /dɪrɛkt; privat /prɪvɑːt; precis /prEsiːs; relativt /rɛlatiːft; relativ /rɛlatiːv; negativ /neːgatiːv; negativa /neːgatiːva; positiv /puːsɪtiːv; positiva /puːsɪtiːva; positivt /puːsɪtiːft; alternativ /altæɳatiːv; massiv /masiːv; aktiv /aktiːv; effektiv /ɛfEktiːv; motiv /mʊtiːv; motivet /mʊtiːvEt; olja /ɔlja; oljan /ɔljan; borgmästare /bɔrjmɛstarE; följa följa; berg /bærj; berget /bærjEt; bergen /bærjEn; älg /ɛlj; färg /færj; arg /arj; torg /tɔrj; korg /kɔrj; helg /hɛlj; talg /talj; sorg /sɔrj; borg /bɔrj; svalg /svalj; älskar älskar; älska älska; 
frukost /frɵkɔst; museum /mɵseːɵm; museet /mɵseːEt; teater /teɑːtEr; idé /ɪdeː; idéer /ɪdeːEr; armé /armeː; armén /armeːn; kafé /kafeː; allé /aleː; turné /tɵɳeː; 
"""
AS = dict(x.strip().replace("ɡ", "g").replace("I", "ɪ").replace("U ː", "Uː").split(" ", 1) for x in AS.replace("\n", " ").replace("en-/ɛn;", "").split(";") if " " in x.strip())
ENGLISH = """
of /ɔv; and /ɛnd; the /dE; world /wɔɖ; states /stɛ͡jts; state /stɛ͡jt; united /jʊna͡jtEd; university /jʊnɪvæʂɪtɪ; north /nɔʈ; northern /nɔʈEɳ; south /sa͡ʊt; street /striːt; school /skuːl; house /ha͡ʊs; james /djɛ͡jms; charles /tɕɑːɭs; michael /ma͡jkEl; david /dɑːvɪd; miles /ma͡jls; mile /ma͡jl; san /san; royal /rɔjal; black /blɛk; white /wa͡jt; times /ta͡jms; time /ta͡jm; news /njuːs; google /guːgEl; facebook /fɛ͡jsbʊk; microsoft /ma͡jkrʊsɔft; washington /vɔɧɪŋtɔn; chicago /ɧɪkɑːgʊ; texas /tɛksas; george /djɔrdj; bush /bʊɧ; clinton /klɪntɔn; johnson /jɔnsɔn; smith /smɪt; richard /rɪkaɖ; william /vɪljam; robert /rɔbEʈ; charter /tɕɑːʈEr; cup /kɵp; live /la͡jv; site /sa͡jt; air /æːr; airlines /æːɭa͡jns; green /griːn; club /klɵb; service /søːrvɪs; computer /kɔmpjuːtEr; street /striːt; college /kɔlɪdj; college /kɔlEdj; york /jɔrk; jazz /jas; juice /juːs; canyon /kanjɔn; thailand /ta͡jland; kenya /kɛnja; chile /tɕiːlE; peru /pErʉː; mexico /mɛksɪkʊ;
abc /ɑːbeːseː; bay /bɛ͡j; day /dɛ͡j; way /wɛ͡j; big /bɪg; art /ɑːʈ; law /loː; war /wɔr; love /lav; life /la͡jf; free /friː; open /ɔʊpEn; web /vɛb; weekend /viːkɛnd; design /dEsa͡jn; image /ɪmɪdj; blake /blɛ͡jk; lake /lɛ͡jk; wales /wɛ͡jls; harbour /hɑːrbEr; office /ɔfɪs; flight /fla͡jt; stephen /stiːvEn; steven /stiːvEn; louis /lʊiː; machu /matɕʊ; picchu /pɪtɕʊ; schneider /ɧna͡jdEr; high /ha͡j; paul /pɔːl; matthew /matjʊ; scott /skɔt; simon /siːmɔn; donald /dɔnald; trump /trɵmp; obama /ʊbɑːma; hong /hɔŋ; kong /kɔŋ; beijing /pɛ͡jtɕɪŋ; los /lɔs; angeles /andjElEs; francisco /fransɪskʊ; diego /dɪeːgʊ; juan /hʊan; jose /hʊseː; santiago /santɪɑːgʊ; puerto /pʊæʈʊ; rico /riːkʊ
"""
AS |= dict(x.strip().split(" ", 1) for x in ENGLISH.split(";"))
ENGLISH = frozenset(x.split()[0] for x in ENGLISH.split(";"))
AS = {k: v.replace("IkE", "ɪkE") for k, v in AS.items()}
AS |= dict(x.split("=") for x in """
otroliga=/uːtruːlɪga barça=/barsa engagera=/aŋgaɧeːra engagerad=/aŋgaɧeːrad engagemang=/aŋgaɧEmaŋ intog=/ɪntuːg
årtionde=/oːʈɪʊndE årtionden=/oːʈɪʊndEn årtiondena=/oːʈɪʊndEna årtiondet=/oːʈɪʊndEt laptop=/laptɔp beige=/bɛːɧ kebab=/kEbɑːb
bacon=/bɛ͡jkɔn lunch=/lɵnɕ lunchen=/lɵnɕEn brunch=/brɵnɕ kiruna=/kɪrʉːna jönköping=/jœnɕøːpɪŋ växjö=/vɛkɧøː etage=/EtɑːɧE
massage=/masɑːɧ spionage=/spɪʊnɑːɧ reportage=/rEpɔʈɑːɧ rouge=/ruːɧ skype=/ska͡jp succé=/sɵkseː gelé=/ɧEleː
manager=/mɛnEdʃEr yoghurt=/jɔgɵʈ patient=/pasɪɛnt patienter=/pasɪɛntEr öron=/œːrɔn arrangera=/araŋɧeːra lagt=/lakt
champagne=/ɧampanj""".split())
AS["religion"], AS["europa"], AS["europeisk"], AS["europeiska"] = "/rElɪjuːn", "/ɛʊruːpa", "/ɛʊrʊpeːɪsk", "/ɛʊrʊpeːɪska"
NAMES = dict(zip("abcdefghijklmnopqrstuvwxyzåäö", "ɑː beː seː deː eː ɛf geː hoː iː jiː koː ɛl ɛm ɛn uː peː kʉː ær ɛs teː ʉː veː dɵbElveː ɛks yː sɛːta oː ɛː øː".split()))
SPELLED = frozenset("usa eu fbi cia rspca dna ip vm tv pc hiv os ai it bnp gps cd dvd".split())

# Stems that compounds are made of. Only their spelling: they read by the same rules.
STEMS = """
sov rumm programm köping snö bröllop sond aspekt giv givning gående stående skriv rov födelse hetta orkester orkestr gatlykta komst middags skogs kvart läcka läkt mord spill pris ränta sjuk skrift stol sträck träffa trygg välde årig ögon
affär afton akt aktie allmän ambition ansikte ansvar antal apa arbetar arkeolog arm art artikel atom avdelning avstånd
backe bad bageri bak bakgrund bakterie balans band bank bar barn bas bekämp behov ben berg besked beslut besök betyd bibliotek biff bil bild biljett bind bisk bit björn blad blankett blick blixt block blod blomma blyerts blå bläck bo bok bokning boll bolag bomb bond bord borg borst bostad bransch brand bred brev bricka bro brott bruk brun bränsle bröd bröllop bröst bubbla budget buddhist buss by bygd bygg byggnad byrå båt bädd bär bäst bön börd börs
cell central centrum chef chans chock cirkel club cykel
dag dal dam damm dans data dator del delstat demokrati design diamant dikt dimma direkt disk djungel djup djur dom domstol dotter drag dräkt dricka driv drottning dryck dröm duk dykning dyr däck dörr död döds
eftermiddag eko ekonomi eld elev energi engelsk enhet episod erfarenhet ess exempel expert export
fabrik fack fader fakta fall familj fara fart fartyg fas fast fattig fel fest fest fiende figur film final finans fisk fjäder fjäll flagga flaska flod flotta flyg flyg flyktning flykting flykt flöde folk form forsk forskning fot foto fram fred fri frihet fru frukost frukt frys fråga fu full funktion fusk fyr fågel fångst fält fängelse färd färdig färg färja färsk fästning föda född föda följd fönster förälder företag förening förfrågan förmögenhet förråd försäkring försäljning förslag försvar förvalt
gap gas gata gatu gave gemenskap generation gift gitarr glas glädje glöd golf golv grad gran grann granne gravid grav grek gren gris grund grupp gruva gryta grå grön gräns gräs grönsak guld gul gym gymnasium gåva gård gäst
hall hals hamn hand handel handels hastighet hat hav hets helg helikopter hem herr herre hiss himmel historia hjälp hjärn hjärna hjärta hjärt hjälte hopp horn hot hotell hud hund hunger hus husbonde hushåll huvud häl hälft hälso hälsa hälsning häng hängmatta häst hög höger höjd höst höst hård hår håll hål
idé idrott individ industri infektion information influensa ingång inkomst inlägg innehåll insats insekt inspektör institut instrument intresse invasion is
jakt jobb jord jordbruk jordbävning jul jungfru järn järnväg jägare jätte
kaffe kamera kamp kanal kant kapital kapplöpning kapp karta kassa kast katt kedja kemi kemikal kilo kirurg klass klimat klippa klister klocka kloster klubb klyfta klå kläd kläder klädsel klättring knapp kniv knä kod kok kol kolon koloni kommun kommunikation komp konferens konflikt konst konstnär konsument kontakt kontor kontrakt kontroll konung korn kors kort kosmisk kost kostnad kraft krets krig kris krona krona kropp krock kryddor kryssning krydda kub kul kull kultur kund kung kungs kunskap kurs kust kvadrat kvalitet kvarter kveld kväll kvinna kvinno kvarts kyckling kyl kyrk kyrko kyrka kyss källa källar kämpe känsla kärlek kärna kärn kök köp körsbär kött kejsar kändis
lag lagstift lampa land landskap landsbygd last lastbil laser le led ledning ledar legend lek lera leverantör lever liga ligg lik likhet linje lins lista litteratur liv livs ljud ljus lokal lopp lott luck luft lugn lund lunch lung lycka lyft lyx lån långa lång låg lår lås låt läder läge läger läkar läkare läkemedel lägenhet läge lär lärar läs läxa lök löfte lön löp löpning lör lös
mage majoritet makt man mamma mark marknad mars mask maskin massa mast mat match material matta medel medeltid medborgar medicin medlem mellan memb mening mental metall metod middag mil miljard miljö militär min mina minne minister minoritet minut mjölk mjuk mjukvara mobil mode modell moder mord morgon mos motor motorcykel mun mur museum musik musik mygg myndighet myra myr mynt mål målning målar månad måne mån mått möbel möte mönster mörk
namn nation natur natt nav ned nerv nivå njur nord norr not nummer nyckel nyhet nyhets nyår nykomling nytta nål näring näsa nät nöd nöje
objekt observatör ocean offer offentlig ogräs olja olje olycka olycks omgång omlopp område operation orden ordning ordförande organisation orkester orm orsak ost
paket papper paradis park parlament parkering part parti pass passagerare patient peng penna pengar pension person pilgrim pilot pizza plan plats planet plast platta plan pojk pojke pol polis politik popul post poäng presentation president press pris privat problem process produkt produktion program projekt prov provins pund punkt påse pärla pyramid
rad radio raket ram rand rapport ras rast reaktor recept redaktör rede reform regel regering region regn regnskog reklam rekord relig religion ren renskötsel rep reporter republik rese resa rest restaurang resurs rese resenär resultat revolution ridå rik riks riksdag ring risk ritning robot rock rocka rock roll roman rop rot rubrik rum rund runda rygg rymd rymd räcke räd rätt rätts råd råtta råg rådgivar råolja röntgen rök röd röst rör rörelse röv
sak sal salt samhälle samling samma sand sats scen schema schampo sed segel seger sektor sekund semester senat serie service sida sidor sikt silver simning sinne situation sitt sjuk sjukdom sjukhus sjukvård själv själ sjö sjöng skada skade skal skatt skelett skepp skick skidor skid skidåkning skiva skjorta skog skol skola skor sko skott skrift skriv skrivar skräp skugga skuld skulptur skydd skydds skyltar skylt skylla skål skägg skär skärm skörd sköld slag slaget slakt slang slav slott slut slöja smak smitta små småstad smör snabb snö soldat sommar soppa sol sorg sort spann spel spelar spets spis spj sport sport sprick sprit språng spår språk stad stads stat stats station stark start steg sten sten stil stjärna stjärn stock stol stolpe stopp storm storlek straff strand stråk strategi streck strejk stress stri strid strids striden ström strömning studie student stund stuga styck styrka styrke styrelse styr städ ställ stäng stöd större stöt sump supermarknad sug svamp svar sväng svår svärd syd sydväst syfte sylt symbol symptom syn syre syster system syra så säkerhet säker sälj säng säsong sånger sång sår söder sökning sök sömn sött sätt
tack tag tak tal tall tank tavla te teater teknik telefon tempel temperatur tennis text teve tidning tid tids tidskrift till tillstånd tillverk timma timme ting tjänst tjänste tjänar tjuv tobak tomt topp torg torn torr total trafik transport trappa tradition trend trä träd träning träff träsk tråd tron tron trupp tryck träd trädgård tröja tsunami tull tung tunna tunnel turist turism turnering tur tvätt tvål typ tyg tysk tåg tävling tävlings tält tänk tätort tät tätt
ugn uggla uke undersök undervisning ungdom unge ung union universum universitet uppdrag uppgift uppsats ursprung ursprungs utbildning utrikes utrikes utsikt utslag utveckling utveckling utrustning utställning utrymme
vagn vakt val valp vand vandrar vandring vapen var vara varg varm varn varu vas vatten vax veck vecka vecko ved verk verkstad verksamhet verktyg version veteran vetenskap vetenskaps vik vikt vilja vill vind vinst vinter virus vis viss visum vit vitamin volym vulkan vuxen vård vår våld vågor våg väckar väder väg vägg väl väldig värde värme värd väska väst väster väst västra växt växel vätska vän vänster världs
yrke yrkes yta åker ålder ålders åld år års ång ånga åsikt åskå åska åt ägg äger ägare älv äldre äng äpple ärende ätt äventyr ö öga öken öl önskan öppning öppen öring örn öron öst öster östra övning
användar användning användnings aktivitet attack avgift avtal behandling befolkning belopp berättelse bearbetning besättning bekräft beroende borgare byggare bärare centr diagnos djurpark deltagar effekt ekvation expansion experiment familjehem farkost flöden föräldrar form försök förhållande förman forskar förlust förlossning förlåt förfarande förbud förvaltning förkämp genomsnitt geografi givare granskning gränser hantering handlingar hållare impuls
infekt inspelning intervall katastrof klinik kommitté kommission kommando konstruktion konstutställning koncept krasch kvittens känsel lagstiftning ledamot ledare ledamöter lärare läsare linjer länder lösning löpare massor medel meter metod minnen myrsten mästare mästerskap mäster månader nivå nätverk omröstning område områden operatör orsak ordna partikel plommon presskonferens produktions reaktion
resenärer riktning rikt rutin restriktion ritual samhälls sammanhang satellit sekreterare signal självmord skillnad skådespelar skådare skötar skötsel spelare sprängning stationer struktur stationer strömbrytar studie styrning ställning städer säsongs tecken tekniker tid tillverkare trupper träffar tävlande upplevelse uppfattning uppvärmning utgåva utsläpp vinnare väktare väktar världskrig åkning åkare ägar äktenskap översättning översvämning övervakning
"""
PLAIN = {"be": "bE", "för": "fœr", "er": "ær", "ge": "jE", "ent": "ɛnt", "in": "ɪn", "an": "an", "av": "ɑːv", "upp": "ɵp", "ut": "ʉːt", "om": "ɔm", "ned": "neːd", "o": "uː", "sam": "sam", "inne": "ɪnE", "ur": "ʉːr", "ner": "neːr", "miss": "mɪs", "hem": "hɛm", "vardags": "vɑːɖaks"}
ENDINGS = {e: v for e, v in (x.split("=") for x in """
a=a e=E n=n en=En et=Et er=Er ar=ar or=Ur na=na ns=ns ens=Ens ets=Ets ers=Eʂ ars=aʂ ors=ʊʂ nas=nas arna=aɳa erna=Eɳa orna=ʊɳa arnas=aɳas ernas=Eɳas ornas=ʊɳas s=s t=t as=as es=Es ade=adE ad=ad at=at ats=ats ades=adEs ande=andE andet=andEt
andes=andEs ende=EndE ande=andE are=arE aren=arEn arens=arEns ares=arEs arnas=aɳas are=arE aste=astE ast=ast te=tE de=dE des=dEs tes=tEs d=d r=r ts=ts ing=ɪŋ ingen=ɪŋEn ingar=ɪŋar ingarna=ɪŋaɳa ings=ɪŋs ingens=ɪŋEns ning=nɪŋ ningen=nɪŋEn ningar=nɪŋar ningarna=nɪŋaɳa nings=nɪŋs
ig=ɪ(g) igt=ɪ(k)t iga=ɪga ige=ɪgE igen=ɪgEn igare=ɪgarE igaste=ɪgastE igast=ɪgast lig=lɪ(g) ligt=lɪ(k)t liga=lɪga lige=lɪgE ligen=lɪgEn ligare=lɪgarE ligaste=lɪgastE isk=ɪsk iskt=ɪskt iska=ɪska iske=ɪskE iker=ɪkEr ikern=ɪkEɳ ikerna=ɪkEɳa isken=ɪskEn
het=heːt heten=heːtEn heter=heːtEr heterna=heːtEɳa hetens=heːtEns hets=heːts skap=skɑːp skapet=skɑːpEt skapen=skɑːpEn skaper=skɑːpEr skaps=skɑːps dom=dʊm domen=dʊmEn domar=dʊmar domarna=dʊmaɳa doms=dʊms sam=sam samt=samt samma=sama samhet=samheːt
bar=bɑːr bart=bɑːʈ bara=bɑːra lös=løːs löst=løːst lösa=løːsa full=fɵl fullt=fɵlt fulla=fɵla else=ElsE elsen=ElsEn elser=ElsEr elserna=ElsEɳa inna=ɪna innor=ɪnUr innorna=ɪnʊɳa ling=lɪŋ lingen=lɪŋEn lingar=lɪŋar lingarna=lɪŋaɳa ern=Eɳ eln=Eln re=rE st=st sta=sta ste=stE erska=Eʂka
it=ɪt its=ɪts itet=ɪteːt itets=ɪteːts iteten=ɪteːtEn iteter=ɪteːtEr iv=iːv ivt=iːft iva=iːva ism=ɪsm ist=ɪst ister=ɪstEr isten=ɪstEn ska=ska sk=sk skt=skt ske=skE anden=andEn andena=andEna andens=andEns enas=enas ansk=ɑːnsk anskt=ɑːnskt anska=ɑːnska anske=ɑːnskE sson=sɔn son=sɔn vis=viːs värd=væːɖ värt=væːʈ värda=væːɖa um=ɵm us=ɵs an=an ans=ans ania=ɑːnɪa mässig=mɛsɪ(g) mässigt=mɛsɪ(k)t mässiga=mɛsɪga aktig=aktɪ(g) aktigt=aktɪ(k)t aktiga=aktɪga artad=ɑːʈad ien=ɪEn iens=ɪEns ia=ɪa ium=ɪɵm ier=ɪEr
""".split())}
for a in ("ig", "lig", "sam", "bar", "lös", "aktig", "mässig"):       # -lighet, -samheten ...
    for b in ("het", "heten", "heter", "heterna", "hetens", "hets"):
        ENDINGS[a + b] = ENDINGS[a] + ENDINGS[b]
STRESSED = frozenset("ansk anskt anska anske itet itets iteten iteter iv ivt iva ism ist ister isten".split())     # endings that take the stress
HEAVY = frozenset("het heten heter heterna hets lig ligt liga ligen lös löst lösa sam samt samma bar bart bara full fullt fulla dom domen skap skapet skapen mässig mässigt mässiga aktig aktigt aktiga vis son sson".split())
FUNCTION = frozenset("min din sin kan dem vad ett inte mer när än så se ge ta ha du vi ni jag mig dig sig ner hon han den det men var som här där ens nej hej ju ska skall skulle bli blir ser tar ger går får hur för le be må då stå slå sa sade gör nu en un om in av i är sen mor far hot".split())     # no endings on these
NOUNY = "a e n en et er ar or na ns ens ets ers ars ors arna erna orna arnas ernas ornas s t as es ade ad at ats ades ande are aren arens ares te de r ing ingen ingar ings ning ningen ningar ningarna nings ig igt iga lig ligt liga isk iskt iska ska sk skt ske het heten heter hets skap skapet lös löst lösa ern re st sta ste d des".split()
BY_LEN = sorted(ENDINGS, key=len, reverse=True)
COMPOUND = frozenset("""råolja eftermiddag trädgård regnskog landsbygd mjukvara jordbruk jordbävning familjehem djurpark skådespelar självmord sammanhang genomsnitt sydväst tillstånd erfarenhet hängmatta husbonde
medlem omgång omlopp område områden uppgift uppdrag uppsats utbildning utveckling utrustning utställning utrymme utrikes utsikt utslag sjukdom sjukhus sjukvård självkänsla sjuksköterska åtal åtgärd ingång inkomst inlägg innehåll insats
användning användar användnings upplevelse uppfattning uppvärmning utgåva utsläpp avgift avtal avstånd avdelning avbrott bakgrund farkost huvudstad kapplöpning konstnär konstutställning lagstiftning lastbil lagstift läkemedel mjukvara
motorcykel nykomling ordförande ordföranden presskonferens produktions rådgivar tidskrift tätort ursprung ursprungs världskrig ögonblick översättning översvämning övervakning övning sammanhang samhälle samhälls medeltid mästerskap nyår underhållning
framsteg framgång deltagar föräldrar besättning befolkning behandling bearbetning beroende berättelse förlossning förvaltning förkämp försäljning försäkring förslag förbud försvar förening förfarande förhållande förmögenhet förfrågan omröstning inspelning
familjehem nätverk supermarknad skidåkning strömbrytar""".split())
STEMS = frozenset(STEMS.split()) | frozenset("åk hår tår våt våg båt råd tål hål stål vår lås skid krydd".split()) | COMPOUND | frozenset(k for k in AS if len(k) > 3)
STEMS = frozenset(s for s in STEMS if not s.endswith(("are", "arar")) and s not in ("slaget", "offentlig", "handlingar", "utan")) | {"änd", "takt"}
STEMS |= {s[:-1] for s in STEMS if s[-1] in "ae" and len(s) > 4}
# particles and first parts that carry the stress; what may not follow, because the word only looks as if it began with one
FRONT = {f: re.compile(x) if x else None for f, x in (y.split("=") for y in """fort=(e|a|l|$|s$|g) slut=(a|e|b|s$|l) an=(n|d(r|a$|e|l|n)|i|a|o|g[eål]$|gels|t(a|i|e|o|r|y)|s[ij]|k[aeol]|$|k$|s$|kn?a|gol|u|k?ar) av= på= upp= ut=(e|a) inne=(h?[bå]|n|r|s) in=(n|k(l|r)|d|t[er]|f[eo]|n(?!eh|eb|eh|an|e)|s(t|p[ei]|e)|i|v[ao]|gr|gen|ga|gt|get|g|u|k(a|o)|ka|t|os|cl) till= om=(ani|e|o|a|m) över= under= efter=
fram= från= hem= bort= ned= ner=(v|e|a) med=(e[^f]|i|a|v$) mot=(i|o|e[^x]|a) sam=(t|ma|e|o|i|l[ai]|a|u|p) själv= åter= bak=(e|a|t|o) före= ur=(a|i|g|u|n) kring= genom= mellan= ihop= igen= utom= inom= miss=(i|a|t) hög= låg= ny=(a|t|e|s|f|k|l|n) små= stor=(a|e|m|y|t|l?ek$) när=(m[ae]|a|i|$|d|v) fjärr= halv= hel=(a|i|l|g|s|v|h|e|st) själv=
mång= var=(a|i|e|j|u|n|m|g|s$|t$|v$|d?$) där= här=(s|j|d|m) dit=(t) hit=(t) o=(?!be|för|lik|möj|väd|jäm|kän|re[gd]|säk|van|tvi|vän|sked|räk|änd|avs|avb|kla|gil|full|tro|vil|vill|und|fär|sam|rim|rätt|till|öv|vä|kon|skyl|till)""".split() if "=" in y)}
PREFIX = re.compile("(be|för|er|ge|ent)(?=[^aeiouyåäö]*[aeiouyåäö])")
NOT_PREFIX = re.compile("""be(r(?!o[er]|ä|ör|ed)|n|l[gl]|ig|d(ja|jan)|t[ao]|tt|ro$|s$|st$|sk$|t$|ta|tyd$|n|ck)|för(r|e|m$|t|s?$|a?$|sta$|ste$|st$|ä|u|b[iy]$)|er(b|f)?(?<!erb)(?<!erf)|ge(?!m[ea]|n?h|st[aå]|dig|staltn|spräk|vär|not)|ent(?!l|us)""")


def known(s: str) -> str | None:
    """The stem of a form that is known, or None."""
    if s in STEMS or s in AS:
        return s
    for e in NOUNY:
        if s.endswith(e) and s[:-len(e)] in STEMS and len(s) - len(e) > 1:
            return s[:-len(e)]
    return None


def last_part(r: str, end: int) -> bool:
    """Whether r may be the rest of a word whose longest ending has `end` letters."""
    return len(r) > end and r not in ENDINGS and r not in NO_LAST and not NO_REST.match(r) and (r in STEMS or r in AS or len(r) > end + 1)


NO_LAST = frozenset("sen ten nen len njen kanska nsiska vitet vitets iteten tals mans den det dem han hon har var men min din sin mina dina sina som att och till med för från inte ner".split())
NO_REST = re.compile("(er|ier|r|g|t|n|l|ler|ner|ter|ser|ker)(a|as|ar|ade|ades|ad|at|ats|ande|ing(en|ar|s|arna)?|aste?|are|aren|arna|else.*)$|k?lig(a|t|en|het.*)?$|diska?$|met$|nas$|tas$|ras$")


@functools.lru_cache(maxsize=20000)
def cut(w: str) -> tuple[str, ...]:
    """The parts of a word: ("jord", "bruk"), ("ut", "ställning")."""
    if w in AS or w in STEMS and w not in COMPOUND or len(w) < 4:
        return (w,)
    k = known(w)
    if k in COMPOUND:
        k = None
    end = max((len(e) for e in BY_LEN if w.endswith(e) and re.search(f"[{LETTER}]", w[:-len(e)])), default=0)
    if not k or len(k) < 5:
        for f, no in FRONT.items():
            r = w[len(f):]
            if w.startswith(f) and re.match("([bcdfghjklmnpqrstvwxz]{0,3})[aeiouyåäö]", r) and (len(r) > max(1, end) or len(r) > 3 and r in AS) and not (no and no.match(r)):
                return (f,) + cut(r)
    if k:
        return (w,)
    m = PREFIX.match(w)
    if m and not NOT_PREFIX.match(w) and len(w) > len(m[0]) + 1 and w[m.end():] not in ENDINGS:
        return (m[0],) + cut(w[m.end():])
    for k in range(len(w) - 2, 1, -1):                      # the longest known first part with a known rest
        a, r = w[:k], w[k:]
        if a[-1] == "s" and len(a) > 3 and known("s" + r) and first_part(a[:-1]):   # huvud|staden, not huvuds|taden
            continue
        if last_part(r, end) and (known(r) and len(r) > 2 or r[:3] in ("för", "upp") and len(r) > 5) and first_part(a) and not (len(a) < 4 and len(r) < 4):
            return first_part(a) + cut(r)
    for k in range(len(w) - 4, 3, -1):
        a, r = w[:k], w[k:]
        if last_part(r, end) and re.match("[bcdfghjklmnpqrstvwxz]{1,3}[aeiouyåäö].*[bcdfghjklmnpqrstvwxz]", r) and first_part(a) and not re.match("(ning|ling|isk|lig|het|skap|sam|ck|ng|n[dt]|r[dtns]|t?ion|st?|ll|nn|mm|tt|rr|ss|dom|s?ka$|bar|ter|der|ner|ser|ker|ler|tor|na|ta|ra|la)", r):
            return first_part(a) + cut(r)
        if last_part(r, end) and known(r) and len(r) > 4 and re.search("[aeiouyåäö]", a) and r[0] not in "aeiouyåäö" and not re.search("(^|[^aeiouyåäö])[^aeiouyåäö]{4}$", a):
            return cut(a) + cut(r)
    return (w,)


def first_part(a: str) -> tuple[str, ...]:
    """a as a first part of a compound: known, or known with the joining s."""
    if a in ("en", "er", "et", "ar", "st", "sk", "be", "le", "te", "fu", "ge", "de", "det", "den", "har", "är", "att", "som", "han", "hon", "ens", "men"):
        return ()
    if a in FUNCTION or a.endswith("ss"):
        return ()
    if a in STEMS or a in AS or a[-1] in "aeou" and a[:-1] in STEMS and len(a) > 4:
        return (a,)
    if a[-1] == "s" and len(a) > 3:
        b = a[:-1]
        if known(b):
            return (a,)
        c = cut(b) if len(b) > 5 else (b,)
        if len(c) > 1 and all(known(x) or x in FRONT or x in ("för", "be") for x in c):
            return c[:-1] + (c[-1] + "s",)
    return ()


V = "aeiouyåäö"


def stress_of(stem: str, nuc: list[int], ending: str) -> int:
    """Which vowel of the stem is stressed."""
    n = len(nuc)
    if ending in STRESSED or "é" in stem:
        return -1
    if n == 1:
        return 0
    last = stem[nuc[-1]:]
    if last == "er" and re.match("(a|ar|as|ade|ad|at|ats|ades|ande|are|ing|ingen|ingar|ings|ingens|ingarna|aren)$", ending):
        return n - 1                                        # studera, finansiering
    if re.search("nad$|ning$|ling$", stem) or re.search("([bdfgklmnprst])\\1ar$|dag$|dom$", stem):
        return 0
    if last == "ar" and ending[:1] == "i":                  # bulgarien
        return n - 1
    if re.fullmatch("e[lrn]?|ern|el[ns]?|en[s]?|er[s]?|ar", last):
        return max(0, n - 2) if n > 2 or ending in ("isk", "iska") else 0
    if re.search("i(um|a|en|o|us)$", stem) and n > 2:
        return n - 3
    if last == "or" and n > 1 and not ending and not re.search("(dek|maj|ten|ad|kol|br|m)or$", stem):       # skidor, vågor
        return n - 2
    if re.search("[ts]or$|(i|e)?u[ms]$|[iae]s$", stem) and last in ("or", "um", "us", "is", "as", "es", "ium") and ending not in ("er", "erna", "isk"):
        return max(0, n - 2)
    if last in ("o", "u", "a"):
        return n - 2
    return n - 1


def letters(s: str, stressed: int, ending: str) -> str:
    """The sounds of a stem whose vowel number `stressed` has the stress."""
    out: list[str] = []
    i, n, v = 0, len(s), 0
    while i < n:
        c, rest, prev = s[i], s[i:], s[i - 1] if i else ""
        if c == "é":
            out.append("eː"); i += 1; v += 1
            continue
        if c in V:
            if c == "y" and prev and prev in "aeiou":          # disney, bay
                out.append("j") if not (prev == "e" and i + 1 == n and out[-1] != "eː") else out.__setitem__(-1, "ɪ")
                i += 1
                continue
            if rest[:2] in ("oo", "ee") and rest[:4] != "eend":
                out.append("uː" if c == "o" else "eː"); i += 2; v += 1
                continue
            if c == "y" and i == 0 and s[1:2] and s[1] in "aeou":      # yoga
                out.append("j"); i += 1; v += 1
                continue
            run = re.match("[^aeiouyåäö]*", s[i + 1:])[0]
            after = s[i + 1 + len(run):] or (ending if not run or ending[:1] in V + "" else "")
            end = i + 1 + len(run) >= n
            on = v == stressed
            v += 1
            if on and rest[:2] in ("eu", "au") and rest[2:3] != "m":
                out.append("ɛʊ" if c == "e" else "aʊ"); i += 2
                continue
            if rest[:2] == "au" or rest[:2] == "eu" and rest[2:3] != "m":
                out.append("aʊ" if c == "a" else "ɛʊ"); i += 2
                continue
            if rest[:2] == "ou":
                out.append("uː" if on else "ʊ"); i += 2
                continue
            if not on:
                x = WEAKER[c]
                if c == "o":
                    x = "ɔ" if len(run) > 1 or run in ("ng",) else "U"
                if c == "å" and len(run) < 2:              # åsikt, föregående, medgång: å is not weakened
                    x = "oː"
                if c in "eä" and run[:1] == "r" and len(run) > 1 and not (c == "e" and end):
                    x = "æ"
                out.append(x); i += 1
                continue
            short = run in ("x", "ck", "ng", "nk") or len(run) > 1 and not re.fullmatch("r[dnl]|[bdgvptks][rl]|th|ph|[dgkv]n", run) or len(run) > 1 and re.fullmatch("[bdgvptks][rln]", run) and not (after or ending[:1] in V) \
                or run == "gn" or run in ("m", "mt") and end and not ending and len(s) < 5 or run == "n" and end and s.endswith("män") or len(run) > 1 and run[0] == run[1]
            if run in ("sk", "st", "sp", "ks", "kt", "pt", "ts"):
                short = True
            x = (SHORT if short else LONG)[c]
            if c == "o" and not short:
                x = "O" if stressed and not re.search("(ion|or|dom|er|rot|tod)$", s) else "uː"
                if run == "v" or run == "g" and s[-3:] == "log" or run == "n" and re.search("(fon|kon|ton)$", s) and len(s) > 3:
                    x = "oː"
            if c in "eäö" and run[:1] == "r":
                x = {"e": "æ" if short else "eː", "ä": "æ" if short else "æː", "ö": "œ" if short else "œː"}[c]
            out.append(x); i += 1
            continue
        nxt = rest[1:2] or (ending[:1] if i == n - 1 else "")
        front = nxt and nxt in "eiyäö"
        m = re.match("(ssi|ti|si)(?=on)", rest)                 # station, mission: the i only marks the sound
        if m and i:
            out.append("ɧ"); i += m.end()
            continue
        for g, x in GROUPS:
            if rest.startswith(g):
                out.append(x); i += len(g)
                break
        else:
            if i == 0 and rest[:2] in ("gj", "hj", "dj", "lj"):
                out.append("j"); i += 2
            elif i == 0 and rest[:2] == "sk" and rest[2:3] and rest[2] in "eiyäö":
                out.append("ɧ"); i += 2
            elif i == 0 and c == "k" and front and n > 1:
                out.append("ɕ"); i += 1
            elif i == 0 and c == "g" and front and n > 1:
                out.append("j"); i += 1
            elif c == "g" and prev and prev in "lr" and i == n - 1 and (len(s) > 2):
                out.append("j"); i += 1
            elif rest[:2] == "ch":
                out.append("ɧ" if i == 0 else "k"); i += 2
            elif rest[:2] in ("cc", "ce", "ci", "cy", "cä", "cö") or c == "c" and front:
                out.append("ks" if rest[:2] == "cc" and rest[2:3] and rest[2] in "eiy" else "k" if rest[:2] == "cc" else "s"); i += 2 if rest[:2] == "cc" else 1
            elif rest[:2] == "gn" and prev and prev in V:
                out.append("ŋn"); i += 2
            else:
                out.append(ONE.get(c, c)); i += 1
        if i < n and s[i] == s[i - 1] and s[i] not in V:
            i += 1
    return "".join(out)


GROUPS = [("skj", "ɧ"), ("stj", "ɧ"), ("sch", "ɧ"), ("sj", "ɧ"), ("tch", "tɕ"), ("tj", "ɕ"), ("kj", "ɕ"), ("sh", "ɧ"), ("ck", "k"), ("ngr", "ŋr"), ("ngl", "ŋl"), ("ng", "ŋ"), ("nk", "ŋk"),
          ("ph", "f"), ("th", "t"), ("hv", "v"), ("qu", "kv"), ("wh", "v"), ("tz", "ts"), ("zz", "ts")]
ONE = {"c": "k", "q": "k", "w": "v", "x": "ks", "z": "s"}


@functools.lru_cache(maxsize=20000)
def read(p: str) -> str:
    """One part in broad sounds."""
    p = p.translate(FLAT)
    if p[-1:] == "s" and p[-2:] != "ss" and len(p) > 3 and p not in AS and (p[:-1] in STEMS or p[:-1] in AS):
        return join(read(p[:-1]), "s")
    if p in AS:
        return AS[p][1:] if AS[p][0] == "/" else spelled(AS[p])
    if p in STEMS and not re.search("(ar|a|e|ing|ig|het|skap|else)$", p):
        return stem(p, "")
    for e in reversed(BY_LEN):                              # the longest known word
        s = p[:-len(e)]
        if not p.endswith(e) or len(s) < 1 or s in ENGLISH or e[:2] in ("sk", "st") and s[-1] in V or s[-1] == e[0] and e[0] not in V:
            continue
        if s in AS and len(s) > 1 and s not in FUNCTION:
            return join(read(s), ENDINGS[e])
    for e in BY_LEN:
        s = p[:-len(e)]
        if p.endswith(e) and s in STEMS and len(s) > 1 and not (e[:2] in ("sk", "st") and s[-1] in V) and (s[-1] != e[0] or e[0] in V) and not (s.endswith("ar") and e[0] == "e"):
            return join(stem(s, e), ENDINGS[e])
    best = None
    for e in BY_LEN:                                        # an unknown stem: an ending that starts with a vowel, or a clear one
        s = p[:-len(e)]
        if not p.endswith(e) or not re.search("[aeiouyåäöé]", s) or len(s) < 2 or s[-1] == e[0] and e[0] not in V:
            continue
        if e[0] in "aeiou" and s[-1] not in "aeouyåäö" and e not in ("an", "ans", "at", "ad", "us", "um", "et", "ens") or e in ("an", "at", "ad", "et", "ens", "ats") and re.search("[aeiouyåäö].*[^aeiouyåäö]$", s) or len(e) > 3 or e in HEAVY and len(s) > 2 or e in ("het", "lig", "sam", "bar", "dom", "lös", "na") and len(s) > 2 or e == "t" and re.search("(ik|iv|al|il|är|ut|ell|en)$", s) or e in ("et", "en", "er", "ets", "ens", "erna") and s[-1] in "iyåö" or e in ("n", "ns") and re.search("[iyåöu]$|[dvr]i?o$|eo$", s) or e == "s" and re.search("(e[nrt]|a[rn]|or|ing)$", s) and len(s) > 4:
            if e == "s":
                return join(read(s), "s")
            best = (s, e)
            break
    if best and best[1] in HEAVY and len(best[0]) > 2:
        return join(read(best[0]), ENDINGS[best[1]])
    if best:
        return join(stem(best[0], best[1]), ENDINGS[best[1]])
    return stem(p, "")


def spelled(p: str) -> str:
    """A respelled word: two vowel letters = long."""
    out = []
    for m in re.finditer("([aeiouyåäö])\\1|[^aeiouyåäö]+|[aeiouyåäö]", p):
        t = m[0]
        if m[1]:
            out.append(LONG[m[1]])
        elif t in V:
            first = not re.search("[aeiouyåäö]", p[:m.start()])
            out.append(SHORT[t] if first else WEAKER[t])
        else:
            out.append(letters(t, 0, ""))
    s = "".join(out)
    s = re.sub("lɪgt$", "lɪ(k)t", s)
    return re.sub("lɪg$", "lɪ(g)", s)


def stem(s: str, ending: str) -> str:
    """A stem by the letter rules."""
    if s in AS and AS[s][0] == "/":
        return AS[s][1:]
    nuc = [m.start() for m in re.finditer("au|eu(?!m)|ou|oo|ee(?!nd)|(?<![ts])i(?=on)|(?<![aeiou])y|[aeouåäöé]|i(?!on)", s)]
    if not nuc:
        return letters(s, -1, ending)
    return letters(s, stress_of(s, nuc, ending), ending)


def join(a: str, b: str) -> str:
    """A stem and its ending; a doubled consonant is one."""
    if a.endswith("ɪ(g)"):
        a = a[:-3] + ("(k)" if b[0] == "t" else "g" if b[0] in VOWEL else "(g)")
    return a + b if not (a and b and a[-1] == b[0] and a[-1] not in VOWEL) else a + b[1:]


def sounds(s: str) -> list[str]:
    """Broad sounds as a list; "(x)" stays one item."""
    return [m[0] for m in SOUND.finditer(s)]


def melt(parts: list[str]) -> list[str]:
    """Join the parts; r with t, d, n, s, l after it is one sound; g, b, v, d are dull before t and s."""
    q: list[str] = []
    for p in parts:
        x = sounds(p)
        if q and x and q[-1][-1] in VOWEL + "ː" and x[0][0] in VOWEL:
            q.append(".")
        q += x
    out: list[str] = []
    for a in q:
        b = out[-1] if out else ""
        if a in MELT and b == "r":
            out[-1] = MELT[a]
        elif a in MELT and b in ("ʈ", "ʂ", "ɖ", "ɳ", "ɭ") and a != "l" and not (b == "ɖ" and a == "s"):
            out.append(MELT[a])
        elif a in ("t", "s", "k") and b in DULL:
            out[-1] = DULL[b] + "|" + b
            out.append(a)
        elif a == b and a[0] not in VOWEL and a != ".":
            continue
        elif b and b[-1] in VOWEL + "ː" and a[0] in VOWEL:
            out += [".", a]
        else:
            out.append(a)
    return out


DULL = {"g": "k", "b": "p", "v": "f", "d": "t"}
# the ways a sound is said, whatever stands around it
WAYS_OF = {
    "ɔ": ["ɔ", "o", "ʊ"],
    "E": ["ɛ", "ə", "e"], "U": ["ʊ", "ɔ", "u"], "O": ["oː", "uː"], "ɵ": ["ɵ", "ʏ", "ʊ", "u"], "ʉː": ["ʉː", "yː", "ʉ", "y"], "ʊ": ["ʊ", "u", "ɔ"], "ɑː": ["ɑː", "aː", "ɑ", "ɔː"], "a": ["a", "ɑ"], "iː": ["iː", "i"], "ɪ": ["ɪ", "i"],
    "eː": ["eː", "e", "e͡j"], "yː": ["yː", "y"], "ʏ": ["ʏ", "y"], "oː": ["oː", "o"], "uː": ["uː", "u"], "ɛː": ["ɛː", "æː", "ɛ"], "æː": ["æː", "ɛː", "æ"], "æ": ["æ", "ɛ"], "øː": ["øː", "œː", "ø", "œ"], "œː": ["œː", "øː", "œ"], "œ": ["œ", "ø"], "ɛ": ["ɛ", "e"],
    "ɧ": ["ɧ", "ʃ", "x"], "ɕ": ["ɕ", "ʃ"], "ʂ": ["ʂ", "ʃ", "s"], "ʈ": ["ʈ", "t", "r͡t"], "ɖ": ["ɖ", "d", "r͡d"], "ɳ": ["ɳ", "n", "r͡n"], "ɭ": ["ɭ", "l", "r͡l"], "r": ["r", "ɾ", "ʀ"],
}


# short words that are said in more than one way: the ways of each sound, "|" between them
WEAK = {k: [x.split("|") for x in v.split()] for k, v in (y.split("=") for y in """är=eː|ɛː|æː|ɛ (r)|ɾ|ʀ
de=d ɔ|iː|eː|o (m)
dem=d ɔ|ɛ|o m
det=d eː|ɛ|e (t)
en=ɛ|ə|eː|e n
den=d ɛ|ə|e n
av=ɑː|a|ɑ|ɔ (v)
har=h ɑː|a|ɑ|ɔ (r)|ɾ|ʀ
var=v ɑː|a|ɑ|ɔ (r)|ɾ|ʀ
i=iː|ɪ|i
på=p oː|ɔ|o
så=s oː|ɔ|o
och=ɔ|o (k)
med=m ɛ|eː|e (d)
till=t ɪ|ɛ|i|e (l)
för=f œ|øː|œː|ə (r)|ɾ|ʀ
jag=j ɑː|a|ɑ|ɔ (g)
hon=h ʊ|o|ɔ|u n
sade=s ɑː|a|ɑ|ɔ (d) (E)
sig=s ɛj|eː|iː|e
mig=m ɛj|eː|iː|e
dig=d ɛj|eː|iː|e
ett=ɛ|e t
från=f r oː|ɔ|o (n)
kan=k a|ɑ (n)
ska=s k ɑː|a|ɑ|ɔ
att=a|ɑ|ɔ (t)""".splitlines())}


def spell_ways(q: list[str], w: str, before: str, after: str) -> list[str]:
    """Every sound with the ways it is said here, as up to four pronunciations of the whole word."""
    n, slots = len(q), []
    if w in WEAK:
        slots = [["ɛ", "ə"] if s == ["(E)"] else list(s) for s in WEAK[w]]
        if before[-1:] == "r" and slots[0][0] in MELT:
            slots[0] = [slots[0][0], MELT[slots[0][0]]] + (["ʃ"] if slots[0][0] == "s" else [])
    for i, a in enumerate(q if not slots else ()):
        s = list(WAYS_OF.get(a, ())) or a.split("|")
        if i == n - 1 and a == "r" and n > 1:
            s = ["(r)", "ɾ", "ʀ"]
        if i == 0 and a in MELT and before[-1:] == "r":
            s = [a, MELT[a]] + (["ʃ"] if a == "s" else [])
        if a == "n" and i + 1 < n and q[i + 1][0] in "vfpbm":
            s = ["n", "m"]
        slots.append(s)
    k = max(map(len, slots), default=0)
    return ["".join(s[j] if j < len(s) else s[0] for s in slots) for j in range(k)]


ORDINAL = dict(x.split("=") for x in """ett=första en=första två=andra tre=tredje fyra=fjärde fem=femte sex=sjätte sju=sjunde åtta=åttonde nio=nionde tio=tionde elva=elfte tolv=tolfte tretton=trettonde fjorton=fjortonde
femton=femtonde sexton=sextonde sjutton=sjuttonde arton=artonde nitton=nittonde tjugo=tjugonde trettio=trettionde fyrtio=fyrtionde femtio=femtionde sextio=sextionde sjuttio=sjuttionde åttio=åttionde nittio=nittionde hundra=hundrade tusen=tusende""".split())
MONTH = frozenset("januari februari mars april maj juni juli augusti september oktober november december".split())


AFTER_LETTERS = frozenset("s n en et er ar ns ens".split())
UNITS = {"km": "kilometer", "km2": "kvadratkilometer", "m2": "kvadratmeter", "kg": "kilo", "cm": "centimeter", "mm": "millimeter", "m": "meter", "kilometer": "kilometer", "mbit": "megabit", "mb": "megabyte",
         "miles": "miles", "mi": "miles", "l": "liter"}
PER = {"h": "i timmen", "tim": "i timmen", "timme": "i timmen", "t": "i timmen", "s": "i sekunden", "sek": "i sekunden", "min": "i minuten"}
# English sounds in the mouth of a Swede.
ENGLISH_AS = {"ɹ": "r", "l̴": "l", "ɜ˞": "œːr", "ə˞": "Er", "eɪ": "ɛ͡j", "oʊ": "ɔ͡ʊ", "aɪ": "a͡j", "aʊ": "a͡ʊ", "ɔɪ": "ɔ͡j", "tʃ": "tɕ", "dʒ": "dj", "i": "iː", "u": "uː", "w": "v", "z": "s", "ʃ": "ɧ", "ʒ": "ɧ", "θ": "t",
              "ð": "d", "a": "ɑː", "o": "ɔ", "əa": "a", "əo": "ɔ", "əi": "ɪ", "əu": "ɵ", "ə": "E", "ʌ": "ɵ"}


class Swedish(RuleG2P):
    lang = "sv"
    SHORT = {"t.ex": "till exempel", "bl.a": "bland annat", "dvs": "det vill säga", "d.v.s": "det vill säga", "m.m": "med mera", "m.fl": "med flera", "o.s.v": "och så vidare", "ca": "cirka", "st": "stycken", "kr": "kronor", "min": "minuter",
             "sek": "sekunder", "tim": "timmar", "fr.o.m": "från och med", "t.o.m": "till och med", "p.g.a": "på grund av", "pga": "på grund av", "s.k": "så kallade", "f.d": "före detta", "e.kr": "efter kristus", "f.kr": "före kristus",
             "nr": "nummer", "resp": "respektive", "inkl": "inklusive", "exkl": "exklusive", "tel": "telefon", "prof": "professor", "milj": "miljoner", "mdr": "miljarder", "o.d": "och dylikt", "enl": "enligt", "jfr": "jämför", "obs": "observera", "f.v.t": "före vår tideräkning", "fvt": "före vår tideräkning", "osv": "och så vidare", "e.v.t": "efter vår tideräkning", "km/h": "kilometer i timmen", "m/s": "meter per sekund"}
    WORDS = frozenset("st min".split())
    SIGN = {"&": "och", "=": "är", "+": "plus", "¥": "yen"}
    UNIT = {"mi": "miles", "mph": "miles i timmen", "USD": "dollar"}

    def number(self, digits: str) -> list[str] | None:
        if re.fullmatch("1[1-9][0-9][0-9]", digits):        # 1998: nitton hundra nittio åtta
            return super().number(digits[:2]) + ["hundra"] + (super().number(digits[2:]) if digits[2:] != "00" else [])
        return super().number(digits)

    def _tokens(self, text: str) -> list:
        out = []
        for t in super()._tokens(text):
            out.append(t)
            a, b = t[1]
            if len(out) > 1 and text[a - 1:a] == ":" and out[-2][1][1] == a - 1:        # USA:s, 2:a
                p, q = out[-2], text[a:b].lower()
                if q in ("a", "e") and p[2] and p[2][-1] in ORDINAL:
                    out[-2:] = [(text[p[1][0]:b], (p[1][0], b), p[2][:-1] + [ORDINAL[p[2][-1]]])]
                    continue
                if q in ("s", "n", "t", "en", "et", "er", "ar"):
                    out[-2:] = [(text[p[1][0]:b], (p[1][0], b), p[2] + ["-" + q])]
                    continue
            if text[a:b] in ("min", "st") and len(out) > 1 and out[-2][0][-1:].isdigit():           # 5 min
                out[-1] = (t[0], t[1], self.SHORT[text[a:b]].split())
            if text[a:b].lower() in MONTH and len(out) > 1 and re.fullmatch("[0-3]?[0-9]", out[-2][0]) and out[-2][2] and out[-2][2][-1] in ORDINAL:
                p = out[-2]
                out[-2] = (p[0], p[1], p[2][:-1] + [ORDINAL[p[2][-1]]])                  # den 4 juli
            for k in range(min(4, len(out)), 1, -1):                                    # short forms with dots inside: t.ex.
                a = out[-k][1][0]
                if text[a:b].lower() in self.SHORT:
                    out[-k:] = [(text[a:b], (a, b), self.SHORT[text[a:b].lower()].split())]
                    break
        for k, (t, span, ws) in enumerate(out):
            n = names.roman(t)
            if k and n and ws:                                         # Elizabeth II
                n = super().number(str(n))
                out[k] = (t, span, ["den", *n[:-1], ORDINAL[n[-1]]] if n[-1] in ORDINAL else ws)
        out = names.rates(out, text, UNITS, PER, "gånger", {"1/2": "en halv", "1/3": "en tredjedels", "1/4": "en fjärdedels", "1/5": "en femtedels", "2/3": "två tredjedelar", "3/4": "tre fjärdedelar"})
        return names.marked(out, text, lambda w: w in AS or known(w) is not None, AFTER_LETTERS, frozenset())

    @functools.cached_property
    def _lex(self):
        return C.load_lexicon("sv.tsv.gz")[0]

    def _listed(self, s: str) -> str | None:
        """The word list's reading of a word or of the genitive of a listed word."""
        if s in AS:
            return None
        r = self._lex.get(s)
        if not r and len(s) > 4 and s[-1] == "s" and s[:-1] not in AS:
            r = self._lex.get(s[:-1])
            r = r and r + "s"
        return r

    def _parts(self, s: str) -> list[str]:
        """The parts of a word in sounds."""
        r = self._listed(s)
        if r:
            return [r]
        parts = cut(s)
        return [PLAIN[p] if p in PLAIN and k + 1 < len(parts) else self._listed(p) or read(p) for k, p in enumerate(parts)]

    def plain(self, s: str) -> list[str]:
        """The reading of a word on its own, for the build of the word list."""
        return ["".join(melt(self._parts(s)))]

    def say(self, word: str, before: str = "", after: str = "") -> list[str]:
        if word[-1:] == "~":                                # an English name
            return spell_ways(melt([names.said(word[:-1], ENGLISH_AS)]), word, before, after)
        if "=" in word:                                     # letters: "tv=n"
            a, _, e = word.partition("=")
            return spell_ways(melt(["veː" if a == "bmw" and c == "w" else NAMES.get(c) or LONG[c] for c in a] + ([ENDINGS[e]] if e else [])), word, before, after)
        w = word.replace("’", "").replace("'", "")
        if w[:1] == "-" and w[1:] in ENDINGS:               # the ending of USA:s
            return spell_ways(sounds(ENDINGS[w[1:]]), w, before, after)
        q = []
        for h in [w] if w in AS else [h for h in w.split("-") if h]:
            if h not in AS and (h in SPELLED or not re.search(f"[{LETTER}]", h)):
                q += [NAMES.get(c, "") for c in h]
            else:
                q += self._parts(h.replace("ß", "ss").translate(FLAT))
        return spell_ways(melt([x for x in q if x]), w, before, after)


def build() -> Swedish:
    return Swedish()
