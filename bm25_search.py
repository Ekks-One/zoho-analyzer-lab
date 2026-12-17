import bm25s
import Stemmer
from semantic_search import *


stemmer = Stemmer.Stemmer("english")
# Requirements
# - Extract the subject and description from each ticket.
# - Preserve the original ticket order.
# - Tokenize the extracted text using BM25S.
# - Apply your stemmer.
# - Initialize and index the BM25 retriever.
# - Return the retriever so we can reuse it for future searches.


##### Test Code to show how it works
# corpus = [
#     "a cat is a feline and likes to purr",
#     "a dog is the human's best friend and loves to play",
#     "a bird is a beautiful animal that can fly",
# ]

# # Tokenzie the corpus and index it
# corpus_tokens = bm25s.tokenize(corpus)
# retriever = bm25s.BM25(corpus=corpus)
# retriever.index(corpus_tokens)

# # You can now search the corpus with a query
# query = "does the fish purr like a cat?"
# query_tokens = bm25s.tokenize(query)
# docs, scores = retriever.retrieve(query_tokens, k=2)
# print(f"Best result (score: {scores[0, 0]:.2f}): {docs[0, 0]}")
tickets = load_tickets("tickets.json")

def tokenize_tickets(tickets):
    corpus = []
    for ticket in tickets:
        ticket_info = extract_subject_description(ticket)
        corpus.append(ticket_info)
    corpus_tokens = bm25s.tokenize(corpus, stopwords="en", stemmer=stemmer)
    retriever = bm25s.BM25()
    retriever.index(corpus_tokens)
    return retriever

def find_bm25_matches(tickets, current_ticket, retriever, limit=5):
    matches = []
    # - Extract the current ticket's subject and description.
    current_ticket_info = extract_subject_description(current_ticket)
    # - Tokenize using the same settings as the historical corpus.
    query_tokens = bm25s.tokenize(current_ticket_info, stopwords="en", stemmer=stemmer)
    # - Retrieve the highest-scoring matches.
    docs, scores = retriever.retrieve(query_tokens, k= min(limit+1 , len(tickets)))
    paired_results = zip(docs[0].tolist(), scores[0].tolist())
    for index, score, in paired_results:
        # - Exclude tickets with zero relevance.
        if score == 0:
            continue
        # - Exclude the current ticket using its ticket ID.
        if tickets[index]["ticket_id"] == current_ticket["ticket_id"]:
            continue
        matches.append({"Score": score ,"Ticket": tickets[index]})
    # - Return a maximum of five results in descending relevance order.
    return matches[:limit]

    

retriever = tokenize_tickets(tickets)
query = "Printer cannot connect to network"
query_tokens = bm25s.tokenize(
    query,
    stopwords="en",
    stemmer=Stemmer.Stemmer("english")
)

docs, scores = retriever.retrieve(query_tokens, k=5)
find_bm25_matches(tickets, tickets[0], retriever, limit=5)
# print(docs)
# print(scores)