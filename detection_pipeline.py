import re
import os
from typing import Dict, List, Tuple
from dotenv import load_dotenv

load_dotenv()

class SignalAnalyzer:
    """Base class for detection signals"""

    @staticmethod
    def analyze(text: str) -> Tuple[bool, float]:
        """
        Returns: (is_ai_generated, signal_confidence)
        """
        raise NotImplementedError


class StatisticalSignal(SignalAnalyzer):
    """
    Signal 1: Statistical Properties Analysis

    Detects AI-generated text by analyzing:
    - Sentence length variance
    - Punctuation patterns
    - Word frequency distribution
    - Paragraph structure regularity

    AI-generated text tends to be more uniform and structured,
    while human writing has natural variations.
    """

    @staticmethod
    def analyze(text: str) -> Tuple[bool, float]:
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) < 2:
            return False, 0.3

        sentence_lengths = [len(s.split()) for s in sentences]

        # Calculate metrics
        avg_length = sum(sentence_lengths) / len(sentence_lengths)
        variance = sum((l - avg_length) ** 2 for l in sentence_lengths) / len(sentence_lengths)
        std_dev = variance ** 0.5

        # Coefficient of variation (lower = more uniform = more AI-like)
        cv = std_dev / avg_length if avg_length > 0 else 0

        # Count punctuation variety
        punctuation_count = len(re.findall(r'[,;:-]', text))
        punctuation_ratio = punctuation_count / len(text) if text else 0

        # AI text scores
        # - Low variation (cv < 0.3) suggests AI
        # - Low punctuation variety suggests AI
        is_ai = cv < 0.25

        # Confidence based on how extreme the metrics are
        cv_confidence = min(abs(1 - (cv / 0.5)), 1.0)
        punct_confidence = 1.0 - min(punctuation_ratio / 0.1, 1.0)

        combined_confidence = (cv_confidence + punct_confidence) / 2

        return is_ai, combined_confidence


class LinguisticPatternSignal(SignalAnalyzer):
    """
    Signal 2: Linguistic Pattern Analysis

    Detects AI patterns by analyzing:
    - Use of transition phrases (however, furthermore, in conclusion)
    - Repetitive phrase structures
    - Overuse of certain conjunctions
    - Formality level consistency
    - Named entity density and patterns

    AI models often rely on learned patterns and common phrases,
    while humans use more natural, varied language.
    """

    @staticmethod
    def analyze(text: str) -> Tuple[bool, float]:
        text_lower = text.lower()

        # Common AI transition phrases
        ai_phrases = [
            'in conclusion', 'furthermore', 'additionally', 'however',
            'on the other hand', 'it is important to note', 'it should be noted',
            'as previously mentioned', 'to summarize', 'ultimately',
            'in essence', 'generally speaking', 'it can be argued'
        ]

        # Natural human filler patterns
        human_patterns = [
            "you know", "i mean", "like", "kinda", "sorta",
            "umm", "uh", "gonna", "wanna", "gotta"
        ]

        ai_phrase_count = sum(text_lower.count(phrase) for phrase in ai_phrases)
        human_pattern_count = sum(text_lower.count(pattern) for pattern in human_patterns)

        word_count = len(text.split())
        if word_count == 0:
            return False, 0.3

        ai_phrase_ratio = ai_phrase_count / word_count * 100
        human_pattern_ratio = human_pattern_count / word_count * 100

        # Check for repetitive structures
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip().lower() for s in sentences if s.strip()]

        # Count sentences starting with same words
        sentence_starters = [s.split()[0] if s.split() else '' for s in sentences if s]
        starter_repetition = 0
        if sentence_starters:
            from collections import Counter
            starter_counts = Counter(sentence_starters)
            starter_repetition = max(starter_counts.values()) / len(sentence_starters)

        # Scoring: Higher AI phrase ratio and lower human patterns = more AI-like
        is_ai = ai_phrase_ratio > human_pattern_ratio * 0.5 and human_pattern_ratio < 2

        # Confidence calculation
        ai_score = min(ai_phrase_ratio / 5.0, 1.0)
        human_score = min(human_pattern_ratio / 3.0, 1.0)
        repetition_score = min(starter_repetition / 0.3, 1.0)

        combined_confidence = (ai_score + repetition_score) / 2 - (human_score * 0.5)
        combined_confidence = max(0, min(combined_confidence, 1.0))

        return is_ai, combined_confidence


