# Provenance Guard - Quick Start Guide

## Installation & Setup (2 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the server
python app.py

# Server will run on http://localhost:5000
```

## Test the System (1 minute)

```bash
# In another terminal, run the full test suite
python test_api.py
```

Expected output: **ALL TESTS PASSED** ✓

## Try It Out (API Examples)

### Example 1: Submit AI-Generated Content

```bash
curl -X POST http://localhost:5000/submit \
  -H "Content-Type: application/json" \
  -d '{
    "content": "In conclusion, the rapid advancement of artificial intelligence represents both unprecedented opportunities and significant challenges for society. Furthermore, it is important to note that stakeholders must carefully consider the implications.",
    "creator_id": "user_123"
  }'
```

**Response:**
```json
{
  "attribution": "AI-generated",
  "confidence_score": 0.65,
  "confidence_level": "moderate",
  "transparency_label": "🤖 Moderate Confidence: Likely AI-Generated...",
  "status": "approved"
}
```

### Example 2: Submit Human-Written Content

```bash
curl -X POST http://localhost:5000/submit \
  -H "Content-Type: application/json" \
  -d '{
    "content": "You know, I was just thinking about how the weather has been crazy lately. Like, one day its sunny and the next day you get this huge storm. Anyway, I found it pretty interesting, you know?",
    "creator_id": "user_456"
  }'
```

**Response:**
```json
{
  "attribution": "Human-written",
  "confidence_score": 0.72,
  "confidence_level": "high",
  "transparency_label": "✍️ High Confidence: Human-Written...",
  "status": "approved"
}
```

### Example 3: Appeal a Decision

```bash
curl -X POST http://localhost:5000/appeal \
  -H "Content-Type: application/json" \
  -d '{
    "content_id": "content_1234567890",
    "creator_id": "user_123",
    "reasoning": "I wrote this content myself. The system is incorrect."
  }'
```

### Example 4: View Audit Log

```bash
curl http://localhost:5000/log?limit=5
```

---

## Project Files

| File | Purpose |
|------|---------|
| `app.py` | Main Flask application & API routes |
| `detection_pipeline.py` | AI/Human detection with 2 signals |
| `audit_logger.py` | Structured logging system |
| `appeal_handler.py` | Appeal workflow management |
| `test_api.py` | Complete test suite |
| `README.md` | Full API documentation |
| `planning.md` | Design decisions & architecture |
| `IMPLEMENTATION.md` | Implementation details |

---

## What's Implemented

### ✅ 1. Content Submission Endpoint
- `POST /submit` - Analyze text content
- Returns: attribution, confidence score, transparency label
- Input validation & error handling

### ✅ 2. Multi-Signal Detection
- **Signal 1:** Statistical Properties (sentence variance, punctuation)
- **Signal 2:** Linguistic Patterns (phrases, filler words, repetition)
- Signal agreement increases confidence
- Signal disagreement indicates uncertainty

### ✅ 3. Confidence Scoring
- Numeric score (0-1) reflecting genuine uncertainty
- 0.51 and 0.95 produce meaningfully different labels
- Three confidence levels: high (0.75+), moderate (0.5-0.75), low (<0.5)

### ✅ 4. Transparency Labels
**Variant 1 (High AI):**
```
🤖 High Confidence: AI-Generated
Our analysis indicates this content was very likely created by an AI system. Confidence: 87%
```

**Variant 2 (High Human):**
```
✍️ High Confidence: Human-Written
Our analysis indicates this content was very likely written by a human. Confidence: 92%
```

**Variant 3 (Uncertain):**
```
❓ Uncertain: Could Be AI or Human
Our analysis is inconclusive about the origin of this content. Confidence: 48%
This content shows mixed signals. Creator input would help clarify its origin.
```

### ✅ 5. Appeals Workflow
- `POST /appeal` - Submit appeal with reasoning
- Logs appeal alongside original decision
- Updates content status to "under_review"
- Ready for human reviewer assessment

### ✅ 6. Rate Limiting
- `/submit`: 10 per minute (50 per hour)
- `/appeal`: 5 per hour
- Protects system resources
- Returns 429 when exceeded

### ✅ 7. Audit Logging
- `GET /log` - View audit trail
- Logs all attribution decisions
- Logs all appeals
- Includes confidence scores & signals used
- JSON format (human-readable)

---

## Test Results

All 8 test suites passing:

```
TEST 1: Health Check ............................ PASS
TEST 2: High-Confidence AI-Generated ........... PASS
TEST 3: High-Confidence Human-Written ......... PASS
TEST 4: Uncertain Content (Mixed Signals) .... PASS
TEST 5: Appeals Workflow ....................... PASS
TEST 6: Audit Log ............................. PASS
TEST 7: Rate Limiting ......................... PASS
TEST 8: Input Validation ...................... PASS

