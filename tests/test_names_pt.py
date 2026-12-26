"""Brazilian Portuguese names and foreign words that the word list does not have or misreads."""
import pytest

from pronunciada.text import pt


@pytest.fixture(scope="module")
def said():
    g = pt.build()
    return lambda text: "".join(p.ipa for p in g(text).phones)


@pytest.mark.parametrize("text,want", [
    ("York", "jɔrki"), ("show", "ʃow"), ("site", "sajtʃi"), ("shopping", "ʃɔpin"), ("Facebook", "fejsbuki"),
    ("Scott", "iskɔtʃi"), ("Wellington", "wɛlinton"), ("Anderson", "anderson"), ("Hollywood", "ʁɔliwudʒi"),
    ("Isabella", "izabɛla"), ("Rafael", "ɾafaɛl"), ("Kelly", "kɛli"), ("pizza", "pitsa"), ("Yuri", "juɾi"),
    ("marketing", "marketʃin"), ("internet", "internɛtʃi")])
def test_names_and_foreign_words(said, text, want):
    assert said(text) == want


@pytest.mark.parametrize("text,want", [
    ("convexo", "konvɛkso"), ("reexaminar", "ɾeezaminar"), ("indexar", "indeksar"), ("próximo", "pɾɔsimo"), ("táxi", "taksi"),
    ("caixa", "kajʃa"), ("azul", "azul"), ("leite", "lejtʃi"), ("parede", "paɾedʒi"), ("ignora", "ignɔɾa"),
    ("professora", "pɾofesoɾa")])
def test_native_words(said, text, want):
    assert said(text) == want


def test_the_table_is_read_as_written():
    g = pt.build()
    for word, raw in g.names.items():
        if word not in g.own:
            assert g._cache(word)[0][0] == tuple(g.rewrite(raw.split("\t")[0].split(" "), word)), word
