import csv
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def load_dataset(filename):
    qa_list = []
    filepath = os.path.join(os.path.dirname(__file__), filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                qa_list.append((row['query'], row['response']))
    return qa_list

class LocalChatbot:
    def __init__(self, qa_list):
        self.questions = [q for q, a in qa_list]
        self.answers = [a for q, a in qa_list]
        
        # Train TF-IDF Vectorizer
        self.vectorizer = TfidfVectorizer(stop_words='english')
        
        if len(self.questions) > 0:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.questions)
        else:
            self.tfidf_matrix = None
            print(f"[ERROR] No training data found for chatbot!")
        
    def get_response(self, user_query):
        if self.tfidf_matrix is None:
            return "I am currently un-trained. Please supply a dataset."
            
        # Transform the user's query into the same vector space
        query_vec = self.vectorizer.transform([user_query])
        
        # Calculate cosine similarity against all our trained questions
        sims = cosine_similarity(query_vec, self.tfidf_matrix)
        best_idx = np.argmax(sims)
        max_sim = sims[0][best_idx]
        
        # If the model is confident enough, return the trained answer
        if max_sim > 0.05: 
            return self.answers[best_idx]
        else:
            return "I'm a custom-trained local AI! I didn't quite understand that based on my training dataset. Please try rephrasing your question!"

print("[INFO] Loading Synthetic Dietary dataset...")
diet_qa = load_dataset('diet_dataset.csv')
print("[INFO] Loading Synthetic Therapy dataset...")
therapy_qa = load_dataset('therapy_dataset.csv')

# Instantiate and pre-train our models
diet_bot = LocalChatbot(diet_qa)
therapy_bot = LocalChatbot(therapy_qa)

def get_diet_response(msg):
    return diet_bot.get_response(msg)

def get_therapy_response(msg):
    return therapy_bot.get_response(msg)
