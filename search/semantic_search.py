import torch
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def get_field(ticket, field, return_type):
    text = ticket.get(field)
    if text is None:
        return return_type
    return text

# Convert text into numerical embeddings
def generate_embeddings(text):
    embeddings = model.encode(text)
    return embeddings

# Calculate semantic similairty between two strings
def semantic_similarity(query, ticket_text):
    query_embedding = generate_embeddings(query)
    ticket_embedding = generate_embeddings(ticket_text)
    # Calculate cosine similairty between the emeddings 
    # Smaller Angle between vectors = greater semantic similiarty
    similarity_tensor = model.similarity(query_embedding, ticket_embedding)
    # Return the single element inside the tensor
    return similarity_tensor.item()

#Generate a embedding for all tickets
def generate_ticket_embeddings(tickets):
    ticket_texts = []
    for ticket in tickets:
        text = extract_subject_description(ticket)
        ticket_texts.append(text)
    #Return generated embedding list 
    return generate_embeddings(ticket_texts)

#Extract Subject and Description from a specific ticket
def extract_subject_description(ticket):
    subject = get_field(ticket, "subject", "")
    description = get_field(ticket, "description", "")
    #Return it as a String
    return subject + "\n" + description

# Gets similiarty score between a ticket and tickets in database
def compare_ticket_embeddings(current_ticket, historical_embeddings):
    # Get text from ticket and generate numerical embedding comparing it to the other tickets
    ticket = extract_subject_description(current_ticket)
    ticket_embeddings = generate_embeddings(ticket)
    similarity_scores = model.similarity(ticket_embeddings, historical_embeddings)
    #Return all the scores
    return similarity_scores

def find_semantic_matches(tickets, current_ticket, historical_embeddings, limit=5):
    score_list = []
    # Calculate Similarity Scores against historical tickets
    scores = compare_ticket_embeddings(current_ticket, historical_embeddings)
    # Retrieve top k similairty scores with their original indices
    values, indices = torch.topk(scores, k = min(limit+1 , len(tickets)))
    #Pair each score with their index
    top_k_results = zip(values[0].tolist(), indices[0].tolist())
    #Associate score with original ticket records
    for score, index in top_k_results:
        #Exclude current ticket by its ticket_id
        if tickets[index]["ticket_id"] == current_ticket["ticket_id"]:
            continue
        score_list.append({"Score": score, "Ticket": tickets[index]}) 

    return score_list[:limit]

