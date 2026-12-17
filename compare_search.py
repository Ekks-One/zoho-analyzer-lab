from keyword_search import load_tickets, find_similar_tickets
from semantic_search import generate_ticket_embeddings, find_semantic_matches
from bm25_search import tokenize_tickets, find_bm25_matches


def print_results(title, results):
    print(f"\n{title}")
    print("-" * 80)
    print("Ticket ID | Subject | Score")

    for result in results:
        ticket = result["Ticket"]
        score = result["Score"]

        print(f"{ticket['ticket_id']} | {ticket['subject']} | {score:.4f}")


if __name__ == "__main__":
    tickets = load_tickets("tickets.json")

    # Build historical indexes once
    embeddings = generate_ticket_embeddings(tickets)
    retriever = tokenize_tickets(tickets)
    keyword_results = find_similar_tickets(tickets, tickets[0])
    print_results("KEYWORD RESULTS", keyword_results)
    # Evaluate every ticket using all three search methods
    # for index, current_ticket in enumerate(tickets, start=1):
    #     print("\n" + "=" * 100)
    #     print(f"TEST {index}/{len(tickets)}")
    #     print(f"Ticket ID: {current_ticket['ticket_id']}")
    #     print(f"Subject: {current_ticket['subject']}")
    #     print(f"Description: {current_ticket['description']}")

    #     keyword_results = find_similar_tickets(tickets, current_ticket)
    #     bm25_results = find_bm25_matches(tickets, current_ticket, retriever)
    #     semantic_results = find_semantic_matches(tickets, current_ticket, embeddings)

    #     print_results("KEYWORD RESULTS", keyword_results)
    #     print_results("BM25 RESULTS", bm25_results)
    #     print_results("SEMANTIC RESULTS", semantic_results)