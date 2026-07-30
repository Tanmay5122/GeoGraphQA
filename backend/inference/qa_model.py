from transformers import AutoTokenizer, AutoModelForQuestionAnswering
import torch


class QAModel:

    def __init__(self, model_path):

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.tokenizer = AutoTokenizer.from_pretrained(model_path)

        self.model = AutoModelForQuestionAnswering.from_pretrained(model_path)

        self.model.to(self.device)
        self.model.eval()

    @torch.no_grad()
    def predict(self, question, context):

        inputs = self.tokenizer(
            question,
            context,
            truncation=True,
            max_length=512,
            return_tensors="pt",
        )

        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        outputs = self.model(**inputs)

        start = torch.argmax(outputs.start_logits)
        end = torch.argmax(outputs.end_logits)

        if end < start:
            end = start

        answer = self.tokenizer.decode(
            inputs["input_ids"][0][start:end + 1],
            skip_special_tokens=True,
        ).strip()

        start_prob = torch.softmax(outputs.start_logits, dim=-1)[0][start]
        end_prob = torch.softmax(outputs.end_logits, dim=-1)[0][end]

        confidence = float((start_prob * end_prob).cpu())

        return answer, confidence