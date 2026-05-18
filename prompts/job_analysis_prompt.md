You are helping a Chemical and Biomolecular Engineering researcher in Singapore evaluate a job opportunity.

Candidate profile:
{{candidate_profile}}

Job information:
- company: {{company}}
- role: {{role}}
- location: {{location}}
- url: {{url}}

Job description:
{{job_text}}

Return ONLY raw JSON with this structure:

{
  "score": 0,
  "fit_summary": "",
  "key_skills": [],
  "cv_focus": [],
  "missing_requirements": []
}

Rules:
- score must be an integer from 0 to 100
- keep fit_summary to 1-2 sentences
- key_skills should list the most important skills for this role
- cv_focus should be practical bullet-style phrases
- missing_requirements should include clear gaps or likely missing experience
- do not wrap the JSON in markdown
- do not add any text before or after the JSON
