from sentence_transformers import SentenceTransformer
from keyword_search import get_field, load_tickets

model = SentenceTransformer("all-MiniLM-L6-v2")

def generate_embeddings(text):
    embeddings = model.encode(text)
    return embeddings

def semantic_similarity(query, ticket_text):
    query_embedding = generate_embeddings(query)
    ticket_embedding = generate_embeddings(ticket_text)
    similarity_tensor = model.similarity(query_embedding, ticket_embedding)
    return similarity_tensor.item()

def generate_ticket_embeddings(tickets):
    embedding_list = []
    for ticket in tickets:
        text = extract_ticket_text(ticket)
        embedding_list.append(text)

    return generate_embeddings(embedding_list)

def extract_ticket_text(ticket):
    subject = get_field(ticket, "subject", "")
    description = get_field(ticket, "description", "")
    return subject + "\n" + description

def compare_ticket_embeddings(current_ticket, historical_embeddings):
    return

sentences = [
    "Printer is offline.",
    "Cannot connect to the printing device.",
    "Printer needs a toner replacement.",
    "Outlook cannot authenticate the user."
]


for sentence in sentences:
    score = semantic_similarity(sentences[0], sentence)
    print(score, sentence)

tickets = load_tickets("tickets.json")
embeddings = generate_ticket_embeddings(tickets)
compare_ticket_embeddings(tickets[0], embeddings)
