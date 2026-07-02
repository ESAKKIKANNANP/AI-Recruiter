import json
from typing import Dict, Iterator, List
from docx import Document
from app.utils.preprocessing import clean_text

class DataParser:
    def parse_job_description(self, file_path: str) -> str:
        """Parses DOCX Job Descriptions and extracts raw text."""
        doc = Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        return clean_text("\n".join(full_text))

    def parse_candidates_jsonl(self, file_path: str, chunk_size: int = 1000) -> Iterator[List[Dict]]:
        """Yields chunks of candidate profiles to process without OOM errors."""
        chunk = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip(): continue
                candidate = json.loads(line)
                
                # Extract structured data
                profile = candidate.get("profile", {})
                skills_list = [s.get("name") for s in candidate.get("skills", []) if "name" in s]
                skills_str = ", ".join(skills_list)
                
                exp_list = [e.get("description", "") for e in candidate.get("career_history", [])]
                exp_str = " ".join(exp_list)
                
                edu_list = [e.get("field_of_study", "") for e in candidate.get("education", [])]
                edu_str = " ".join(edu_list)
                
                text_content = clean_text(f"{profile.get('summary', '')} {skills_str} {exp_str} {edu_str}")
                signals = candidate.get("redrob_signals", {})
                
                parsed_c = {
                    "candidate_id": candidate.get("candidate_id"),
                    "skills": skills_list,
                    "years_experience": profile.get("years_of_experience", 0),
                    "text_content": text_content,
                    "recruiter_engagement_score": signals.get("recruiter_response_rate", 0.5),
                    "activity_score": signals.get("profile_views_received_30d", 0) / 100.0, # Normalizing arbitrarily for ranking
                    "availability_score": 1.0 if signals.get("notice_period_days", 30) <= 30 else 0.5
                }
                
                chunk.append(parsed_c)
                if len(chunk) >= chunk_size:
                    yield chunk
                    chunk = []
                    
            if chunk:
                yield chunk
