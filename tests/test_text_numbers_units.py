"""Numbers, units, money, Roman numerals and capitals as people read them out."""
import pytest

from pronunciada.text import get_g2p


def said(lang, text):
    r = get_g2p(lang)(text)
    r.validate()
    return {w.text.rstrip("."): "".join(p.ipa for p in r.phones[w.phones[0]:w.phones[1]]) for w in r.words}


@pytest.mark.parametrize("lang, text, same", [
    ("es", "10.000", "10 000"), ("es", "10.000", "10,000"), ("es", "1.234,5", "1 234,5"),
    ("fr", "11\u2009000", "11 000"), ("de", "11\u2009000", "11.000"), ("en", "10 000", "10,000"),
    ("en", "10\u202f500", "10,500"),
])
def test_ways_to_write_the_same_number(lang, text, same):
    assert list(said(lang, text).values()) == list(said(lang, same).values())


def test_numbers_that_stay_apart():
    assert said("en", "On May 12 300 people came.")["300"] == "θɹihəndɹəd"
    assert said("fr", "En 1990 300 personnes.")["300"].startswith("tʁwa")
    assert said("de", "0.125")["0.125"].startswith("n")               # null Komma ..., not 125
    assert said("es", "Vale 3.5 y 3,14.")["3.5"] == "trespuntosinko"


@pytest.mark.parametrize("lang, text, word, sounds", [
    ("en", "It costs $5.50.", "5.50", "faɪvdɑlɜ˞zəndfɪftisɛnts"),
    ("en", "It costs £1.", "1", "wənpaʊnd"),
    ("en", "It costs US$2 million now.", "million", "mɪl̴jəndɑlɜ˞z"),
    ("en", "He ran 100m today.", "m", "mitɜ˞z"),
    ("en", "He ran 1 km today.", "km", "kəlɑmətɜ˞"),
    ("en", "It opens at 5 p.m. today.", "p.m", "piɛm"),
    ("en", "I am 10 years old.", "am", "æm"),
    ("en", "St Peter came.", "St", "seɪnt"),
    ("en", "She met Dr Smith.", "Dr", "dɑktɜ˞"),
    ("en", "He lives on Main St.", "St", "stɹit"),
    ("en", "Henry VIII died.", "VIII", "ðəeɪtθ"),
    ("en", "I met Malcolm X.", "X", "ɛks"),
    ("en", "COVID is over.", "COVID", "koʊvɪd"),
    ("es", "Cuesta $2300 millones.", "millones", "miʎonesdedolares"),
    ("es", "Cuesta $5 mil.", "mil", "mildolares"),
    ("es", "En los EE. UU. y en Perú.", "EE", "estados"),
    ("es", "Luis XIV de Francia.", "XIV", "katorse"),
    ("es", "La 1ª vez.", "1ª", "primera"),
    ("es", "La ONU.", "ONU", "onu"),
    ("fr", "Louis XIV est mort.", "XIV", "katɔʁz"),
    ("fr", "Une surface de 50 km².", "km²", "kilɔmɛtʁkaʁe"),
    ("fr", "Ils viennent.", "viennent", "vjɛn"),
    ("fr", "Le coeur.", "coeur", "kœʁ"),
    ("fr", "Un Samsung.", "Samsung", "samsyiŋ"),
    ("de", "Wie geht's?", "geht's", "geːts"),
    ("it", "Lui negoziò.", "negoziò", "negotsjo"),
    ("de", "Am 3. Oktober.", "3", "dʀɪtən"),
    ("de", "Der 3. Oktober.", "3", "dʀɪteː"),
    ("de", "Es waren 3. Oktober ist kalt.", "Oktober", "ɔktoːbəʀ"),
    ("it", "La famiglia Rossi.", "famiglia", "famiʎa"),
    ("it", "La NASA.", "NASA", "naza"),
    ("pt", "Custa R$ 50.", "50", "sinkwentaɾeajs"),
    ("pt", "O próximo táxi.", "próximo", "pɾɔsimo"),
    ("pt", "O próximo táxi.", "táxi", "taksi"),
    ("pt", "Uma caixa de luxo.", "caixa", "kajʃa"),
    ("pt", "A coxinha.", "coxinha", "koʃiɲa"),
    ("pt", "Lembre-se disso.", "Lembre-se", "lembɾisi"),
    ("pt", "Um ex-aluno.", "ex-aluno", "esaluno"),
])
def test_read_as_people_say_it(lang, text, word, sounds):
    assert said(lang, text)[word] == sounds
