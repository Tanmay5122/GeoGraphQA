import spacy

nlp = spacy.load("en_core_web_sm")


VALID_ENTITY_TYPES = {
    "PERSON",
    "ORG",
    "GPE",
    "LOC",
    "DATE",
    "EVENT",
    "NORP"
}


class AnswerExtractor:

    def extract(self, context: str, max_answers: int = 3):

        doc = nlp(context)

        answers = []

        seen = set()

        for ent in doc.ents:

            if ent.label_ not in VALID_ENTITY_TYPES:
                continue

            text = ent.text.strip()

            if len(text) < 3:
                continue

            if text in seen:
                continue

            seen.add(text)

            answers.append({
                "text": text,
                "answer_start": ent.start_char,
                "label": ent.label_
            })

            if len(answers) >= max_answers:
                break

        return answers