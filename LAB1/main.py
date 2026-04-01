import os
import re
from collections import OrderedDict

from nltk.tokenize import word_tokenize
from nltk import pos_tag
from nltk.stem import WordNetLemmatizer
from nltk.corpus import wordnet

from striprtf.striprtf import rtf_to_text
import json


def load_irregular_verbs(path="irregular_verbs.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_text(path: str) -> str:
    _, ext = os.path.splitext(path.lower())
    if ext == ".txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    if ext == ".rtf":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return rtf_to_text(f.read())
    raise ValueError("Поддерживаются только TXT и RTF")


def treebank_to_wordnet(tag):
    if tag.startswith("V"):
        return wordnet.VERB
    if tag.startswith("N"):
        return wordnet.NOUN
    if tag.startswith("J"):
        return wordnet.ADJ
    if tag.startswith("R"):
        return wordnet.ADV
    return wordnet.NOUN


def normalize_pos(tag):
    if tag.startswith("V"):
        return "verb"
    if tag.startswith("N"):
        return "noun"
    if tag.startswith("J"):
        return "adjective"
    if tag.startswith("R"):
        return "adverb"
    return "other"


# морфология

def get_stem(word: str, pos: str) -> str:
    if pos == "verb":
        for suf in ["ing", "ed", "s"]:
            if word.endswith(suf) and len(word) > len(suf) + 1:
                return word[:-len(suf)]
        return word
    if pos == "noun":
        if word.endswith("s") and len(word) > 2:
            return word[:-1]
        return word
    return word


def build_endings(pos: str):
    if pos == "verb":
        return {"present": "", "3sg": "s", "past": "ed", "gerund": "ing"}
    if pos == "noun":
        return {"singular": "", "plural": "s"}
    if pos == "adjective":
        return {"base": "", "comparative": "er", "superlative": "est"}
    if pos == "adverb":
        return {"base": "", "comparative": "more", "superlative": "most"}
    return {}


def generate_form(lexeme, form):
    if lexeme.get("irregular"):
        if form not in lexeme["forms"]:
            raise ValueError("Форма не поддерживается")
        return lexeme["forms"][form]

    if form not in lexeme["endings"]:
        raise ValueError("Форма не поддерживается")

    return lexeme["stem"] + lexeme["endings"][form]


# построение словаря

def build_dictionary(text: str) -> OrderedDict:
    lemmatizer = WordNetLemmatizer()
    tokens = word_tokenize(text.lower())
    tagged = pos_tag(tokens)

    lexemes = {}

    for word, tag in tagged:
        if not re.fullmatch(r"[a-z]+", word):
            continue

        wn_pos = treebank_to_wordnet(tag)
        lemma = lemmatizer.lemmatize(word, wn_pos)
        pos = normalize_pos(tag)

        # включаем все основные части речи
        if pos not in {"noun", "verb", "adjective", "adverb"}:
            continue

        if lemma not in lexemes:
            stem = get_stem(lemma, pos)
            lexemes[lemma] = {
                "lemma": lemma,
                "stem": stem,
                "pos": pos,
                "endings": build_endings(pos)
            }

    return OrderedDict(sorted(lexemes.items()))


def add_irregular_verbs(dictionary, irregulars):
    for lemma, data in irregulars.items():
        dictionary[lemma] = {
            "lemma": lemma,
            "stem": None,
            "pos": "verb",
            "irregular": True,
            "forms": data["forms"]
        }


# сохранение словаря
def save_dictionary_json(dictionary: OrderedDict, path: str):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dictionary, f, ensure_ascii=False, indent=2)

# загрузка словаря
def load_dictionary_json(path: str) -> OrderedDict:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # преобразуем обратно в OrderedDict
    return OrderedDict(sorted(data.items()))