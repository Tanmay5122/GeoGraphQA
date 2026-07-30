from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


class QuestionGenerator:

    def __init__(self):

        model_name = "valhalla/t5-base-qg-hl"

        print("Loading Question Generation Model...")

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

    def generate(
        self,
        context,
        answer
    ):

        highlighted = context.replace(
            answer,
            f"<hl> {answer} <hl>",
            1
        )

        source = highlighted + " </s>"

        encoding = self.tokenizer(
            source,
            return_tensors="pt",
            max_length=512,
            truncation=True
        )

        outputs = self.model.generate(
            **encoding,
            max_length=64,
            num_beams=4,
            early_stopping=True
        )

        return self.tokenizer.decode(
            outputs[0],
            skip_special_tokens=True
        )