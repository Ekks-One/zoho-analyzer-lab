import json

# ==========================================
# TICKET JSON STRUCTURE
# ==========================================
#
# tickets (list)
# └── ticket (dict)
#     ├── ticket_id                (str)
#     ├── ticket_number            (str)
#     ├── subject                  (str)
#     ├── description              (str)
#     ├── status                   (str)
#     ├── priority                 (str)
#     ├── department_id            (nullable)
#     ├── account_id               (str)
#     ├── account_name             (str)
#     ├── category                 (str)
#     ├── tags                     (list)
#     ├── assigned_technician_name  (str)
#     ├── created_at               (str)
#     ├── updated_at               (str)
#     ├── resolved_at              (str / None)
#     ├── resolution               (str / None)
#     ├── original_url             (str)
#     │
#     ├── conversations            (list)
#     │   └── conversation         (dict)
#     │       ├── message_id       (str)
#     │       ├── channel          (str)
#     │       ├── author_name      (str)
#     │       ├── body             (str)
#     │       └── created_at       (str)
#     │
#     ├── time_entries             (list)
#     │   └── time_entry           (dict)
#     │       ├── time_entry_id    (str)
#     │       ├── technician_name  (str)
#     │       ├── notes s           (str)
#     │       ├── duration_seconds (int)
#     │       └── logged_at        (str)
#     │
#     └── inferred_products        (list)
#         └── product              (str)
#
# ==========================================

punctuation_dict = {
    ".": " ",
    ",": " ",
    "!": " ",
    "?": " ",
    ";": " ",
    ":": " ",
    '"': " ",
    "'": " ",
    "(": " ",
    ")": " ",
    "[": " ",
    "]": " ",
    "{": " ",
    "}": " "
}

STOP_WORDS = {
    "the", "a", "an", "is", "are",
    "was", "were", "it", "this", "that",
    "of", "to", "and", "or", "in",
    "for", "with", "on", "at", "be"
}

#Loads tickets from JSON
def load_tickets(file_path):
    with open(file_path, 'r') as file:
        tickets = json.load(file)

    return tickets

#Sums Different Statuses in Tickets
def count_statuses(tickets):
    statuses = {}
    for ticket in tickets:
        statuses[ticket["status"]] = statuses.get(ticket["status"], 0) + 1
    return statuses

#Gets Ticket by specific ticket_id
def get_ticket_by_id(tickets, ticket_id):
    for ticket in tickets:
        if ticket["ticket_id"] == ticket_id:
            return ticket

def filter_by_status(tickets,status):
    status_list = []
    for ticket in tickets:
        if ticket["status"] == status:
            status_list.append(ticket)
    return status_list

def get_field(ticket, field, return_type):
    text = ticket.get(field)
    if text is None:
        return return_type
    return text

def extract_ticket_text(ticket):
    ticket_text_list = []
    subject = get_field(ticket, "subject", "")
    description = get_field(ticket, "description", "")
    time_entries = get_field(ticket, "time_entries", [])
    conversations = get_field(ticket, "conversations", [])
    ticket_text_list.append(subject)
    ticket_text_list.append(description)
    for time_entry in time_entries:
        ticket_text_list.append(get_field(time_entry,"notes", ""))
    for convo in conversations:
        ticket_text_list.append(get_field(convo,"body" , ""))
    return ticket_text_list


def tokenize(text):
    if text is None:
        return []
    else:
        cleaned_text_list = text.translate(text.maketrans(punctuation_dict)).lower().split()
        return cleaned_text_list

def relevance_score(query, ticket_text):
    query_set = set()
    ticket_set = set()

# Remove stop words and tokenize the text to get consistent structure 
    for word in remove_stop_words(tokenize(query)):
        query_set.add(word)
    for word in remove_stop_words(tokenize(ticket_text)):
        ticket_set.add(word)

    #Return Score
    return len(query_set.intersection(ticket_set))

def remove_stop_words(tokens):
    result = [word for word in tokens if word not in STOP_WORDS]
    return result
        
def search_tickets(tickets, query):
    relevant_tickets_list = []
    for ticket in tickets:
        compare_list = []
        subject = get_field(ticket, "subject", "")
        description = get_field(ticket, "description", "")
        compare_list.append(subject)
        compare_list.append(description)
        
        score = relevance_score(query, " ".join(compare_list))
        if score > 0:
            relevant_tickets_list.append({"Score": score, "Ticket": ticket})
    return relevant_tickets_list

def rank_tickets(relevant_tickets):
    return sorted(relevant_tickets, key=lambda ticket: ticket["Score"], reverse=True)

def find_similar_tickets(tickets, current_ticket, limit=5):
    current_text = (f"{current_ticket["subject"]} {current_ticket["description"]}")
    
    result = search_tickets(tickets, current_text)
    result_list = [ticket for ticket in result if ticket["Ticket"]["ticket_id"] != current_ticket["ticket_id"]]
    ranked_result = rank_tickets(result_list)
    return ranked_result[:limit]
    
        

tickets = load_tickets("tickets.json")
print(
find_similar_tickets(tickets,tickets[5]))
    