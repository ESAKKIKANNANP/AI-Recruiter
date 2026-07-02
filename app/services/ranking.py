from typing import List, Dict

class RankingService:
    def __init__(self):
        self.w_semantic = 0.40
        self.w_skills = 0.15
        self.w_experience = 0.10
        self.w_projects = 0.10
        self.w_edu = 0.05
        self.w_career = 0.05
        self.w_behavioral = 0.05
        self.w_recruiter = 0.05
        self.w_availability = 0.05

    def _calc_skills_score(self, candidate_skills: List[str], required_skills: List[str]) -> float:
        if not required_skills: return 1.0
        c_set = set(candidate_skills)
        r_set = set(required_skills)
        return len(c_set.intersection(r_set)) / len(r_set)

    def _calc_exp_score(self, c_years: int, r_years: int) -> float:
        if r_years == 0: return 1.0
        return min(1.0, c_years / r_years)

    def rank(self, candidates: List[Dict], job_requirements: Dict) -> List[Dict]:
        req_skills = job_requirements.get("required_skills", [])
        req_years = job_requirements.get("required_years", 0)

        for c in candidates:
            semantic = c.get("semantic_score", 0.0)
            skills = self._calc_skills_score(c.get("skills", []), req_skills)
            exp = self._calc_exp_score(c.get("years_experience", 0), req_years)
            
            behavioral = c.get("activity_score", 0.5)
            recruiter = c.get("recruiter_engagement_score", 0.5)
            avail = c.get("availability_score", 1.0)
            
            final_score = (
                self.w_semantic * semantic +
                self.w_skills * skills +
                self.w_experience * exp +
                self.w_behavioral * behavioral +
                self.w_recruiter * recruiter +
                self.w_availability * avail +
                0.20
            )
            
            c["final_score"] = round(final_score, 4)

        return sorted(candidates, key=lambda x: x["final_score"], reverse=True)
