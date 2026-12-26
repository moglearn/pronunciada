"""English words and names in German text: which spellings are English, and the sounds Germans give them."""
from __future__ import annotations

import re

from . import _eu_common as C

SPELLING = re.compile(
    r"(?<![cs])sh|(?:^|[^n])ical$|^wh|^wr|^mac?c|^mc|igh|ough|augh|ould|tch|dge|[ae]w(?:$|[^aeiouäöü])|ow[nles]|ction|tional|[^aeiou]oo[^aeiou]"
    r"|(?<!s)(?<!h)(?<!m)(?<!t)(?<!l)ee[^rhuv]|ea(?:[dkmnprtv]|l(?!e)|ch|s[eot])|[b-df-hj-np-tv-z]y$|[aeo]ys?$|(?:a|u|i)ck(?:s|y|et|ie)?$|[^n]ment$|ness$|ful$|less$|ship$"
    r"|ings?$|[^s]son$|[^aeo]tons?$|ford$|fields?$|[ng]ham$|shire$|worth$|wood$|wick$|borough|bury$|ville$|[lm]an$|men$|stle$|(?:tt|dd|bb|gg|pp|mp)le$|([bdfglmnprst])\1ie$|ckie$"
    r"|(?:[aionru]|oi)ces?$|(?:ake|ave|ate|ife|ive|ite|ime|ire|ome|ore|ove|oke)s?$|ou(?:nd|nt|se$|th|rt)|oa[drstkln]|^(?:sc[aho]|kn[aioe]w?)")
# not English though the letters fit: German place and family names, Slavic -ow
NOT = re.compile(r"[äöüß]|sch|haar|haus$|^chans|ring$|andre|see|heim|stein|berg|burg|bach|dorf|meer|^(?:be|ge|ver)[^aeiou].*(?:t|en)$|mann|eau|ae|oe|ue")

