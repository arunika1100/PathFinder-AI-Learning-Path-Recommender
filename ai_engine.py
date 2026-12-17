import json
import os
from google import genai
from google.genai import types


class LearningPathEngine:

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing. Configure your API key.")

        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-3.5-flash-lite"

    def _generate_json(self, prompt):
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json", temperature=0.4
            ),
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        result = json.loads(response.text)

        if not isinstance(result, dict):
            raise ValueError("Unexpected AI response format.")

        return result

    def analyze_profile_and_generate_path(
        self, user_goal, experience_level, interests, weekly_hours, current_skills
    ):
        prompt = f"""
You are an expert AI career mentor and learning path architect.

Create a realistic, personalized learning roadmap.

LEARNER PROFILE:
Target career: {user_goal}
Experience level: {experience_level}
Interests: {interests}
Weekly study availability: {weekly_hours} hours
Current skills: {current_skills}

Instructions:
1. Identify skill gaps for the target career.
2. Consider the learner's current skills and experience.
3. Create 4 to 6 sequential learning milestones.
4. Estimate realistic duration for each milestone.
5. Recommend relevant courses, practical projects and resources.
6. Keep the workload realistic for the available weekly hours.
7. Make recommendations specific to the target career.
8. Do not claim the learner has skills they have not listed.
9. Provide a short explanation for the recommendations.
10. Return valid JSON only.

Use this exact JSON structure:
{{
  "target_role": "career role",
  "estimated_duration": "duration",
  "skill_gaps": [
    {{
      "skill": "skill name",
      "reason": "why it is needed"
    }}
  ],
  "milestones": [
    {{
      "id": 1,
      "title": "milestone title",
      "duration": "duration",
      "objective": "learning objective",
      "skills": ["skill 1", "skill 2"],
      "courses": ["course recommendation"],
      "projects": ["practical project"],
      "resources": ["resource name"]
    }}
  ],
  "personalization_explanation": "Explain why this roadmap fits the learner."
}}
"""

        data = self._generate_json(prompt)

        required = [
            "target_role",
            "estimated_duration",
            "skill_gaps",
            "milestones",
            "personalization_explanation",
        ]

        for field in required:
            if field not in data:
                raise ValueError(f"AI response missing field: {field}")

        if not isinstance(data["milestones"], list):
            raise ValueError("Invalid milestones in AI response.")

        if not data["milestones"]:
            raise ValueError("AI did not generate any milestones.")

        return data

    def explain_recommendation(self, milestone, user_profile):
        prompt = f"""
You are an AI learning mentor.

Explain this learning milestone in simple, practical language.

Learner profile:
{json.dumps(user_profile)}

Selected milestone:
{json.dumps(milestone)}

Explain:
1. Why this milestone is important.
2. Which skills the learner will gain.
3. How it supports the target career.
4. What the learner should achieve.

Return a concise, helpful explanation.
"""

        response = self.client.models.generate_content(
            model=self.model, contents=prompt
        )

        if not response.text:
            raise ValueError("Could not generate explanation.")

        return response.text.strip()

    def dynamic_adaptive_adjustment(
        self, current_roadmap, performance_status, learner_feedback
    ):
        prompt = f"""
You are an adaptive AI learning mentor.

Revise the learner's roadmap based on their progress.

CURRENT ROADMAP:
{json.dumps(current_roadmap)}

PERFORMANCE STATUS:
{performance_status}

LEARNER FEEDBACK:
{learner_feedback}

Instructions:
- If struggling, add prerequisite topics, extra practice and realistic time.
- If progressing well, suggest suitable next-level challenges.
- Preserve relevant milestones.
- Avoid unrealistic timelines.
- Explain what has changed.
- Return valid JSON only.

Use this structure:
{{
  "target_role": "career role",
  "estimated_duration": "revised duration",
  "skill_gaps": [],
  "milestones": [],
  "personalization_explanation": "revised explanation",
  "adaptation_summary": "what changed and why"
}}
"""

        revised = self._generate_json(prompt)

        if not isinstance(revised.get("milestones"), list):
            raise ValueError("Invalid adaptive roadmap response.")

        if not revised["milestones"]:
            raise ValueError("AI returned an empty revised roadmap.")

        return revised
