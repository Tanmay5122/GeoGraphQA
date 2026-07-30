class SquadBuilder:

    @staticmethod
    def build(
        qa_id,
        title,
        context,
        question,
        answer,
        answer_start
    ):

        return {

            "id": qa_id,

            "title": title,

            "context": context,

            "question": question,

            "answers": {

                "text": [answer],

                "answer_start": [answer_start]

            }

        }