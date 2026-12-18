from pathlib import Path

from nerus import load_nerus


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "raw" / "nerus_lenta.conllu.gz"


def main():
    documents = load_nerus(str(DATA_PATH))

    document = next(documents)
    sentence = document.sents[0]

    print("Document ID:", document.id)
    print("Number of sentences:", len(document.sents))

    print("\nSentence text:")
    print(sentence.text)

    print("\nNER annotations:")
    for token in sentence.tokens:
        print(f"{token.text:<25} {token.tag}")


if __name__ == "__main__":
    main()