"""AI-powered services for scheduling optimization and suggestions."""

import os
import asyncio
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class AIService:
    """AI service for scheduling optimization and suggestions."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize AI service.

        Args:
            api_key: OpenAI API key. If None, uses OPENAI_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.enabled = bool(self.api_key)

        if self.enabled:
            try:
                import openai
                self.client = openai.AsyncOpenAI(api_key=self.api_key)
            except ImportError:
                logger.warning("OpenAI library not installed. AI features disabled.")
                self.enabled = False

    async def suggest_schedule_optimization(
        self, current_load: Dict, constraints: Dict
    ) -> Dict:
        """Suggest schedule optimizations using AI.

        Args:
            current_load: Current scheduling metrics
            constraints: System constraints

        Returns:
            Optimization suggestions
        """
        if not self.enabled:
            return {"suggestions": [], "reason": "AI service not enabled"}

        prompt = f"""
        You are a schedule optimization expert. Analyze the following schedule data
        and suggest improvements:

        Current Load:
        - Total classes: {current_load.get('total_classes')}
        - Average room utilization: {current_load.get('room_utilization')}%
        - Average instructor load: {current_load.get('avg_instructor_load')} hours
        - Conflicts detected: {current_load.get('conflicts')}

        Constraints:
        - Working hours: {constraints.get('working_hours')}
        - Max instructor hours: {constraints.get('max_instructor_hours')}
        - Min room capacity: {constraints.get('min_room_capacity')}

        Provide 3-5 specific, actionable suggestions to optimize the schedule.
        Format as a JSON list of strings.
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a helpful scheduling expert."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=500,
            )

            content = response.choices[0].message.content
            # Parse JSON response
            import json
            suggestions = json.loads(content)
            return {"suggestions": suggestions, "model": "gpt-4"}
        except Exception as e:
            logger.error(f"Error getting AI suggestions: {e}")
            return {"suggestions": [], "error": str(e)}

    async def resolve_conflict(
        self, conflict_description: str, context: Dict
    ) -> Dict:
        """Get AI suggestions for resolving a specific conflict.

        Args:
            conflict_description: Description of the conflict
            context: Additional context about the conflict

        Returns:
            Resolution suggestions
        """
        if not self.enabled:
            return {"suggestions": [], "reason": "AI service not enabled"}

        prompt = f"""
        You are a scheduling conflict resolution expert.

        Conflict: {conflict_description}

        Context:
        - Affected instructors: {context.get('instructors')}
        - Affected rooms: {context.get('rooms')}
        - Affected sections: {context.get('sections')}
        - Current constraints: {context.get('constraints')}

        Provide 4-6 specific solutions to resolve this conflict.
        For each solution, briefly explain the trade-offs.
        Format as a JSON array with objects containing 'solution' and 'tradeoffs'.
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert in scheduling and conflict resolution.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=800,
            )

            content = response.choices[0].message.content
            import json
            solutions = json.loads(content)
            return {"solutions": solutions, "model": "gpt-4"}
        except Exception as e:
            logger.error(f"Error resolving conflict: {e}")
            return {"solutions": [], "error": str(e)}

    async def generate_report_summary(
        self, report_data: Dict
    ) -> str:
        """Generate AI-powered summary of scheduling report.

        Args:
            report_data: Report data to summarize

        Returns:
            AI-generated summary
        """
        if not self.enabled:
            return "AI service not enabled"

        prompt = f"""
        Generate a concise executive summary of the following scheduling report:

        Total Classes: {report_data.get('total_classes')}
        Total Instructors: {report_data.get('total_instructors')}
        Room Utilization: {report_data.get('room_utilization')}%
        Average Class Size: {report_data.get('avg_class_size')}
        Conflicts: {report_data.get('conflicts')}
        Peak Hours: {report_data.get('peak_hours')}

        Key Metrics:
        {report_data.get('metrics')}

        Provide a 3-4 sentence professional summary highlighting key insights.
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional report analyst.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.5,
                max_tokens=300,
            )

            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return f"Error generating summary: {str(e)}"

    async def predict_scheduling_challenges(
        self, semester_data: Dict
    ) -> List[str]:
        """Predict potential scheduling challenges for an upcoming semester.

        Args:
            semester_data: Semester information and constraints

        Returns:
            List of predicted challenges
        """
        if not self.enabled:
            return []

        prompt = f"""
        Based on the following semester data, predict potential scheduling challenges:

        Semester: {semester_data.get('semester')}
        Total Courses: {semester_data.get('total_courses')}
        Total Instructors: {semester_data.get('total_instructors')}
        Total Students: {semester_data.get('total_students')}
        Available Rooms: {semester_data.get('total_rooms')}
        Constraints: {semester_data.get('constraints')}

        List 5-7 specific challenges that are likely to arise.
        Format as a JSON array of strings.
        """

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a scheduling expert with years of experience.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=600,
            )

            content = response.choices[0].message.content
            import json
            challenges = json.loads(content)
            return challenges
        except Exception as e:
            logger.error(f"Error predicting challenges: {e}")
            return []
