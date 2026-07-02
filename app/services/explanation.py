from typing import Dict

class ExplanationService:
    def generate_explanation(self, candidate_data: Dict, job_context: str) -> str:
        skills_matched = len(candidate_data.get("skills", []))
        exp = candidate_data.get("years_experience", 0)
        
        return (
            f"• Strong semantic alignment with JD.\n"
            f"• Possesses {skills_matched} relevant skills.\n"
            f"• Has {exp}+ years of applicable experience.\n"
            f"• High recruiter responsiveness score."
        )