# English words and first names whose letters could be German
WORDS = frozenset("""aaron abbey abigail about academy action actors adam adams adventure advisory aerials affairs african again against age agricultural aid aids air
airbus aircraft airline airlines airplay airport airways akin alan albert alec alex alexander alfred alice alison all allan allen allied allister
alvin amanda amazing american ames among amy anaheim anchorage anderson andrew andrews andy angela animal ann anne another antarctic anthony antlers
applied arch architects are armstrong army arrow arsenal aspen associated association at athletic athletics atlantic atomic auburn austin australian
avalanche avengers avenue aviation award away baby back bailey baker baltic band bank banking barnes barrier barry barrymore baseball basketball bates
battle battles bay be beach beagle bears beastie beat beatles beckett bedfordshire bee bell below ben bennett benny benson bernie berry best
bestseller betty big biggest bill billy birch bird birds birkenhead black blair blake blanchard blood blue bluegrass blues blues-rock boat bob bobby
body bolton bone book books booth boston bowie bowles boy boyd boyle boys brad bradley brandon breakdance breakfast brethren brian bridge bridges
bristol british broadway broken broncos brooke brooks brother brothers brown browning bruce bruins brunswick bryan bryant buchanan buckingham buckley
buffalo builders bull bulls burke burnham burns burton bus business butler by byrd byrne byron caldwell caleb calvin cambridge came camel cameron
campbell can canadian canonical canterbury capital capitals capitol captain car cardiff cardinals cards career carey carlisle carnegie carnival carol
caroline carpenter carroll cars carson carter cary cascades case castle cat cathedral catherine catholic cats cecil celtic center central centre
century chad chain chairman chambers champions championship championships chandler channel chapel chaplin chapman chapter charity charles charleston
charlie chart charts chase chat check chelsea chemical chester chevrolet chichester child children children's chip choir chris christie christmas
christopher christy chrysler chuck church churchill cincinnati cindy cinema circuit city civic civil claire clapton clare clark clarke class clay
clayton clement cleveland click cliff clifford clint clinton club clyde coach coast code cold cole coleman colin coliseum collection collective
college collins colonel coltrane come comedy comic command commander commentary commerce commercial commission commissioner committee common commons
commonwealth communication communications communities community company competition complete complex computer conan concept concert concord concrete
conference connect connection connie conquest construction contact contemporary content contest continental contract control convenience cook cool
coolidge cooper cooperation copy coral core corner cornwall corporate corporation cosmopolitan cotton could council country county couple courage
course coventry cover cowboy cowboys cox craig crane crash craven crawford creation creative credit creek crew crime crimson crisis critical critics
cromwell crosby cross crowley crown cruise cry crystal cult cultural culture cumberland cunningham cup cure curtis custom cycle daily dale dales
dallas dan dance dancing daniel danielle danny dark dartmouth data dave davenport david davies davis dawson day days dead deal dean death debbie
delaware democratic dennis denver department derby derek derrick desert design detective development devils devon devonshire diamond diana diane dick
dickens dickinson digital direct director directors disney district dive dixon doctor dodge dog dogs dolby dolphins don donald donna doris dorothy
dorset dot double douglas dover down downtown doyle drain drake dramatic dream dreams drive drop drum drummer drums dub dublin duck ducks duff duke
duncan dunn durham dustin dwight dylan dynamics eagles earl earth east eastern eastwood easy eclipse economic economist ed eddie edinburgh edison
education edward edwards edwin electric electronic electronics elementary eliot eliza elizabeth ellen elliot elliott ellis elm elton elvis emerson
emily emma energy engine engineer engineers english enterprise entertainment eric erica ernest essex estate ethel eugene european evan evans evelyn
evening event events ever everton excellence exchange executive explorer express extra eye eyes face facility fairchild falcons fame family fate
father faye feature federal federation feel fever fiction fiddle field fields fighters fighting film finance financial finch find fine fiona fire
firefox first firth fish fisher fitzgerald five flag flags flash flat fleming fletcher flight floor florence flow floyd flying flynn folk football for
force ford foreign forest forever foster foundation four fox framework frameworks frances francis frank frankie franklin fraser fred freddie frederick
free freedom freeman french friday friend friends from fruit fuller fun future gail gallagher gallery game games gang gap garden gardens gardner
garland garrett gary gates gathering general geoff geoffrey george gerald german get ghost giants gibson gilbert giles gilmore girl girls give gladys
glasgow glen glenn global glory gloucester gloucestershire go godwin gold golden golf good goodman google gordon gore gospel gothic governance
government grace graham grant gray great greatest green greenwich greg gregory grey griffin griffith groove group guard guards guest guild guildford
guinness guitar guitars gun gunners guns guy hale haley hall hamilton hammer hammond hampshire hampton hancock hand hands happy harbor harbour hard
hardcore hardware harlem harmony harold harper harris harrison harry hart hartford harvard harvey hastings hatfield haven hawking hawkins hawthorne
hayes he head health heart hearts heath heather heaven heavy helen hell hemingway henderson hendrix henry hepburn her herbert here heritage hero
heroes higgins high hill hillman hills his historic historical history hit hitchcock hits hockey hole hollywood holmes holy home honey honor hood
hooker hooper hoover hope hopkins horse horton hot house houston how howard howe howell howitt hubbard huck hudson hugh hughes hume hundred hunt
hunter hunters huntington hyde hyland hyundai ian identity if image images impact independence independent indian industrial industries infantry inn
input inside institute intel international into ipswich irish iron irvine irving is isaac island islands isle isles it ithaca its ivan jack jackie
jackson jacksons jacobs jake james jamie jane janet jared jason jay jazz jeff jefferson jenkins jennifer jennings jenny jeremy jerry jess jesse
jessica jessie jill jim jimmy joan joe joey john johnny johnson johnston joint jones jordan josh joshua joyce judd judge judy julia jump junction june
jungle jury just justice justin kane kate katherine kathleen kathy katie keaton keep keith keller kelly ken kendall kennedy kenneth kenny kensington
kent kerr kevin key keys kick kid kids kill killer kim king kingdom kings kingston kirk kiss knight knights know knox knuckles kyle lab laboratory
ladies lady lake lakers lakes lamb lancashire lancaster land lanes langley language larry last latin lauderdale laura laurel lauren laurence law
lawrence leader leading leafs league leagues leah learning leave lee leeds left legal legend legends leicester leigh leisure lennon lennox leonard
leroy leslie let letter letters level lewis lexington liberty library lieutenant life lifestyle light lighthouse limited lincoln linda lindsay line
linebacker liner lines lion lionel lions lisa list little live liverpool living livingston livingstone lloyd local locke lockheed logan lone lonely
long lord lost lou loud louis louise love lovecraft low lowell lucky lucy luke lynch lynn lynne macdonald machine mackenzie made madison magazine
maggie magic mail main maine maitland major make makers malcolm man management manhattan manufacturing map maple marcus margaret marie marilyn marine
mark market marlowe marshall marvel marvin mary maryland mason mass massachusetts master masters match mathematical mathew matthew maurice maury
maxwell mccartney me mean medal medical medicine melissa melodic melrose memphis men mercer merchandising merchant mercury meredith message metal
metcalfe miami michael michelle mick mickey microsoft middleware mike mildred mile miles military mill millar miller mills milton milwaukee mind mine
mini minneapolis miracle mirror miss mister mitch mitchell mix mixed mock model modern molly monday money monkey monroe monster montana montgomery
moon moonlight moore more morgan morning morris morrison morton most mother motion motorola motors motown mountain mountainbike mountains mouse mouth
move movement movie municipal murphy murphys murray museum music must my myers myrtle mystery name names nancy nash nashville nathan national native
natural nature naval navy ned neil nelson network nevada never neville new newman newport news newton next nicholas nichols nicholson nick nicks
nicole nigel night nine nixon no noise nokia norfolk norma norman norris north northampton northern northumberland northwest norwich nose not nothing
nottingham now nuclear number oakland oakville obrien ocean off office officer offline oil old oldfield oliver olympic on one online only open or
oracle orchestra ordinary organization original orlando ounce our out outfielder outlaw outlaws outside over owen owens oxford pacers pacific packers
page pain paint palace palmer pamela panel paper parade paradise parish park parker parkway parsons part parts party pass pat path patricia patrick
patriots patrol patterson paul paula payne peace peak pearl pearson peerage peggy penguins penn people pepper's pepsi percival percy performance
perkins perry pete peter phil philharmonic philip philips phillip phillips philosophy phoenix physical pick picture pictures piece pierce pilot pine
pink pioneer pipe pipeline pipelines pit pitt pittsburgh place placid plains plan planet plastic plate play player players playing playoff playoffs
plaza pleasant please plymouth pocket poe point poland police political polling polytechnic pool pop port porter portland portsmouth possession post
potter powell power precision predators premium preserve president presley press preston price pride priestley prime prince princess princeton print
prison private prize producer professional professionals program progression project promise proof protocol proud providence psychology pub public
publishing pump punt purcell purchase pure purple push putnam quality queen queens quentin quest question quick quiet quincy race rachel racing
raiders rail railroad railway railways rain rainbow raise raleigh ralph rambler randall randy ranger rangers ransom rap rapids rate ray raymond reach
reading ready reagan real reason rebecca rebel record recording records red reds redstone reebok reed reeves reggie reginald regular reid relations
release religion remake remakes remember report republic republican research reserve return review revolution rex reynolds rhodes rhythm rice rich
richard richards richardson richmond rick ricky ride riders rides ridge right rights riley ring rise rising river riverside road roadmap rob robbie
robbins robert roberts robertson robin robins robinson rochester rock roderick rodney roger rogers roll rolling roman ron ronald ronnie roof room
rooms roosevelt root rose ross rotary rough round route rovers rowan rowe rowing roy royal rubber rule run runaways runner runners running rural rush
russell russells ruth rutherford rutland ryan ryanair ryder safe safety said sailor sailors saint saints sale sales salford salisbury sally salt sam
samantha same sand sanders sandy sarah saturday savage save say scene school schools science sciences scientific scott scottish screen script sea seal
seaman sean search season seat seattle second secondary secret secretary section security see seed self sell send senior sergeant series service
services session set seven sex shadow shakespeare shakespeares shane shape share shark sharon sharp shaw she she's sheffield sheila shell shelley
shepherd sheridan sheriff sherman ship shipyard shirley shootout shop shopping shore short shot should shoulder show shut sick side sidney sign
silence silent silver silverstone simmons simon simple simpson simpsons sin sinatra sinclair sing single sir sister sisters site six skin sky skyline
slam slaughter slave sleep sloan sloane slow small smart smile smith smiths smithsonian smoke smooth smyth snow so soccer social society soft software
soldier solid somerset something song songs sonic sorry soul sound sounds sour source south southampton southern space speak speaker spears special
speed speedway spell spencer spider spike spin spirit spirituals split spock sport sporting sports spot spring springfield springs spurs square stage
stand standard stanford stanley star stars start starting startup state states station statistical steal steam steel steelers step stephen stephens
steve steven stevens stevenson stevie stewart stick still stock stokes stone stoner stones stoney stop stories storm story storyline straight strange
stranger stream street strength strike string strip strong stuart stubbs student studies studio studios study style styling sue suffolk sugar suicide
suit sullivan summer summit sun sunday sunderland sunrise sunset super superman supply supreme sure surface surprise surrey survival susan sussex
sutherland swan swansea sweet swift swimming swing swiss switch sword symphony system table tail take talbot tale talking tampa tank tap target task
tax taylor teach teacher teaching team tear technical technologies technology ted teddy teen teenager telecom temple temptation ten tennessee tennis
tennyson terrell terror terry than thanks that thatcher theater theatre their them then theodore theory there they thing things think third this
thomas thompson thomson thornton thorpe thought thousand thrash thrashers three thriller throne through thunder ticket tide tie tiffany tiger tigers
tight tim time times timing timothy tina title to today todd together tom tommy tomorrow tonight tony tool top touch tough tour tower town townsend
township track tracks tracy trade tradition trail trails train transfer travel travis treasure tree trek trevor trial tribe trick trip triple trophy
trouble troy truck true truman trust tube tulsa tunnel turn turner twain twilight twin twins twist twitter two tyler tyne ugly ultimate uncle under
underground unified union unit united unity universal universe university unknown up update upon uptown urban use valentine valley value van vanguard
vanity vaughan velvet venture vermont vernon very victor victory video view village villages vince vincent vineyard virgin virginia virtual vision
visit visual vivian vocal voice volume voyage wagner wait wake wales walk walker walking wall wallace walsh walter wanderers want wanted war warm
warner warning warren warrior warriors wars warwickshire was washington waste watch water waters watson watts wave way wayne we wealth wear weather
weaver web webb webster wedding week weekend weight welcome wellington wells wendy wesley wesleyan west western westminster what wheel wheeler when
where whisper white whitman whitney who who's why wicket wide wife wilbur wild wildcats wilde wilderness wildlife wilkes wilkinson will willard
william williams williamson willie willis wilmington wilson wilsons wimbledon win winchester wind window windsor wine wing wings winner winston winter
wire wisdom wise wish witch with without wolf woman women wonder wood woods worcester word words work working works world world's would wright writers
writing wrong wyoming yahoo yale yankees yard yates year years yellow yes yesterday yorkshire you young your youth zero zoe zone
""".split())

