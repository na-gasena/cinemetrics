import nltk
from nltk.classify import NaiveBayesClassifier
from nltk.corpus import movie_reviews, stopwords
from nltk.corpus.reader.plaintext import PlaintextCorpusReader
import os
import sys
import math
from nltk.probability import FreqDist, ConditionalFreqDist
from nltk.metrics import BigramAssocMeasures
from nltk.collocations import BigramCollocationFinder
import itertools

def download_nltk_data():
    try:
        nltk.data.find('corpora/movie_reviews')
    except LookupError:
        nltk.download('movie_reviews')

    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords')

    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt')

    try:
        nltk.data.find('tokenizers/punkt_tab')
    except LookupError:
        nltk.download('punkt_tab')

def main():
    if len(sys.argv) < 2:
        print("Usage: python 06_2_subtitle_sentiment.py <project_dir>")
        return

    project_dir = sys.argv[1]
    os.chdir(project_dir)

    file = "subtitles.txt"
    if not os.path.exists(file):
        print("subtitles.txt not found")
        return

    download_nltk_data()

    corpus = PlaintextCorpusReader(os.getcwd(), file)

    # Train classifier
    # This is heavy.
    negids = movie_reviews.fileids('neg')
    posids = movie_reviews.fileids('pos')

    # Using simple word features for speed and robustnes
    def word_feats(words):
        return dict([(word, True) for word in words])

    negfeats = [(word_feats(movie_reviews.words(fileids=[f])), 'neg') for f in negids]
    posfeats = [(word_feats(movie_reviews.words(fileids=[f])), 'pos') for f in posids]

    trainfeats = negfeats + posfeats
    classifier = NaiveBayesClassifier.train(trainfeats)

    p = 0
    n = 0
    x = 0

    for s in corpus.sents():
        prob = classifier.prob_classify(word_feats(s))

        if prob.prob("pos") > 0.65:
            p += 1
        elif prob.prob("neg") > 0.65:
            n += 1
        else:
            x += 1

    print(f"pos: {p} -- neg: {n} -- ignored: {x}")

    ratio = 1.0
    if n > 0 and p > 0:
        if n > p:
            ratio = n/float(p)
            angle = math.degrees(math.atan(0.5 * ratio))
            print(f"1 : {ratio:.2f}")
            print(f"{angle:.2f}° (falling)")
        else:
            ratio = p/float(n)
            angle = math.degrees(math.atan(0.5 * ratio))
            print(f"{ratio:.2f} : 1")
            print(f"-{angle:.2f}° (rising)")

if __name__ == "__main__":
    main()
