import os
from typing import Optional, Dict, Any
import textwrap

from groq import Groq  # pip install groq

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


class GroqAnalyzer:
    """
    Wrapper around Groq LLM that provides high-level helpers
    used by the AI Insights page.
    """

    def __init__(self):
        self._client: Optional[Groq] = None
        if GROQ_API_KEY:
            try:
                self._client = Groq(api_key=GROQ_API_KEY)
            except Exception:
                self._client = None

    # ----------------- Generic helpers -----------------
    def is_available(self) -> bool:
        return self._client is not None

    def _chat(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str = "llama-3.3-70b-versatile",
        temperature: float = 0.2,
    ) -> str:
        if not self._client:
            raise RuntimeError("Groq client not initialized (missing or invalid GROQ_API_KEY)")

        resp = self._client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = resp.choices[0].message.content if resp.choices else ""
        return content or ""

    # ----------------- 1) Alert analysis -----------------
    def analyze_alerts(self, hours: int = 24) -> Dict[str, Any]:
        try:
            system_prompt = textwrap.dedent(
                """
                You are a senior SRE/DevOps engineer.
                You receive alert summaries and must:
                - Identify patterns and noisy alerts.
                - Highlight top risks.
                - Suggest concrete next actions.
                Respond in Markdown with short sections and bullet points.
                """
            )
            user_prompt = (
                f"Analyze alerts from the last {hours} hours. "
                "Assume typical production alerts for a microservices system. "
                "Describe: key patterns, noisy alerts, top risks, and next actions."
            )
            insights = self._chat(system_prompt, user_prompt)
            return {
                "status": "success",
                "alert_count": 0,
                "insights": insights,
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # ----------------- 2) Anomaly prediction -----------------
    def predict_anomalies(self, device_id: Optional[int] = None) -> Dict[str, Any]:
        try:
            scope = f"device {device_id}" if device_id is not None else "all devices"
            system_prompt = textwrap.dedent(
                """
                You are an AIOps assistant.
                Based on recent trends, predict likely anomalies that may
                occur soon and list preventive actions.
                Focus on actionable, concrete guidance.
                """
            )
            user_prompt = (
                f"Predict upcoming anomalies for {scope} in a typical production "
                "environment. Mention risk level, likely cause, and preventive actions."
            )
            prediction = self._chat(system_prompt, user_prompt)
            return {
                "status": "success",
                "metrics_analyzed": 0,
                "prediction": prediction,
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # ----------------- 3) Root cause analysis -----------------
    def root_cause_analysis(self, alert_id: int) -> Dict[str, Any]:
        try:
            system_prompt = textwrap.dedent(
                """
                You are an incident commander.
                You get an alert identifier and must:
                - Hypothesize the most probable root cause.
                - List 2–3 supporting signals you would expect to see.
                - Provide immediate mitigation steps.
                - Suggest a long-term fix.
                Respond in Markdown with clear headings.
                """
            )
            user_prompt = (
                f"Perform root cause analysis for alert ID {alert_id} in a generic "
                "microservices / Kubernetes production environment."
            )
            analysis = self._chat(system_prompt, user_prompt)
            return {
                "status": "success",
                "analysis": analysis,
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # ----------------- 4) Optimization recommendations -----------------
    def optimization_recommendations(self) -> Dict[str, Any]:
        try:
            system_prompt = textwrap.dedent(
                """
                You are a FinOps + SRE advisor.
                You see 7 days of usage and alerts (conceptually) and must
                suggest optimization opportunities:
                - Cost savings.
                - Reliability improvements.
                - Performance tuning.
                Provide concrete, prioritized actions with estimated impact.
                """
            )
            user_prompt = (
                "Suggest concrete optimization opportunities for a typical "
                "Kubernetes-based production system based on the last 7 days "
                "of usage and alerts."
            )
            recommendations = self._chat(system_prompt, user_prompt)
            return {
                "status": "success",
                "recommendations": recommendations,
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # ----------------- 5) General chat -----------------
    def chat(self, question: str, context: str = "") -> Dict[str, Any]:
        try:
            system_prompt = textwrap.dedent(
                """
                You are a senior DevOps / SRE assistant.
                - Answer clearly.
                - Use production-ready practices.
                - If unsure, say so and suggest what data is needed.
                """
            )
            user_prompt = f"Question: {question}\n\nAdditional context: {context}"
            answer = self._chat(system_prompt, user_prompt)
            return {
                "status": "success",
                "answer": answer,
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}


groq_analyzer = GroqAnalyzer()
