import os
import csv
from typing import List, Dict

from app.services.parser import DataParser
from app.services.embeddings import EmbeddingService
from app.services.faiss_index import FaissIndexManager
from app.services.ranking import RankingService
from app.services.explanation import ExplanationService

def main():
    print("--- Starting AI Candidate Ranking Pipeline ---")
    
    # 1. Initialize Services
    parser = DataParser()
    embedder = EmbeddingService()
    faiss_manager = FaissIndexManager()
    ranker = RankingService()
    explainer = ExplanationService()
    
    jd_path = "data/raw/job_description.docx"
    candidates_path = "data/raw/candidates.jsonl"
    output_csv = "output/submission.csv"
    
    if not os.path.exists(jd_path) or not os.path.exists(candidates_path):
        print(f"Error: Datasets missing in data/raw/")
        return

    # 2. Parse and Embed Job Description
    print("1. Parsing Job Description...")
    jd_text = parser.parse_job_description(jd_path)
    
    print("2. Embedding Job Description...")
    jd_vector = embedder.generate_embedding(jd_text)
    
    # Simple heuristic to extract required skills for ranking fallback
    job_reqs = {
        "required_skills": ["python", "machine learning", "nlp", "ai", "deep learning"],
        "required_years": 3
    }
    
    # 3. Process Candidates in Batches (Stream from JSONL to avoid OOM on 487MB file)
    print("3. Indexing Candidates...")
    all_hydrated_candidates = {} # ID -> Dict of structured data for ranking
    
    for batch_idx, candidates_chunk in enumerate(parser.parse_candidates_jsonl(candidates_path, chunk_size=500)):
        print(f"   Processing batch {batch_idx + 1} ({len(candidates_chunk)} candidates)")
        
        texts = [c["text_content"] for c in candidates_chunk]
        ids = [c["candidate_id"] for c in candidates_chunk]
        
        # Batch Embed
        vectors = embedder.generate_batch(texts)
        
        # Add to FAISS
        faiss_manager.add_vectors(ids, vectors)
        
        # Save structured data in memory (for 100k, dictionary is fine. For 10M, use SQLite/Postgres)
        for c in candidates_chunk:
            all_hydrated_candidates[c["candidate_id"]] = c

    # Save index (optional for one-off runs, but good practice)
    faiss_manager.save()
    
    # 4. Perform Retrieval
    print("4. Retrieving top candidates...")
    top_k = min(len(all_hydrated_candidates), 1000) # Retrieve top 1000 for reranking
    
    # Since FAISS search takes 2D array:
    distances, indices = faiss_manager.index.search(jd_vector.reshape(1, -1), top_k)
    
    retrieved_candidates = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx != -1:
            cid = faiss_manager.id_map.get(idx)
            if cid and cid in all_hydrated_candidates:
                candidate_data = all_hydrated_candidates[cid]
                candidate_data["semantic_score"] = float(dist)
                retrieved_candidates.append(candidate_data)
                
    # 5. Hybrid Ranking
    print("5. Applying Hybrid Ranking Model...")
    ranked_candidates = ranker.rank(retrieved_candidates, job_reqs)
    
    # 6. Generate Explanations and Save to CSV
    print(f"6. Writing results to {output_csv}...")
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Candidate_ID", "Rank", "Score", "Reason"])
        
        for rank, c in enumerate(ranked_candidates, start=1):
            # Only explain top 100 for speed, fallback generic for others
            if rank <= 100:
                explanation = explainer.generate_explanation(c, jd_text)
                # Ensure single line for CSV
                explanation = explanation.replace("\n", " ")
            else:
                explanation = "Good baseline semantic match."
                
            writer.writerow([c["candidate_id"], rank, c["final_score"], explanation])
            
    print(f"--- Pipeline Complete! Ranked {len(ranked_candidates)} candidates. ---")

if __name__ == "__main__":
    main()