ALL TESTS PASSED ✓
```

---

## How the Detection Works

### Example: "In conclusion, furthermore, the analysis suggests..."

**Signal 1: Statistical Properties**
- Low sentence variation (uniform structure)
- Consistent punctuation patterns
- Result: Likely AI (confidence: 0.63)

**Signal 2: Linguistic Patterns**
- Multiple AI transition phrases ("in conclusion", "furthermore")
- Formal language patterns
- Few human filler words
- Result: Likely AI (confidence: 0.92)

**Final Decision**
- Both signals agree → AI-generated
- Average confidence: (0.63 + 0.92) / 2 = 0.775
- Add signal agreement bonus: 0.775 + 0.1 = 0.875
- Cap at 1.0: **0.87 confidence (HIGH CONFIDENCE)**

---

## Understanding Confidence Scores

| Score | Meaning | Label |
|-------|---------|-------|
| 0.95+ | Very certain it's AI | 🤖 High Confidence: AI-Generated |
| 0.80 | Confident it's AI | 🤖 High Confidence: AI-Generated |
| 0.65 | Likely AI but some doubt | 🤖 Moderate: Likely AI-Generated |
| 0.51 | Barely leaning toward AI | 🤖 Moderate: Likely AI-Generated |
| 0.50 | Exactly balanced | ❓ Uncertain: Could Be Either |
| 0.49 | Barely leaning human | ✍️ Moderate: Likely Human-Written |
| 0.35 | Likely human but unclear | ❓ Uncertain: Could Be Either |
| 0.20 | Confident it's human | ✍️ High Confidence: Human-Written |
| 0.05 | Very certain it's human | ✍️ High Confidence: Human-Written |

---

## Key Advantages

1. **Multi-signal detection** - More robust than single-signal systems
2. **Honest confidence** - Scores reflect actual uncertainty
3. **User-friendly labels** - Non-technical language
4. **Appeals workflow** - Respects creator input
5. **Full audit trail** - Transparency and accountability
6. **Rate limiting** - Protects system resources
7. **Production-ready** - Error handling, validation, logging

---

## Common Questions

**Q: How accurate is the system?**
A: The system uses heuristic signals that work well for obvious cases (clearly AI vs clearly human). For edited or ambiguous content, the system correctly shows low confidence and invites creator input.

**Q: Can creators cheat the system?**
A: The two signals are independent and capture different aspects. Fooling one signal means changing the text substantially, which would fool the other signal.

**Q: What happens after an appeal?**
A: The appeal is logged with the original decision. A human reviewer would assess both before making a final call.

**Q: What if I disagree with the confidence score?**
A: That's the point of the appeals workflow - submit your reasoning and a human can make the final decision.

---

## Next Steps

1. **For Development:**
   - Explore the code in `detection_pipeline.py`
   - Study the test cases in `test_api.py`
   - Read `planning.md` for design decisions

2. **For Deployment:**
   - Deploy to production server
   - Connect to content platform
   - Monitor audit logs for patterns

3. **For Improvement:**
   - Train ML models with labeled data
   - Integrate external AI detection APIs
   - Add dashboard for reviewers

---

## Support

For detailed information, see:
- **API Docs:** README.md
- **Architecture:** planning.md
- **Implementation Details:** IMPLEMENTATION.md
- **Code:** app.py, detection_pipeline.py, audit_logger.py, appeal_handler.py

---

**Ready to use!** Start with `python app.py` and explore the endpoints.
