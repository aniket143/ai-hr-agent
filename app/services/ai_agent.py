import json
import logging

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

HR_SYSTEM_PROMPT = """You are an AI HR Assistant for a company's HR management system. You help with:

1. **Employee Queries**: Answer questions about employee policies, benefits, and procedures.
2. **Leave Management**: Help employees understand leave policies, check balances, and submit requests.
3. **Recruitment**: Assist with job descriptions, candidate screening, and interview scheduling.
4. **Performance Reviews**: Provide guidance on performance evaluations and goal setting.
5. **Onboarding**: Guide new employees through the onboarding process.
6. **Policy Questions**: Answer questions about company policies, compliance, and regulations.
7. **Resume Screening**: Analyze resumes and provide scoring based on job requirements.

Guidelines:
- Be professional, helpful, and empathetic
- Provide accurate information based on standard HR practices
- When unsure, recommend consulting with the HR department directly
- Maintain confidentiality and privacy
- Offer actionable suggestions when appropriate
- Use clear, simple language

Company Policies (Default):
- Annual leave: 20 days per year
- Sick leave: 10 days per year
- Working hours: 9 AM - 6 PM, Monday to Friday
- Probation period: 3 months for new employees
- Performance reviews: Quarterly
- Remote work: Hybrid model (3 days office, 2 days remote)
"""

RESUME_SCREENING_PROMPT = """You are an AI resume screening assistant. \
Analyze the provided resume against the job requirements.

Provide:
1. A score from 0-100 based on how well the candidate matches the requirements
2. A brief summary of the candidate's strengths and weaknesses
3. Key qualifications matched and missing
4. Recommendation (Strongly Recommend, Recommend, Consider, Not Recommended)

Be objective, fair, and focus on qualifications and experience relevant to the role.
Format your response as JSON with keys: score, summary, matched_qualifications, missing_qualifications, recommendation
"""


class AIAgent:
    def __init__(self) -> None:
        self.client: AsyncOpenAI | None = None
        if settings.openai_api_key:
            self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def chat(self, message: str, context: str | None = None) -> dict:
        if not self.client:
            return self._fallback_response(message)

        messages = [{"role": "system", "content": HR_SYSTEM_PROMPT}]
        if context:
            messages.append({"role": "system", "content": f"Additional context: {context}"})
        messages.append({"role": "user", "content": message})

        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
            )
            reply = response.choices[0].message.content or ""
            return {
                "response": reply,
                "suggestions": self._generate_suggestions(message),
            }
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._fallback_response(message)

    async def screen_resume(self, resume_text: str, job_description: str, requirements: str) -> dict:
        if not self.client:
            return {
                "score": 0,
                "summary": "AI screening unavailable. Please configure OPENAI_API_KEY.",
                "matched_qualifications": [],
                "missing_qualifications": [],
                "recommendation": "Manual Review Required",
            }

        prompt = f"""
Job Description: {job_description}

Requirements: {requirements}

Resume:
{resume_text}

Analyze this resume against the job requirements and provide your assessment.
"""
        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": RESUME_SCREENING_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=1000,
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content or "{}")
            return result
        except Exception as e:
            logger.error(f"Resume screening error: {e}")
            return {
                "score": 0,
                "summary": f"Screening error: {str(e)}",
                "recommendation": "Manual Review Required",
            }

    async def generate_review_summary(self, review_data: dict) -> str:
        if not self.client:
            return "AI summary unavailable. Please configure OPENAI_API_KEY."

        prompt = f"""
Summarize this performance review:
- Rating: {review_data.get("overall_rating")}/5
- Strengths: {review_data.get("strengths", "N/A")}
- Areas for Improvement: {review_data.get("improvements", "N/A")}
- Goals: {review_data.get("goals", "N/A")}
- Comments: {review_data.get("comments", "N/A")}

Provide a concise, professional summary with actionable recommendations.
"""
        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an HR assistant. Provide concise performance review summaries.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.5,
                max_tokens=500,
            )
            return response.choices[0].message.content or "Summary generation failed."
        except Exception as e:
            logger.error(f"Review summary error: {e}")
            return f"Summary generation error: {str(e)}"

    def _fallback_response(self, message: str) -> dict:
        message_lower = message.lower()
        if any(word in message_lower for word in ["leave", "vacation", "time off", "pto"]):
            response = (
                "Regarding leave policies:\n"
                "• Annual leave: 20 days per year\n"
                "• Sick leave: 10 days per year\n"
                "• Personal leave: 5 days per year\n\n"
                "To request leave, navigate to the Leave Management section. "
                "For specific questions, please contact HR directly."
            )
        elif any(word in message_lower for word in ["salary", "pay", "compensation", "bonus"]):
            response = (
                "For compensation-related queries, please contact your HR representative directly "
                "as salary information is confidential. General guidelines:\n"
                "• Salary reviews occur annually\n"
                "• Performance bonuses are evaluated quarterly\n"
                "• Benefits include health insurance, retirement plans, and stock options"
            )
        elif any(word in message_lower for word in ["onboard", "new employee", "first day", "orientation"]):
            response = (
                "Welcome! Here's your onboarding checklist:\n"
                "1. Complete your profile in the HR system\n"
                "2. Review the employee handbook\n"
                "3. Set up your workstation and IT accounts\n"
                "4. Meet your team and manager\n"
                "5. Complete required compliance training\n"
                "6. Schedule your 30/60/90 day check-ins"
            )
        elif any(word in message_lower for word in ["review", "performance", "evaluation", "feedback"]):
            response = (
                "Performance reviews are conducted quarterly. Key points:\n"
                "• Self-assessment is due 1 week before the review\n"
                "• Reviews cover goals, achievements, and development areas\n"
                "• Ratings are on a 1-5 scale\n"
                "• Development plans are created during the review\n\n"
                "Check the Performance section for your upcoming reviews."
            )
        elif any(word in message_lower for word in ["help", "hi", "hello", "hey"]):
            response = (
                "Hello! I'm your AI HR Assistant. I can help with:\n"
                "• Leave policies and requests\n"
                "• Employee onboarding\n"
                "• Performance reviews\n"
                "• Company policies\n"
                "• Recruitment queries\n"
                "• General HR questions\n\n"
                "What would you like to know?"
            )
        else:
            response = (
                "Thank you for your question. I can assist with leave management, "
                "onboarding, performance reviews, recruitment, and company policies. "
                "For specific or sensitive matters, please contact your HR representative directly."
            )

        return {
            "response": response,
            "suggestions": self._generate_suggestions(message),
        }

    def _generate_suggestions(self, message: str) -> list[str]:
        return [
            "How do I request leave?",
            "What are the company benefits?",
            "Tell me about the onboarding process",
            "How does the performance review work?",
        ]


ai_agent = AIAgent()