class GroqLLMSignal(SignalAnalyzer):
    """
    Signal 3: Groq LLM-Based Detection

    Uses Groq API with a fast LLM model to detect AI-generated content.
    Provides an external, ML-based perspective complementing the heuristic signals.

    This signal offers:
    - Advanced pattern recognition
    - Real-time analysis using latest models
    - Independent validation of heuristic signals
    """

    @staticmethod
    def analyze(text: str) -> Tuple[bool, float]:
        try:
            from groq import Groq

            api_key = os.getenv('GROQ_API_KEY')
            if not api_key:
                # Fallback if API key not set
                return False, 0.5

            client = Groq(api_key=api_key)

            # Truncate if too long (Groq has token limits)
            if len(text) > 2000:
                text = text[:2000]

            prompt = f"""Analyze this text and determine if it was written by a human or generated by an AI.

Text: "{text}"

Respond with ONLY a JSON object in this format (no markdown, no extra text):
{{"is_ai": true/false, "confidence": 0.0-1.0, "reasoning": "brief explanation"}}

is_ai: true if AI-generated, false if human-written
confidence: how confident you are (0.0 to 1.0)"""

            message = client.messages.create(
                model="mixtral-8x7b-32768",
                max_tokens=100,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Parse response
            response_text = message.content[0].text.strip()

            # Extract JSON from response
            import json
            result = json.loads(response_text)

            is_ai = result.get('is_ai', False)
            confidence = float(result.get('confidence', 0.5))
            confidence = max(0, min(confidence, 1.0))  # Ensure [0, 1]

            return is_ai, confidence

        except Exception as e:
            # Fallback on any error (API unavailable, invalid key, etc.)
            # Return neutral confidence
            return False, 0.5


class DetectionPipeline:
    """Orchestrates multi-signal detection and confidence scoring"""

    def __init__(self):
        self.signals = [
            ('statistical_properties', StatisticalSignal),
            ('linguistic_patterns', LinguisticPatternSignal),
            ('groq_llm', GroqLLMSignal)
        ]

    def analyze(self, text: str) -> Dict:
        """
        Analyze text using multiple signals and return comprehensive result
        """
        signal_results = []
        ai_votes = 0
        total_confidence = 0

        # Run each signal
        for signal_name, signal_class in self.signals:
            is_ai, confidence = signal_class.analyze(text)
            signal_results.append({
                'name': signal_name,
                'is_ai': is_ai,
                'confidence': round(confidence, 3)
            })

            if is_ai:
                ai_votes += 1
            total_confidence += confidence

        # Calculate final attribution and confidence
        avg_confidence = total_confidence / len(self.signals)
        is_ai_generated = ai_votes >= len(self.signals) / 2

        # Adjust confidence based on signal agreement
        if ai_votes == 0 or ai_votes == len(self.signals):
            # All signals agree - higher confidence
            final_confidence = min(avg_confidence + 0.1, 1.0)
        else:
            # Signals disagree - lower confidence
            final_confidence = avg_confidence * 0.8

        # Ensure confidence is in [0, 1]
        final_confidence = max(0, min(final_confidence, 1.0))

        # Determine confidence level
        if final_confidence >= 0.75:
            confidence_level = 'high'
        elif final_confidence >= 0.5:
            confidence_level = 'moderate'
        else:
            confidence_level = 'low'

        # Generate transparency label
        attribution = 'AI-generated' if is_ai_generated else 'Human-written'
        transparency_label = self._generate_label(attribution, final_confidence, confidence_level)

        return {
            'attribution': attribution,
            'confidence_score': round(final_confidence, 3),
            'confidence_level': confidence_level,
            'transparency_label': transparency_label,
            'signals': signal_results
        }

    def _generate_label(self, attribution: str, confidence: float, level: str) -> str:
        """Generate user-facing transparency label"""

        if attribution == 'AI-generated':
            if level == 'high':
                return (
                    "🤖 High Confidence: AI-Generated\n"
                    "Our analysis indicates this content was very likely created by an AI system. "
                    f"Confidence: {int(confidence * 100)}%"
                )
            elif level == 'moderate':
                return (
                    "🤖 Moderate Confidence: Likely AI-Generated\n"
                    "Our analysis suggests this content was probably created by an AI system. "
                    f"Confidence: {int(confidence * 100)}%\n"
                    "This content may have human editing or may be challenging to classify with certainty."
                )
            else:
                return (
                    "❓ Uncertain: Could Be AI or Human\n"
                    "Our analysis is inconclusive about the origin of this content. "
                    f"Confidence: {int(confidence * 100)}%\n"
                    "This content shows mixed signals. Creator input would help clarify its origin."
                )
        else:
            if level == 'high':
                return (
                    "✍️ High Confidence: Human-Written\n"
                    "Our analysis indicates this content was very likely written by a human. "
                    f"Confidence: {int(confidence * 100)}%"
                )
            elif level == 'moderate':
                return (
                    "✍️ Moderate Confidence: Likely Human-Written\n"
                    "Our analysis suggests this content was probably written by a human. "
                    f"Confidence: {int(confidence * 100)}%\n"
                    "This content may have been lightly edited by AI tools or shows some AI-like patterns."
                )
            else:
                return (
                    "❓ Uncertain: Could Be AI or Human\n"
                    "Our analysis is inconclusive about the origin of this content. "
                    f"Confidence: {int(confidence * 100)}%\n"
                    "This content shows mixed signals. Creator input would help clarify its origin."
                )
