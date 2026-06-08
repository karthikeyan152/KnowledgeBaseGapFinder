import os
import glob
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
from google import genai

# Configuration setup
KB_FOLDER = 'mock_data/existing_kb'
os.makedirs(KB_FOLDER, exist_ok=True)

print("Loading Local Embedding Model (sentence-transformers)...")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
ai_client = genai.Client()

def get_current_kb_files():
    """Helper to return plain text file names inside our KB directory."""
    paths = glob.glob(os.path.join(KB_FOLDER, '*.md'))
    return [os.path.basename(p) for p in paths]

def run_kb_gap_analysis(tickets_csv_path):
    if not os.path.exists(tickets_csv_path):
        return [], "No tickets file found to analyze."
        
    tickets_df = pd.read_csv(tickets_csv_path)
    
    # SMART NORMALIZATION: Standardize column strings to combat KeyErrors
    tickets_df.columns = [col.lower().strip() for col in tickets_df.columns]
    
    rename_rules = {
        'subject': 'title', 'issue': 'title', 'summary': 'title',
        'desc': 'description', 'details': 'description', 'ticket description': 'description'
    }
    tickets_df.rename(columns=rename_rules, inplace=True)
    
    if 'description' not in tickets_df.columns or 'title' not in tickets_df.columns:
        error_msg = f"Uploaded CSV layout invalid. Found columns: {list(tickets_df.columns)}. It must have columns mapping to 'title' and 'description'."
        return [], error_msg

    kb_files = glob.glob(os.path.join(KB_FOLDER, '*.md'))
    kb_data = []
    for f_path in kb_files:
        with open(f_path, 'r', encoding='utf-8') as f:
            kb_data.append({'file_name': os.path.basename(f_path), 'content': f.read()})

    descriptions = tickets_df['description'].dropna().tolist()
    if not descriptions:
        return [], "The uploaded CSV doesn't have any valid ticket text rows."
        
    ticket_embeddings = embedding_model.encode(descriptions)
    
    n_clusters = min(3, len(descriptions))
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init='auto')
    tickets_df['cluster'] = kmeans.fit_predict(ticket_embeddings)

    kb_embeddings = []
    if kb_data:
        kb_embeddings = embedding_model.encode([kb['content'] for kb in kb_data])

    analysis_report = []

    for cluster_id in range(n_clusters):
        cluster_df = tickets_df[tickets_df['cluster'] == cluster_id]
        cluster_center = ticket_embeddings[tickets_df['cluster'] == cluster_id].mean(axis=0).reshape(1, -1)
        
        is_gap = True
        matched_kb_name = "None"
        
        if len(kb_embeddings) > 0:
            similarities = cosine_similarity(cluster_center, kb_embeddings)[0]
            best_match_idx = np.argmax(similarities)
            if similarities[best_match_idx] >= 0.45:
                is_gap = False
                matched_kb_name = kb_data[best_match_idx]['file_name']

        representative_topic = cluster_df['title'].iloc[0]
        drafted_content = ""

        if is_gap:
            joined_tickets_context = "\n".join([f"- Title: {row['title']} | Desc: {row['description']}" for _, row in cluster_df.iterrows()])
            prompt = f"You are a technical writer. Create a clean Markdown KB document based on these matching issues:\n{joined_tickets_context}\nInclude Title, Description, and Resolution steps."
            
            try:
                response = ai_client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
                drafted_content = response.text
                
                safe_filename = str(representative_topic).lower().replace(" ", "_").replace("/", "_") + ".md"
                with open(os.path.join(KB_FOLDER, safe_filename), "w", encoding="utf-8") as out_file:
                    out_file.write(drafted_content)
            except Exception as e:
                drafted_content = f"Error calling Gemini: {str(e)}"

        analysis_report.append({
            'cluster_id': cluster_id,
            'representative_topic': representative_topic,
            'ticket_count': len(cluster_df),
            'is_gap': is_gap,
            'matched_kb': matched_kb_name,
            'samples': cluster_df[['title', 'description']].to_dict(orient='records'),
            'drafted_kb': drafted_content
        })

    return analysis_report, None