import bm25s
import Stemmer
import json


stemmer = Stemmer.Stemmer("english")

def load_tickets(file_path):
    with open(file_path, 'r') as file:
        tickets = json.load(file)

    return tickets

def get_field(ticket, field, return_type):
    text = ticket.get(field)
    if text is None:
        return return_type
    return text

def extract_subject_description(ticket):
    subject = get_field(ticket, "subject", "")
    description = get_field(ticket, "description", "")
    #Return it as a String
    return subject + "\n" + description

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