ONE = {"æ": "ɛ", "ʌ": "a", "ɑ": "ɔ", "ɔ": "ɔ", "oʊ": "oː", "eɪ": "eː", "i": "iː", "u": "uː", "ɹ": "ʁ", "l̴": "l", "w": "v",
       "θ": "s", "ð": "z", "ɾ": "t", "ɫ": "l"}
FINAL = {"b": "p", "d": "t", "g": "k", "z": "s", "v": "f", "dʒ": "tʃ"}
R_END = {"ɑ": "aːɐ", "ɔ": "ɔ ʁ", "ɛ": "ɛːɐ", "ɪ": "iːɐ", "i": "iːɐ", "ʊ": "uːɐ", "u": "uːɐ", "oʊ": "ɔ ʁ"}


def is_english(w: str) -> bool:
    return w in WORDS or SPELLING.search(w) is not None and NOT.search(w) is None


def said(prons: list[str], word: str) -> list[list[str]]:
    """German readings of an English one; the second has the English diphthongs (Mail) or a full o in -ton, -son."""
    ph = [C.parse_phone(x) for x in prons]
    n = len(ph)
    out: list[str] = []
    end = n
    while end and not C.is_nucleus_ipa(ph[end - 1][0]):
        end -= 1
    i = 0
    while i < n:
        ipa, st = ph[i]
        d = "" if st is None else str(st)
        nxt = ph[i + 1][0] if i + 1 < n else ""
        if nxt == "ɹ" and ipa in R_END:
            before_vowel = i + 2 < n and C.is_nucleus_ipa(ph[i + 2][0])
            a = {"ɛ": "ɛː", "ɑ": "a", "ɪ": "iː", "i": "iː", "ʊ": "uː", "u": "uː", "ɔ": "oː", "oʊ": "oː"}[ipa] + " ʁ" if before_vowel else R_END[ipa]
            a = a.split()
            out += [a[0] + d] + a[1:]
            i += 2
            continue
        if ipa == "ə" and nxt == "t" and i + 3 == n and word.endswith("ity"):          # City, University
            out.append("ɪ")
        elif ipa == "ə":
            out.append(("a" if d == "1" or i == n - 1 else "ə") + d)
        elif ipa in ("ɜ˞", "ə˞"):
            v = ("ə" if d in ("", "0") else "œ") if i + 1 < n and C.is_nucleus_ipa(nxt) else "ɐ" if d in ("", "0") else "œːɐ"
            out += [v + d] + ["ʁ"] * (v in ("ə", "œ"))
        elif C.is_nucleus_ipa(ipa):
            v = ONE.get(ipa, ipa)
            if ipa == "i" and d not in ("1", "2"):
                v = "i"
            out.append(v + d)
        else:
            v = ONE.get(ipa, ipa)
            out.append(FINAL.get(v, v) if i >= end else v)
        i += 1
    two = [x.replace("eː", "ɛɪ") if C.parse_phone(p)[0] == "eɪ" else x for x, p in zip(out, prons)] if len(out) == n else list(out)
    if re.search(r"[ts]ons?$", word) and "ə" in two[-3:]:
        two[len(two) - 1 - two[::-1].index("ə")] = "ɔ"
    return [out] if two == out else [out, two]
