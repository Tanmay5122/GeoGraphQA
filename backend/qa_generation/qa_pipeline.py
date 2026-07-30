import json
from pathlib import Path

from tqdm import tqdm

from answer_extractor import AnswerExtractor
from question_generator import QuestionGenerator
from squad_builder import SquadBuilder


BASE = Path(__file__).resolve().parents[2]

CORPUS = BASE / "datasets" / "processed" / "corpus.jsonl"

OUTPUT = BASE / "datasets" / "qa"

OUTPUT.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT / "squad_dataset.json"


extractor = AnswerExtractor()

generator = QuestionGenerator()

dataset = []

qa_counter = 1


with open(CORPUS, encoding="utf-8") as f:

    for line in tqdm(f):

        item = json.loads(line)

        context = item["text"]

        answers = extractor.extract(context)

        for ans in answers:

            try:

                question = generator.generate(
                    context,
                    ans["text"]
                )

                dataset.append(

                    SquadBuilder.build(

                        qa_id=f"QA_{qa_counter:07d}",

                        title=item["title"],

                        context=context,

                        question=question,

                        answer=ans["text"],

                        answer_start=ans["answer_start"]

                    )

                )

                qa_counter += 1

            except Exception:

                continue


with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        dataset,
        f,
        indent=2,
        ensure_ascii=False
    )


print(f"\nGenerated {len(dataset)} QA pairs.")