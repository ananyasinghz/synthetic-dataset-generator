# generators/text_generator.py
import os
import re
import time
import math
import yaml
import logging
import unicodedata
from difflib import SequenceMatcher
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from dotenv import load_dotenv
from huggingface_hub import InferenceClient

# Try to import textstat for better readability scoring
try:
    import textstat
    HAS_TEXTSTAT = True
except ImportError:
    HAS_TEXTSTAT = False

# ---------- Logging setup ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

load_dotenv()  # loads HF_API_KEY if you put it in .env
HF_TOKEN = os.getenv("HF_API_KEY")

# ---------- Config handling ----------
@dataclass
class Config:
    models: List[str]
    chat_models: List[str]
    scoring: Dict[str, float]
    similarity_threshold: float
    temperature: float
    top_p: float
    min_score: float
    max_retries: int = 5

def load_config(path: str = "config.yaml") -> Optional[Config]:
    """Load config from YAML file. Falls back to defaults if file doesn't exist."""
    try:
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        
        gen = data.get("generation", {})
        return Config(
            models=data.get("models", []),
            chat_models=data.get("chat_models", []),
            scoring=data.get("scoring", {}),
            similarity_threshold=gen.get("similarity_threshold", 0.85),
            temperature=gen.get("temperature", 0.95),
            top_p=gen.get("top_p", 0.95),
            min_score=gen.get("min_score", 0.55),
            max_retries=gen.get("max_retries", 5),
        )
    except FileNotFoundError:
        logging.warning(f"Config file {path} not found, using defaults")
        return None
    except Exception as e:
        logging.warning(f"Error loading config: {e}, using defaults")
        return None

# Load config or use defaults
CONFIG = load_config()

# Default model candidates and scoring weights
if CONFIG and CONFIG.models:
    MODEL_CANDIDATES = CONFIG.models
else:
    MODEL_CANDIDATES = [
        "mistralai/Mistral-7B-Instruct-v0.3",
        "meta-llama/Meta-Llama-3-8B-Instruct",
        "Qwen/Qwen2.5-7B-Instruct",
        "TinyLlama/TinyLlama-1.1B-Chat-v1.0",  # last-resort fallback
    ]

if CONFIG and CONFIG.chat_models:
    CHAT_MODELS = CONFIG.chat_models
