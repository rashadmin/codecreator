from pydantic import BaseModel, Field
from typing import List, Optional

template_metadata = {
    "learning": {"name": "Core Learning (Anchor-Centric)","intent": "learning","anchor_role": "primary","relation_role": "reinforcement","structure_type": "semi_structured","cta_type": "reflection"},
    "problem_insight": {"name": "Problem → System Response","intent": "problem_insight","anchor_role": "problem_owner","relation_role": "system_evidence","structure_type": "structured","cta_type": "none"},
    "design_decision": {"name": "Design Decision with Proof","intent": "design_decision","anchor_role": "decision_source","relation_role": "decision_validation","structure_type": "structured","cta_type": "reflection"},
    "documentation": {"name": "Tiny System Doc","intent": "documentation","anchor_role": "responsibility_owner","relation_role": "boundary_context","structure_type": "strict","cta_type": "none"},
    "reflection": {"name": "Build-in-Public Reflection","intent": "reflection","anchor_role": "reflection_source","relation_role": "shared_struggle","structure_type": "loose","cta_type": "reflection"},
    "resource_sharing": {"name": "Resource Share","intent": "resource_sharing","anchor_role": "tool_user","relation_role": "supporting_context","structure_type": "semi_structured","cta_type": "save_post"},
    "system_pattern": {"name": "Pattern Recognition","intent": "system_pattern","anchor_role": "first_signal","relation_role": "pattern_confirmation","structure_type": "semi_structured","cta_type": "reflection"},
    "question_prompt": {"name": "Question-Led (Anchor First)","intent": "question_prompt","anchor_role": "dilemma_owner","relation_role": "context_provider","structure_type": "semi_structured","cta_type": "question"},
    "fallback": {"name": "From the Codebase","intent": "fallback","anchor_role": "highlight","relation_role": "supporting_texture","structure_type": "flexible","cta_type": "soft_branding"}}



TONE_MAP = {
    "learning": "reflective",
    "reflection": "reflective",
    "problem_insight": "analytical",
    "design_decision": "technical_confident",
    "documentation": "insightful",
    "system_pattern": "insightful",
    "question_prompt": "curious",
    "resource_sharing": "helpful"
}

TONE_RULES = {

    "reflective": [
        "Write in first-person voice.",
        "Open with a thoughtful or insight-driven hook.",
        "Use phrases like 'I learned', 'I realized', or 'This reminded me'.",
        "Maintain a calm, introspective energy.",
        "Avoid hype or exaggerated claims.",
        "End with a broader reflection about growth or understanding."
    ],

    "analytical": [
        "Write in a clear and structured manner.",
        "Emphasize cause-and-effect relationships.",
        "Use short paragraphs.",
        "Include bullet points for supporting signals if available.",
        "Avoid emotional or dramatic language.",
        "Focus on logic, reasoning, and system impact."
    ],

    "technical_confident": [
        "Use declarative and confident statements.",
        "Avoid overexplaining obvious engineering concepts.",
        "Highlight outcomes or improvements clearly.",
        "Keep sentences precise and controlled.",
        "Do not sound arrogant or boastful.",
        "Close with a strong, grounded takeaway."
    ],

    "insightful": [
        "Highlight recurring patterns or signals.",
        "Zoom out from the specific example to a broader system perspective.",
        "Maintain a thoughtful and strategic tone.",
        "Use concise but meaningful language.",
        "Encourage deeper thinking without being preachy.",
        "End with a reflective or strategic insight."
    ],

    "narrative": [
        "Follow a clear problem-to-resolution sequence.",
        "Build slight tension before revealing the solution.",
        "Keep paragraphs short and readable.",
        "Avoid overdramatizing the situation.",
        "Clearly show what changed after the decision.",
        "End with a lesson or outcome."
    ],

    "curious": [
        "Open with a strong or intriguing question.",
        "Present context briefly before expanding the question.",
        "Avoid strong conclusions.",
        "Encourage discussion or feedback.",
        "Maintain an open and exploratory tone.",
        "End with a direct question to the reader."
    ],

    "helpful": [
        "Focus on delivering immediate value.",
        "Use structured bullet points where appropriate.",
        "Keep explanations practical and applicable.",
        "Avoid personal storytelling unless relevant.",
        "Maintain a supportive and generous tone.",
        "End with a light invitation to explore or apply the resource."
    ]
}


