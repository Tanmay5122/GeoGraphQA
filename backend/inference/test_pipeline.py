from retrieval.retriever import Retriever
from inference.qa_model import QAModel
from inference.pipeline import GeoGraphQA


retriever = Retriever()

qa_model = QAModel(
    "models/geographqa-bert"
)

bot = GeoGraphQA(
    retriever,
    qa_model
)


while True:

    question = input("\nQuestion: ")

    if question.lower() == "exit":
        break

    answers = bot.ask(question)

    best = answers[0]

    print("\nAnswer :", best["answer"])
    print("Article:", best["title"])
    print("Score  :", round(best["final_score"], 4))