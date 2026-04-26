import json
from analyzer_personality import GeminiPersonalityAnalyzer

FILE_PATH = "data/dilanesalvaje.json"

def main():

    analyzer = GeminiPersonalityAnalyzer()

    result = analyzer.analyze_file(FILE_PATH)

    print("\n🧠 RESULTADO BIG FIVE:\n")
    print(json.dumps(result, indent=4, ensure_ascii=False))

    # guardar resultado
    with open("data/personality.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main()