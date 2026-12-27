
from backend.app.retrieval.retriever import retrieve_documents
from backend.app.generation.generator import generate_answer


TEST_CASES = [
    {
        "question": "What is the refund timeline for failed UPI transactions?",
        "expected_file": "sample_2.pdf"
    },
    {
        "question": "What documents are required for KYC?",
        "expected_file": "sample_6.pdf"
    },
    {
        "question": "What are the benefits of a fixed deposit?",
        "expected_file": "sample_1.pdf"
    },
    {
        "question": "What are the eligibility criteria for a personal loan?",
        "expected_file": "sample_5.pdf"
    },
    {
        "question": "What are the features of a digital savings account?",
        "expected_file": "sample_4.pdf"
    },
    {
        "question": "What are the benefits and features of a credit card?",
        "expected_file": "sample_3.pdf"
    },
    {
        "question": "Does FinBase provide cryptocurrency trading services?",
        "expected_file": "sample_1.pdf"
    }
]


UNANSWERABLE_QUESTIONS = [
    "What is the interest rate offered by FinBase on a 30-year home loan?",
    "Can I get a personal loan without any identity verification?"
]


def run_evaluation():
    retrieval_hits = 0
    total = len(TEST_CASES)

    print("\nFINTECH RAG EVALUATION")
    print("=" * 60)

    for index, test in enumerate(TEST_CASES, start=1):
        question = test["question"]
        expected_file = test["expected_file"]

        documents = retrieve_documents(question, top_k=8)

        retrieved_files = [
            doc["metadata"]["source_file"]
            for doc in documents
        ]

        hit = expected_file in retrieved_files

        if hit:
            retrieval_hits += 1

        print(f"\nTest {index}: {question}")
        print(f"Expected source: {expected_file}")
        print(f"Retrieved sources: {retrieved_files}")
        print(f"Retrieval result: {'PASS' if hit else 'FAIL'}")

        result = generate_answer(question, documents)

        print("Generated answer:")
        print(result["answer"])

    accuracy = (retrieval_hits / total) * 100

    print("\n" + "=" * 60)
    print(f"Retrieval Hit@8: {retrieval_hits}/{total}")
    print(f"Retrieval Hit@8 Percentage: {accuracy:.2f}%")

    print("\nUNANSWERABLE QUESTION TESTS")
    print("=" * 60)

    for index, question in enumerate(UNANSWERABLE_QUESTIONS, start=1):
        documents = retrieve_documents(question, top_k=8)
        result = generate_answer(question, documents)

        print(f"\nUnanswerable Test {index}: {question}")
        print("Generated answer:")
        print(result["answer"])


if __name__ == "__main__":
    run_evaluation()