else:
    CHAT_MODELS = [
        "meta-llama/Meta-Llama-3-8B-Instruct",
        "mistralai/Mistral-7B-Instruct-v0.3",
        "Qwen/Qwen2.5-7B-Instruct",
        "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    ]

# Scoring weights with config fallback
SCORING_WEIGHTS = CONFIG.scoring if CONFIG else {
    "topicality_weight": 0.35,
    "length_weight": 0.20,
    "readability_weight": 0.20,
    "fluency_weight": 0.15,
    "uniqueness_weight": 0.10
}

# Generation params with config fallback
SIMILARITY_THRESHOLD = CONFIG.similarity_threshold if CONFIG else 0.85
TEMPERATURE = CONFIG.temperature if CONFIG else 0.95
TOP_P = CONFIG.top_p if CONFIG else 0.95
MIN_SCORE = CONFIG.min_score if CONFIG else 0.55
MAX_RETRIES = CONFIG.max_retries if CONFIG else 5

# ---------- Text utilities ----------

_PUNCTUATION = r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"""
_STOPLIKE = {
    "the","and","for","that","with","this","from","into","over","under","while","where",
    "such","than","then","them","they","have","has","had","are","was","were","will","shall",
    "can","could","should","would","may","might","must","not","but","also","when","which",
    "using","used","use","via","per","each","every","more","most","few","some","any","all",
    "into","onto","within","about","between","across","against","above","below","their",
    "its","it","his","her","our","your","my","as","of","in","on","to","by","at","or","an","a"
}

def _normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()

def _strip_numbering(text: str) -> str:
    # Remove leading list markers like "1.", "#1:", "- ", "• " etc.
    return re.sub(r'^\s*(?:[#\-•\u2022]|\(?\d+\)?[.)\:])\s*', '', text)

def _basic_stem(token: str) -> str:
    # Ultra-light stemming to stabilize keyword overlap
    for suf in ("ing","edly","edly","ed","es","s"):
        if token.endswith(suf) and len(token) > len(suf)+2:
            return token[: -len(suf)]
    return token

def _keywords(s: str) -> List[str]:
    s = s.lower()
    s = s.translate(str.maketrans("", "", _PUNCTUATION))
    toks = [t for t in s.split() if t and t not in _STOPLIKE]
    return [_basic_stem(t) for t in toks]

def _ends_with_sentence_punct(s: str) -> bool:
    return bool(s) and s[-1] in ".!?"

def _ensure_sentence_ending(s: str) -> str:
    return s if _ends_with_sentence_punct(s) else s + "."

def _is_truncated(s: str) -> bool:
    # crude truncation artifacts
    return s.endswith(("..", "...")) or " semaph" in s.lower() or s.strip().endswith(",")

def _clean_text(raw: str) -> str:
    # Normalize unicode, remove leading numbering, strip quotes, normalize spaces
    text = unicodedata.normalize("NFKC", str(raw or ""))
    text = _strip_numbering(text.strip().strip('"').strip("'"))
    text = _normalize_space(text)
    # Drop trailing unmatched quotes or backticks
    text = text.rstrip('"\''"`")
    return text

# ---------- Readability & scoring helpers ----------

_VOWELS = set("aeiouy")

def _count_syllables(word: str) -> int:
    w = re.sub(r'[^a-z]', '', word.lower())
    if not w:
        return 1
    count = 0
    prev_v = False
    for ch in w:
        is_v = ch in _VOWELS
        if is_v and not prev_v:
            count += 1
        prev_v = is_v
    # Silent 'e'
    if w.endswith("e") and count > 1:
        count -= 1
    return max(count, 1)

def _flesch_proxy(sentence: str) -> float:
    # Flesch Reading Ease proxy (single sentence)
    words = [w for w in re.findall(r"[A-Za-z]+", sentence)]
    if not words:
        return 0.0
    syllables = sum(_count_syllables(w) for w in words)
    w_count = len(words)
    # Flesch RE = 206.835 − 1.015*(words/sentences) − 84.6*(syllables/words)
    # sentences=1 here
    score = 206.835 - 1.015 * w_count - 84.6 * (syllables / max(w_count, 1))
    # Normalize to 0..1 (typical range approx -50..120)
    return max(0.0, min(1.0, (score + 50) / 170.0))

def _readability_score(text: str) -> float:
    """Use textstat if available, otherwise fallback to proxy."""
    if HAS_TEXTSTAT:
        try:
            score = textstat.flesch_reading_ease(text)
            return max(0.0, min(1.0, score / 100))
        except Exception:
            pass
    return _flesch_proxy(text)

def _length_fitness(sentence: str, lo: int = 8, hi: int = 28) -> float:
    n = len(sentence.split())
    if n <= 3:
        return 0.0
    if n < lo:
        return max(0.0, (n - 3) / (lo - 3)) * 0.75
    if n > hi:
        # gentle penalty past hi; down to ~0.5 by 60 words
        return max(0.5, 1.0 - (n - hi) / 64.0)
    return 1.0

def _topicality(sentence: str, prompt: str) -> float:
    ks = set(_keywords(sentence))
    kp = set(_keywords(prompt))
    if not ks or not kp:
        return 0.0
    overlap = len(ks & kp)
    denom = len(kp)
    # Emphasize having at least a few shared technical terms
    return max(0.0, min(1.0, overlap / max(3, denom * 0.5)))

def _fluency(sentence: str) -> float:
    s = sentence.strip()
    good_cap = s[:1].isupper()
    good_end = _ends_with_sentence_punct(s)
    no_doubles = "  " not in s
    no_trunc = not _is_truncated(s)
    # light heuristics weight
    score = 0.0
    score += 0.3 if good_cap else 0.0
    score += 0.3 if good_end else 0.0
    score += 0.2 if no_doubles else 0.0
    score += 0.2 if no_trunc else 0.0
    return score

def _max_similarity(candidate: str, accepted: List[str]) -> float:
    if not accepted:
        return 0.0
    cand = candidate.lower()
    # Compare against normalized accepted strings
    sims = [
        SequenceMatcher(a=cand, b=a.lower()).ratio()
        for a in accepted
    ]
    return max(sims or [0.0])

def _keyword_overlap_ratio(text1: str, text2: str) -> float:
    """Calculate keyword overlap ratio for diversity checking."""
    ks1 = set(_keywords(text1))
    ks2 = set(_keywords(text2))
    if not ks1 or not ks2:
        return 0.0
    intersection = len(ks1 & ks2)
    union = len(ks1 | ks2)
    return intersection / union if union > 0 else 0.0

def _is_too_similar_semantically(candidate: str, accepted: List[str], threshold: float = 0.7) -> bool:
    """Check if candidate is too similar to any accepted text based on keyword overlap."""
    for prev in accepted:
        if _keyword_overlap_ratio(candidate, prev) > threshold:
            return True
    return False

def _score_sentence(sentence: str, prompt: str, accepted: List[str]) -> float:
    """
    Composite score in [0,1] combining multiple factors with configurable weights.
    """
    s = _normalize_space(sentence)
    topical = _topicality(s, prompt)          # 0..1
    lengthfit = _length_fitness(s)            # 0..1
    read = _readability_score(s)              # 0..1
    flu = _fluency(s)                         # 0..1
    sim = _max_similarity(s, accepted)        # 0..1
    uniq = 1.0 - sim                          # 0..1

    score = (
        SCORING_WEIGHTS.get("topicality_weight", 0.35) * topical +
        SCORING_WEIGHTS.get("length_weight", 0.20) * lengthfit +
        SCORING_WEIGHTS.get("readability_weight", 0.20) * read +
        SCORING_WEIGHTS.get("fluency_weight", 0.15) * flu +
        SCORING_WEIGHTS.get("uniqueness_weight", 0.10) * uniq
    )
    return round(max(0.0, min(1.0, score)), 3)

# ---------- Generation ----------

_SYSTEM_HINT = (
    "You are an expert technical writer. "
    "When asked to produce data points, you must return exactly one distinct, self-contained sentence. "
    "Do NOT number or list multiple items. Do NOT include prefixes like '1.' or '-'. "
    "Each sentence must focus on a different aspect of the topic. "
    "The sentence should be factually correct, domain-relevant, and concise (8–28 words)."
)

def _single_call(client: InferenceClient, model: str, user_prompt: str, max_new_tokens: int, retry_num: int = 0) -> str:
    # Craft a strict instruction to elicit exactly one sentence
    prompt_i = (
        f"{_SYSTEM_HINT}\n\n"
        f"Task: {user_prompt}\n\n"
        "Return only one complete sentence. No numbering. No bullet points."
    )

    attempts = 0
    while attempts < MAX_RETRIES:
        try:
            if model in CHAT_MODELS:
                out = client.chat_completion(
                    messages=[{"role": "system", "content": _SYSTEM_HINT},
                              {"role": "user", "content": prompt_i}],
                    max_tokens=max_new_tokens,
                    temperature=TEMPERATURE,
                    top_p=TOP_P
                )
                return out.choices[0].message["content"]
            else:
                return client.text_generation(
                    prompt_i,
                    max_new_tokens=max_new_tokens,
                    temperature=TEMPERATURE,
                    top_p=TOP_P,
                    repetition_penalty=1.1,
                    do_sample=True,
                    return_full_text=False
                )
        except Exception as e:
            attempts += 1
            # Exponential backoff
            wait = min(2.0, 0.2 * (2 ** attempts))
            logging.warning(
                f"Retry {attempts}/{MAX_RETRIES} for {model} after error: {type(e).__name__}: {e}. Waiting {wait:.2f}s"
            )
            time.sleep(wait)
            
            if attempts >= MAX_RETRIES:
                raise RuntimeError(f"{model} failed after {MAX_RETRIES} retries: {e}")

def generate_text_samples(
    prompt: str,
    num_samples: int = 5,
    max_new_tokens: int = 96,
    per_model_timeout: int = 60
) -> Dict[str, any]:
    """
    Returns a dict: {"results": [{"text": str, "score": float}, ...], "errors": [...]}
    - Forces one sentence per generation
    - Removes near-duplicates and semantic duplicates
    - Scores quality with a composite metric
    """
    if not HF_TOKEN:
        return {
            "results": [],
            "errors": [{"model": "ALL", "error_type": "AuthError", "message": "HF_API_KEY env var not set"}]
        }

    errors = []
    results = []
    accepted_texts: List[str] = []
    
    # Cap attempts to avoid infinite loops if model is stubborn
    max_attempts = max(8, int(num_samples) * 6)

    for model in MODEL_CANDIDATES:
        try:
            client = InferenceClient(model=model, token=HF_TOKEN, timeout=per_model_timeout)
            attempts = 0

            while len(results) < int(num_samples) and attempts < max_attempts:
                attempts += 1
                try:
                    raw = _single_call(client, model, prompt, max_new_tokens)
                except Exception as inner_e:
                    errors.append({
                        "model": model,
                        "error_type": type(inner_e).__name__,
                        "message": str(inner_e)
                    })
                    continue

                cleaned = _ensure_sentence_ending(_clean_text(raw))

                # Filter obvious junk/short/truncated
                if len(cleaned.split()) < 5 or _is_truncated(cleaned):
                    continue

                # De-dup by strong character similarity
                if _max_similarity(cleaned, accepted_texts) >= SIMILARITY_THRESHOLD:
                    continue
                
                # Check semantic similarity via keyword overlap
                if _is_too_similar_semantically(cleaned, accepted_texts, threshold=0.7):
                    continue

                # Score and filter by minimum score
                score = _score_sentence(cleaned, prompt, accepted_texts)
                if score < MIN_SCORE:
                    continue

                # Accept the sentence
                accepted_texts.append(cleaned)
                results.append({"text": cleaned, "score": score})

            # If we got enough samples, we're done
            if len(results) >= int(num_samples):
                break

        except Exception as e:
            errors.append({
                "model": model,
                "error_type": type(e).__name__,
                "message": str(e)
            })
            logging.error(f"Model {model} failed completely: {e}")
            # try next model

    if not results and errors:
        # Return at least one error result for user feedback
        return {
            "results": [{"text": f"Error: All models failed. Last error: {errors[-1]['message']}", "score": 0.0}],
            "errors": errors
        }
    
    return {"results": results, "errors": errors}