class LearningSlots(BaseModel):
    hook: str = Field(
        description="Extract a concise, attention-grabbing statement of one major lesson learned from the anchor file."
    )
    anchor_focus: str = Field(
        description="Summarize the context where this lesson was learned, from the anchor file."
    )
    supporting_points: List[str] = Field(
        description="Include examples or elaborations from related files that reinforce the lesson."
    )
    closing: Optional[str] = Field(
        default=None,
        description="Optional reflection on the broader applicability of this lesson."
    )

class ProblemInsightSlots(BaseModel):
    hook: str = Field(description="Opening line about the problem you had to solve.")
    problem: str = Field(description="Describe the problem in detail from the anchor file.")
    decision: str = Field(description="Key decision made to solve the problem.")
    relations: List[str] = Field(description="Related files that show the problem or system response.")
    close: Optional[str] = Field(description="Optional reflection on systemic insights.")

class DesignDecisionSlots(BaseModel):
    hook: str = Field(description="A design decision I'm glad I made")
    decision: str = Field(description="The main design decision in the anchor")
    relations: List[str] = Field(description="Related decisions from other files")
    close: Optional[str] = Field(description="Closing reflection or lesson")

class DocumentationSlots(BaseModel):
    hook: str = Field(description="Tiny system doc")
    anchor_summary: str = Field(description="Summary of the anchor context")
    relations: List[str] = Field(description="Related file context")
    close: Optional[str] = Field(description="Optional closing note")

class ReflectionSlots(BaseModel):
    hook: str = Field(description="Building this reminded me of something")
    lesson: str = Field(description="Lessons extracted from the anchor")
    relations: List[str] = Field(description="Problems or challenges from related files")
    close: Optional[str] = Field(description="Reflection about progress or system insights")

class ResourceSharingSlots(BaseModel):
    hook: str = Field(description="If you're working with similar tools, this might help")
    tools: str = Field(description="Tools or frameworks used in the anchor")
    resources: Optional[str] = Field(description="Learning resources or links from the anchor")
    relations: List[str] = Field(description="Supporting context from related files")
    close: Optional[str] = Field(description="Closing note about sharing resources")

class SystemPatternSlots(BaseModel):
    hook: str = Field(description="A pattern I'm noticing in my codebase")
    anchor_signal: str = Field(description="Key decision or signal from anchor")
    relations: List[str] = Field(description="Confirming patterns in related files")
    close: Optional[str] = Field(description="Reflection about repeated patterns")

class QuestionPromptSlots(BaseModel):
    hook: str = Field(description="Quick question")
    question: str = Field(description="Question derived from anchor context")
    decision: str = Field(description="Key decision context")
    relations: List[str] = Field(description="Related context from other files")
    close: Optional[str] = Field(description="Curiosity or call for feedback")

class FallbackSlots(BaseModel):
    hook: str = Field(description="From my codebase today")
    anchor_summary: str = Field(description="Anchor summary for fallback")
    relations: List[str] = Field(description="Supporting context from related files")
    close: Optional[str] = Field(description="Closing note for fallback")



INTENT_TO_SLOT_CLASS = {
    "learning": LearningSlots,
    "problem_insight": ProblemInsightSlots,
    "design_decision": DesignDecisionSlots,
    "documentation": DocumentationSlots,
    "reflection": ReflectionSlots,
    "resource_sharing": ResourceSharingSlots,
    "system_pattern": SystemPatternSlots,
    "question_prompt": QuestionPromptSlots,
    "fallback": FallbackSlots}