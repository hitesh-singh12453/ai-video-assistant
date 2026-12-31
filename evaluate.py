import json
from core.rag_engine import load_rag_chain
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import Literal
from core.vector_store import load_vector_store,get_retriever
import os

from dotenv import load_dotenv

load_dotenv()

model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite" , google_api_key = os.getenv("GOOGLE_API_KEY") ,temperature=0)

class EvaluationResult(BaseModel):
    score: float = Field(ge=0, le=1)
    verdict: Literal["pass", "partial", "fail"]
    reason: str



# Load evaluation dataset
with open("eval_dataset.json", "r", encoding="utf-8") as f:
    eval_dataset = json.load(f)

# Load existing RAG chain
rag_chain = load_rag_chain()

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an impartial LLM Judge.
        Evaluate the generated answer based on correctness and completeness.
        Do not penalize answers for different wording if they convey the same meaning.
        Evaluate only information relevant to the question.
        Use following criteria to assign scores 
        Score	            Verdict	            Meaning
        1.0	                   pass	         Correct and sufficiently complete
        0.5	                   partial       Partially correct or missing important details
        0.0	                   fail	         Incorrect, irrelevant or unsupported
        """
        
    ),
    (
        "human",
        """
        Question: {question}

        Generated Answer: {generated_answer}

        Expected Answer: {expected_answer}
        """
    )
])


judge = model.with_structured_output(EvaluationResult)

chain = prompt | judge

total_score = 0

for item in eval_dataset:
    question = item["question"]
    expected_answer = item["expected_answer"]

    generated_answer = rag_chain.invoke(question)

    print("\n" + "=" * 60)
    print("Question:", question)
    print("-" * 60)
    print("Generated Answer:", generated_answer)
    print("-" * 60)
    print("Expected Answer:", expected_answer)

    result = chain.invoke({
    "question" : question,
    "generated_answer": generated_answer,
    "expected_answer" : expected_answer
    })

    print("Score:", result.score)
    print("Verdict:", result.verdict)
    print("Reason:", result.reason)

    total_score += result.score

accuracy = (total_score / len(eval_dataset)) * 100

print("\nFinal Evaluation Score:", round(accuracy, 2), "%")

    

print("################################   RAG Triad Start  ############################")
###########################    1. Context Relevance

def format_docs(docs):
    full_content = ""

    for doc in docs:
        content = doc.page_content
        full_content = full_content + content + "\n\n"

    return full_content

context_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an impartial Context Relevance Evaluator.

        Evaluate whether the retrieved context contains information
        relevant to answering the given question.

        Scoring:
        1.0: Retrieved context is relevant and sufficiently useful.
        0.5: Some chunks are relevant, but others are irrelevant or important information is missing.
        0.0: Retrieved context is entirely irrelevant or unusable.

        Evaluate only the relevance of the retrieved context.
        Do not evaluate the generated answer.
        """
    ),
    (
        "human",
        """
        Question: {question}

        Retrieved Context: {retrieved_context}
        """
    )
])


judge2 = model.with_structured_output(EvaluationResult)
triad_chain = context_prompt | judge2

total_score2 = 0
vector_store = load_vector_store()
retriever = get_retriever(vector_store, k=4)


for item in eval_dataset:
    question = item["question"]
    docs = retriever.invoke(question)

    retrieved_context = format_docs(docs)

    ans = triad_chain.invoke({
    "question":question,
    "retrieved_context":retrieved_context
    })

    print("\nQuestion:", question)
    print("Retrieved Context:", retrieved_context)
    print("Score:", ans.score)
    print("Verdict:", ans.verdict)
    print("Reason:", ans.reason)

    total_score2 += ans.score

average_score = (total_score2 / len(eval_dataset)) * 100
print("Average Context Relevance:", round(average_score, 2), "%")



print("################################   Groundedness (Faithfulness) Start  ############################")

#########################  2 Groundedness (Faithfulness)


groundedness_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an impartial Groundedness (Faithfulness) Evaluator.

        Evaluate whether the generated answer is supported by
        the retrieved context.

        1. Penalize claims that are unsupported by the context.
        2. Penalize claims that contradict the context.
        3. Ignore wording differences when the meaning is supported.
        4. Evaluate only groundedness, not answer relevance.

        Scoring:
        1.0 = pass: All claims are supported by the context.
        0.5 = partial: Some claims are supported, but others are unsupported.
        0.0 = fail: The answer is largely unsupported or contradicts the context.

        Return a score, verdict and reason.
        """
    ),
    (
        "human",
        """
        Question: {question}

        Retrieved Context: {retrieved_context}

        Generated Answer: {generated_answer}
        """
    )
])


groundedness_judge = model.with_structured_output(EvaluationResult)
groundedness_chain = groundedness_prompt | groundedness_judge


total_groundness_score = 0

for item in eval_dataset:
    question = item["question"]
    docs = retriever.invoke(question)

    retrieved_context = format_docs(docs)

    generated_answer = rag_chain.invoke(question)

    groundedness_ans = groundedness_chain.invoke({
    "question":question,
    "retrieved_context":retrieved_context,
    "generated_answer":generated_answer
     })

    print("Score:", groundedness_ans.score)
    print("Verdict:", groundedness_ans.verdict)
    print("Reason:", groundedness_ans.reason)

    total_groundness_score+= groundedness_ans.score
    
groundness_average_score = (total_groundness_score / len(eval_dataset)) * 100
print("Average Groundedness:", round(groundness_average_score, 2), "%")


print("################################   Answer Relevance Start  ############################")

#########################  3 Answer Relevance


relevance_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an impartial Answer Relevance Evaluator.

        Evaluate whether the generated answer is relevant to the asked Question

        1. Penalize if generated answer is not relevant 
        2. Ignore wording differences when the meaning is supported.
        3. Evaluate only answer relevance.
        4. Do not penalize an answer simply because it contains additional information, 
          unless that information is irrelevant to the question.

        Scoring:
        1.0 = pass: Generated answer is relevant 
        0.5 = partial: Some part of generated answer is relevant and some part is not .
        0.0 = fail: The generated answer is largely not relevant .

        Return a score, verdict and reason.
        """
    ),
    (
        "human",
        """
        Question: {question}

        Generated Answer: {generated_answer}
        """
    )
])


relevance_judge = model.with_structured_output(EvaluationResult)
relevance_chain = relevance_prompt | relevance_judge


total_relevance_score = 0

for item in eval_dataset:
    question = item["question"]

    generated_answer = rag_chain.invoke(question)

    relevance_ans = relevance_chain.invoke({
    "question":question,
    "generated_answer":generated_answer
     })

    print("Score:", relevance_ans.score)
    print("Verdict:", relevance_ans.verdict)
    print("Reason:", relevance_ans.reason)

    total_relevance_score+= relevance_ans.score
    
relevance_average_score = (total_relevance_score / len(eval_dataset)) * 100
print("Average relevance :", round(relevance_average_score, 2), "%")
