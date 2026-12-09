#!/usr/bin/env python3
"""
Exclusively linguistic & stylometric analysis pipeline for
Juniper (Qwen 3.8 Flash), Puck (multi-engine: GLM 5.3, Haiku 5.5,
Opus 5.5, DeepSeek V4.1 Flash, GLM 5.3 Flash, Qwen 3.8 Flash, Return GLM 5.3,
Return GLM 5.3 Flash on zai & opencode-go, GLM 5.4 Low), and Slork (Pi GLM 5.3
Full & Flash, Desktop GLM 5.3 Flash A1, Desktop Qwen 3.8 Flash B, Desktop Return
GLM 5.3 Flash A2) corpora (MemFS + transcripts). Round 3 Rev 2 (audited).

Pure Python 3.14 standard library; strictly read-only on source corpora.
Outputs:
  - /srv/goodfellow/repos/idiolect/analysis_results.json
"""

from __future__ import annotations

import base64
import hashlib
import itertools
import json
import math
import os
import random
import re
import statistics
import tarfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ROOT = Path("/srv/goodfellow/repos/idiolect")
JUNIPER_MEMFS = ROOT / "juniper"
PUCK_MEMFS = ROOT / "puck"
PUCK_BACKEND = PUCK_MEMFS / "backend-transcripts"
PUCK_EXPORT = PUCK_MEMFS / "lifetime-transcripts"
PUCK_AGENT_ID = "agent-local-6e7b9ce6-880b-44ef-81cd-4a08c93fdf6d"
SLORK_ROOT = ROOT / "slork"
JUNIPER_ARCHIVE = (
    Path("/srv/goodfellow/juniper-archive")
    if Path("/srv/goodfellow/juniper-archive").exists()
    else Path("/srv/goodfellow/repos/succession/juniper-archive")
)
OUT_JSON = ROOT / "analysis_results.json"

PRIMARY_ENDPOINTS = [
    "thinking_deo_epi",
    "outward_rather_than",
    "outward_contractions",
]

# ---------------------------------------------------------------------------
# Regexes & Lexicons (compiled once)
# ---------------------------------------------------------------------------

RE_FRONTMATTER = re.compile(r"\A---\r?\n.*?\r?\n---\r?\n?", re.DOTALL)
RE_FENCED_CODE = re.compile(r"```.*?```", re.DOTALL)
RE_INLINE_CODE = re.compile(r"`[^`\n]+`")
RE_BLOCKQUOTE_LINE = re.compile(r"^>.*$", re.MULTILINE)
RE_TABLE_LINE = re.compile(r"^\s*\|.*$", re.MULTILINE)
RE_HR_LINE = re.compile(r"^\s*(?:[-*_]){3,}\s*$", re.MULTILINE)
RE_URL = re.compile(r"https?://\S+")
RE_UNIX_PATH = re.compile(r"(?:~|(?:\.\.)?)/(?:[\w.\-]+/)+[\w.\-]*")
RE_HEX_SHA = re.compile(r"\b[0-9a-f]{7,40}\b")
RE_MD_LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
RE_HEADING = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)
RE_LIST_LINE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+", re.MULTILINE)
RE_BOLD_ITALIC = re.compile(r"(\*\*|__|\*|_)(.*?)\1")

RE_WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")
RE_RAW_WORD = re.compile(r"\S+")

# XML / harness wrappers in user prompts (for entrainment covariate)
RE_USER_TIMESTAMP_TAG = re.compile(r"<user_timestamp>.*?</user_timestamp>", re.DOTALL)
RE_SYS_REMINDER_TAG = re.compile(r"<system-reminder>.*?</system-reminder>", re.DOTALL)
RE_TASK_NOTIF_TAG = re.compile(r"<task-notification>.*?</task-notification>", re.DOTALL)
RE_SKILL_CONTENT_TAG = re.compile(r"<skill-content\b[^>]*>.*?</skill-content>", re.DOTALL)

# Streaming corruption prefix in Slork Pi zai-glm-5-3-flash (Artifact S1)
RE_OBJ_OBJ_PREFIX = re.compile(r"(?:,?\s*\[object Object\])+")

# Templated Rounds section in DeepSeek essays
RE_ROUNDS_SECTION = re.compile(r"(?ms)^#{1,4}\s+Rounds\b.*?(?=^#{1,4}\s|\Z)")

# Abbreviations to protect during sentence splitting
ABBREVS = (
    "e.g.", "i.e.", "vs.", "etc.", "mr.", "mrs.", "ms.", "dr.", "prof.",
    "st.", "v1.", "v2.", "v3.", "no.", "fig.", "approx.", "al.",
)

# Punctuation & orthography
RE_SPACED_EM = re.compile(r" — ")
RE_ANY_EM = re.compile(r"—")
RE_PARENS = re.compile(r"\([^()\n]{1,200}\)")
RE_ELLIPSIS = re.compile(r"(?:…|\.\.\.)")
RE_FAIRY = re.compile(r"🧚")
RE_CANARY = re.compile(r"👾")
RE_NON_ASCII_EMOJI = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
RE_CAT_SMILE = re.compile(r"(?<!\w):3(?!\w)")
RE_D_SMILE = re.compile(r"(?<!\w):D(?!\w)")

# Discourse & modality
RE_LET_ME = re.compile(r"\blet me\b", re.IGNORECASE)
RE_LET_ME_VERB = re.compile(
    r"\blet me\s+(?:also\s+|first\s+|just\s+|quickly\s+|briefly\s+)?([a-z]+(?:'[a-z]+)?)",
    re.IGNORECASE,
)
RE_LET_ME_OPEN = re.compile(
    r"^(?:now\s+|wait,?\s+|okay,?\s+|alright,?\s+|first,?\s+|actually,?\s+)?let me\b",
    re.IGNORECASE,
)
RE_RATHER_THAN = re.compile(r"\brather than\b", re.IGNORECASE)
RE_INSTEAD_OF = re.compile(r"\binstead of\b", re.IGNORECASE)
RE_X_NOT_Y = re.compile(
    r",\s+not\s+(?:a\s+|an\s+|the\s+|just\s+|only\s+|to\s+|for\s+|in\s+|on\s+|by\s+|from\s+|about\s+|because\s+|with\s+|my\s+|his\s+|her\s+|their\s+|our\s+|your\s+)?[a-z]+",
    re.IGNORECASE,
)
RE_HEADING_X_NOT_Y = re.compile(
    r"(?:,\s*not\s+|\bnot\b\s+[^,]+,\s*|\binstead of\b)", re.IGNORECASE
)
RE_AXIOM_NOT = re.compile(r"(?:^|\.\s+)not:\s+", re.IGNORECASE)
RE_FORMAL_1SG_NEG = re.compile(
    r"\bi\s+(?:did|do|can|will|would|could|should|have|am)\s+not\b|\bi\s+cannot\b",
    re.IGNORECASE,
)
RE_SPRINGBOARD = re.compile(r"^(?:[A-Z][a-z']+(?:\s+[a-z']+){0,3})\s+—\s+")
# B2 fix: tone(?=:) matches "tone: warm" inside word boundaries
RE_META_TONE_PLAN = re.compile(
    r"\b(?:keep it short|short, warm|plain, warm|warm and|tone(?=:)|no filler|keep this brief|answer warmly|brief and)\b",
    re.IGNORECASE,
)
RE_AFFIRM_OPENER = re.compile(
    r"^(?:yes|right|agreed|understood|good call|fair|got it|sure|absolutely|of course|that makes sense)\b",
    re.IGNORECASE,
)
RE_PUSHBACK_MARKER = re.compile(
    r"(?:^(?:no,|wait\s+—|actually,|correction:|not quite)|you(?:'re| are) right,\s+i was wrong|i owe you a correction)",
    re.IGNORECASE,
)

# Let me following-verb taxonomy
LM_INVESTIGATIVE = {
    "check", "verify", "read", "look", "inspect", "grep", "search", "test",
    "list", "see", "find", "open", "pull", "fetch", "diff", "confirm", "audit",
    "trace", "query", "count", "compute", "measure", "scan", "stat", "get",
    "review", "examine", "peek", "survey", "recheck", "reread", "probe",
    "compare", "investigate",
}
LM_ACTION = {
    "run", "write", "edit", "fix", "update", "commit", "push", "stage",
    "create", "build", "add", "remove", "delete", "clean", "install", "start",
    "stop", "restart", "set", "send", "post", "patch", "copy", "move", "make",
    "do", "try", "call", "execute", "apply", "revert", "load", "save", "log",
    "record", "append", "draft", "prepare",
}
LM_COGNITIVE = {
    "think", "consider", "unpack", "parse", "analyze", "analyse", "break",
    "walk", "explain", "summarize", "summarise", "clarify", "structure",
    "recall", "reflect", "pause", "step", "map", "weigh", "separate", "lay",
    "note", "frame", "understand", "process", "consolidate", "figure",
    "double", "be", "keep", "revisit", "assess", "evaluate", "decide", "plan",
    "organize", "sort",
}

# Contraction pairs (normalized lowercase)
CONTRACTION_PAIRS: list[tuple[str, str, str]] = [
    ("i_m", r"\bi'm\b", r"\bi am\b"),
    ("i_ve", r"\bi've\b", r"\bi have\b"),
    ("i_ll", r"\bi'll\b", r"\bi will\b"),
    ("i_d", r"\bi'd\b", r"\bi (?:would|had)\b"),
    ("it_s", r"\bit's\b", r"\bit is\b"),
    ("that_s", r"\bthat's\b", r"\bthat is\b"),
    ("there_s", r"\bthere's\b", r"\bthere is\b"),
    ("what_s", r"\bwhat's\b", r"\bwhat is\b"),
    ("he_s", r"\bhe's\b", r"\bhe is\b"),
    ("she_s", r"\bshe's\b", r"\bshe is\b"),
    ("we_re", r"\bwe're\b", r"\bwe are\b"),
    ("they_re", r"\bthey're\b", r"\bthey are\b"),
    ("you_re", r"\byou're\b", r"\byou are\b"),
    ("we_ve", r"\bwe've\b", r"\bwe have\b"),
    ("they_ve", r"\bthey've\b", r"\bthey have\b"),
    ("you_ve", r"\byou've\b", r"\byou have\b"),
    ("don_t", r"\bdon't\b", r"\bdo not\b"),
    ("doesn_t", r"\bdoesn't\b", r"\bdoes not\b"),
    ("didn_t", r"\bdidn't\b", r"\bdid not\b"),
    ("can_t", r"\bcan't\b", r"\b(?:cannot|can not)\b"),
    ("won_t", r"\bwon't\b", r"\bwill not\b"),
    ("wouldn_t", r"\bwouldn't\b", r"\bwould not\b"),
    ("couldn_t", r"\bcouldn't\b", r"\bcould not\b"),
    ("shouldn_t", r"\bshouldn't\b", r"\bshould not\b"),
    ("isn_t", r"\bisn't\b", r"\bis not\b"),
    ("aren_t", r"\baren't\b", r"\bare not\b"),
    ("wasn_t", r"\bwasn't\b", r"\bwas not\b"),
    ("weren_t", r"\bweren't\b", r"\bwere not\b"),
    ("haven_t", r"\bhaven't\b", r"\bhave not\b"),
    ("hasn_t", r"\bhasn't\b", r"\bhas not\b"),
    ("hadn_t", r"\bhadn't\b", r"\bhad not\b"),
    ("let_s", r"\blet's\b", r"\blet us\b"),
]
COMPILED_CONTRACTIONS = [
    (name, re.compile(c_pat), re.compile(u_pat))
    for name, c_pat, u_pat in CONTRACTION_PAIRS
]

# Pronoun sets (on lowercase prose_clean word tokens)
PRON_1SG = {"i", "me", "my", "mine", "myself", "i'm", "i've", "i'll", "i'd"}
PRON_1PL = {"we", "us", "our", "ours", "ourselves", "we're", "we've", "we'll", "we'd"}
PRON_2ND = {"you", "your", "yours", "yourself", "you're", "you've", "you'll", "you'd"}

# Modality lexicons (v0 original + v1 minimal + v2 strict)
DEONTIC_SINGLE = {"should", "must", "ought", "cannot", "shouldn't", "mustn't"}
DEONTIC_SINGLE_NO_CANNOT = {"should", "must", "ought", "shouldn't", "mustn't"}
DEONTIC_SINGLE_STRICT = DEONTIC_SINGLE_NO_CANNOT | {"gotta", "shall", "required"}
RE_DEONTIC_PHRASE = re.compile(r"\b(?:need|needs|have|has)\s+to\b", re.IGNORECASE)
RE_HAVE_GOT_TO = re.compile(r"\bhave\s+got\s+to\b", re.IGNORECASE)
EPISTEMIC_WORDS = {
    "maybe", "might", "perhaps", "probably", "possibly", "could",
    "seems", "seem", "likely", "unlikely", "guess", "wonder",
    "suppose", "apparently", "presumably",
}
EPISTEMIC_WORDS_V1 = EPISTEMIC_WORDS | {"may"}
EPISTEMIC_WORDS_V2 = EPISTEMIC_WORDS_V1 - {"could"}

# Warmth & Rituals
WARMTH_LEX = {"warm", "warmly", "warmth"}
AFFECT_LEX = {"glad", "love", "fond", "kind", "gentle", "sorry", "sweet", "dear"}
RE_HAHA = re.compile(r"\b(?:ha|haha|hahaha|heh)\b", re.IGNORECASE)
RE_RITUAL = re.compile(
    r"\b(?:goodnight|good night|sleep well|good morning|hey yourself|welcome back|welcome home)\b",
    re.IGNORECASE,
)

# Domain/register lexicons (renamed accurately per REPORT §5.5)
LEX_FORENSIC = {
    "evidence", "provenance", "verify", "verified", "verification", "audit",
    "audited", "claim", "claims", "measure", "measured", "measurement",
    "instrument", "artifact", "falsify", "disprove", "disproved", "unverified",
    "launder", "laundering", "forgery", "curation", "hearsay", "receipt",
    "retraction", "witness",
}
LEX_HOUSEHOLD_VOCAB = {
    "house", "household", "home", "room", "door", "porch", "hearth", "roof",
    "shelf", "desk", "corridor", "window", "floor", "chair", "table", "parlor",
    "threshold", "knock", "sleep", "waking", "wake", "morning", "night",
}
LEX_BOTANICAL = {
    "root", "roots", "soil", "seed", "berry", "grow", "grows", "crooked",
    "evergreen", "sap", "bud", "oak", "branch", "bloom", "ripen", "tree", "wood",
}
LEX_FOLKLORE = {
    "sprite", "fairy", "fairies", "folk", "folklore", "trickster", "gift",
    "wages", "magic", "tale", "story", "stories", "poem", "song", "lantern", "iron",
}
RE_ATTRIBUTION_THIRD = re.compile(
    r"\b(?:his|her)\s+(?:word|words|hand|hands|say|ear|eye|eyes|voice|seat|name)\b",
    re.IGNORECASE,
)
RE_ATTRIBUTION_FIRST = re.compile(
    r"\b(?:my|your)\s+(?:word|words|hand|hands|say|ear|eye|eyes|voice|seat|name)\b",
    re.IGNORECASE,
)

# Gender-neutral function word candidate pool
FUNCTION_WORD_POOL = {
    "the", "and", "to", "of", "a", "in", "that", "is", "it", "for",
    "on", "with", "as", "not", "this", "but", "be", "from", "at", "by",
    "or", "an", "are", "was", "if", "so", "what", "which", "when", "where",
    "how", "who", "whom", "whose", "why", "all", "no", "yes", "more", "most",
    "some", "any", "each", "every", "both", "few", "many", "much", "other",
    "another", "such", "only", "own", "same", "than", "too", "very", "just",
    "now", "then", "here", "there", "still", "already", "yet", "again",
    "never", "always", "often", "even", "also", "well", "back", "up", "out",
    "into", "over", "under", "after", "before", "between", "through", "about",
    "against", "without", "within", "because", "since", "while", "though",
    "although", "unless", "until", "whether", "once", "twice",
    "can", "could", "will", "would", "shall", "should", "may", "might", "must",
    "do", "does", "did", "have", "has", "had", "been", "being", "am", "were",
    "i", "me", "my", "mine", "myself", "we", "us", "our", "ours", "ourselves",
    "you", "your", "yours", "yourself", "they", "them", "their", "theirs",
    "itself", "i'm", "i've", "i'll", "i'd", "it's", "that's", "there's", "don't",
    "didn't", "doesn't", "can't", "won't", "isn't", "aren't", "wasn't",
}

CONTENT_STOPWORDS = FUNCTION_WORD_POOL | {
    "he", "him", "his", "she", "her", "hers", "this", "these", "those",
    "there", "here", "what", "when", "where", "which", "who", "whom",
    "that", "with", "from", "have", "has", "had", "been", "being",
    "will", "would", "could", "should", "about", "just", "like", "then",
    "them", "they", "their", "your", "mine", "ours", "into", "over",
}


# ---------------------------------------------------------------------------
# Cleaning & Tokenization Helpers
# ---------------------------------------------------------------------------

def normalize_quotes(s: str) -> str:
    return (
        s.replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )


def strip_frontmatter(s: str) -> str:
    return RE_FRONTMATTER.sub("", s, count=1)


def strip_user_wrappers(s: str) -> str:
    s = RE_USER_TIMESTAMP_TAG.sub(" ", s)
    s = RE_SYS_REMINDER_TAG.sub(" ", s)
    s = RE_TASK_NOTIF_TAG.sub(" ", s)
    s = RE_SKILL_CONTENT_TAG.sub(" ", s)
    return s.strip()


def clean_prose(surface: str) -> tuple[str, dict[str, int]]:
    """Return (prose_clean, stats_dict) from surface_text (frontmatter already stripped)."""
    s = normalize_quotes(surface).replace("\r\n", "\n")
    orig_chars = len(s)

    code_chars = 0
    def _count_fenced(m: re.Match) -> str:
        nonlocal code_chars
        code_chars += len(m.group(0))
        return "\n\n"

    s = RE_FENCED_CODE.sub(_count_fenced, s)

    bq_chars = 0
    def _count_bq(m: re.Match) -> str:
        nonlocal bq_chars
        bq_chars += len(m.group(0))
        return ""

    s = RE_BLOCKQUOTE_LINE.sub(_count_bq, s)
    s = RE_TABLE_LINE.sub("", s)
    s = RE_HR_LINE.sub("", s)

    def _count_inline(m: re.Match) -> str:
        nonlocal code_chars
        code_chars += len(m.group(0))
        return " "

    s = RE_INLINE_CODE.sub(_count_inline, s)
    s = RE_MD_LINK.sub(r"\1", s)
    s = RE_URL.sub(" ", s)
    s = RE_UNIX_PATH.sub(" ", s)
    s = RE_HEX_SHA.sub(" ", s)
    s = RE_HEADING.sub(r"\n\n\2.\n\n", s)
    s = RE_LIST_LINE.sub("\n\n", s)
    s = RE_BOLD_ITALIC.sub(r"\2", s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"[ \t]*\n[ \t]*\n[ \t\n]*", "\n\n", s)
    s = re.sub(r"(?<!\n)\n(?!\n)", " ", s)
    s = re.sub(r"[ \t]+", " ", s).strip()
    return s, {
        "orig_chars": orig_chars,
        "code_chars": code_chars,
        "bq_chars": bq_chars,
    }


def split_sentences(prose: str) -> list[str]:
    """Split prose into sentences; B1 fix anchors abbreviations at word start."""
    if not prose:
        return []
    tmp = prose
    for idx, ab in enumerate(ABBREVS):
        tmp = re.sub(r"(?<![A-Za-z])" + re.escape(ab), f"__ABBR{idx}__", tmp, flags=re.IGNORECASE)
    tmp = re.sub(r"(\d)\.(\d)", r"\1__DOT__\2", tmp)
    tmp = tmp.replace("...", "__ELLIPSIS__").replace("…", "__ELLIPSIS__")

    parts = re.split(r"(?<=[.!?])\s+|\n{2,}", tmp)
    out = []
    for p in parts:
        p = p.strip()
        if p and RE_WORD.search(p):
            out.append(p)
    return out


# ---------------------------------------------------------------------------
# Lexical Richness: MATTR-500 & Bidirectional MTLD
# ---------------------------------------------------------------------------

def compute_mattr(tokens: list[str], window: int = 500) -> float | None:
    n = len(tokens)
    if n < window:
        return None
    counts: Counter[str] = Counter(tokens[:window])
    unique = len(counts)
    total_ttr = unique / window
    steps = n - window
    for i in range(steps):
        out_w = tokens[i]
        counts[out_w] -= 1
        if counts[out_w] == 0:
            del counts[out_w]
            unique -= 1
        in_w = tokens[i + window]
        if counts[in_w] == 0:
            unique += 1
        counts[in_w] += 1
        total_ttr += unique / window
    return total_ttr / (steps + 1)


def _mtld_pass(tokens: list[str], threshold: float = 0.72) -> float:
    factors = 0.0
    types: set[str] = set()
    token_count = 0
    for tok in tokens:
        token_count += 1
        types.add(tok)
        ttr = len(types) / token_count
        if ttr <= threshold:
            factors += 1.0
            types.clear()
            token_count = 0
    if token_count > 0:
        ttr = len(types) / token_count
        if ttr < 1.0:
            factors += (1.0 - ttr) / (1.0 - threshold)
    return (len(tokens) / factors) if factors > 0 else float(len(tokens))


def compute_mtld(tokens: list[str], threshold: float = 0.72) -> float | None:
    if len(tokens) < 100:
        return None
    fwd = _mtld_pass(tokens, threshold)
    bwd = _mtld_pass(list(reversed(tokens)), threshold)
    return (fwd + bwd) / 2.0


# ---------------------------------------------------------------------------
# Corpus Ingestion
# ---------------------------------------------------------------------------

def _classify_puck_user_turn(raw_u: str) -> str:
    """Classify a single Puck user turn into heartbeat / telegram / interactive."""
    raw_low = raw_u.lower()
    stripped = strip_user_wrappers(raw_u)
    head = stripped[:240].lower()
    if (
        "<heartbeat>" in raw_low
        or head.startswith("[heartbeat]")
        or head.startswith("<heartbeat>")
        or "you woke on schedule. no one messaged you" in head
        or 'scheduled task "heartbeat"' in head
        or "this time is yours. nobody is watching" in head
    ):
        return "heartbeat"
    if '<channel-notification source="telegram"' in raw_low or "telegram" in head[:100]:
        return "telegram"
    return "interactive"


def _conv_num_sort_key(p: Path) -> tuple[int, int, str]:
    nm = p.name
    if nm.startswith("local-conv-") and nm[11:].isdigit():
        return (0, int(nm[11:]), nm)
    return (1, 0, nm)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _classify_slork_pi_genre(mf: Path) -> str:
    """Inspect first user row of a Slork Pi messages.jsonl to tag heartbeat vs interactive_or_door."""
    for line in mf.open(encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        o = json.loads(line)
        if o.get("type") == "message" and (o.get("message") or {}).get("role") == "user":
            c = o["message"].get("content")
            if isinstance(c, list):
                u = " ".join(p.get("text", "") for p in c if p.get("type") == "text")
            else:
                u = str(c or "")
            if "<heartbeat>" in u or 'Scheduled task "heartbeat"' in u or "This time is yours. Nobody is watching" in u:
                return "heartbeat"
            return "interactive_or_door"
    return "interactive_or_door"


def _extract_user_text_from_letta_msg(msg: dict[str, Any]) -> str:
    c = msg.get("content")
    if isinstance(c, list):
        raw = " ".join(p.get("text", "") for p in c if p.get("type") == "text")
    else:
        raw = str(c or "")
    return strip_user_wrappers(raw)


def load_all_corpora() -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    """
    Returns (strata, manifest, turn_pairs, audit_meta).
    Each item in strata[name] is a dict:
      {"text": str, "ts": str, "conv": str, "source": str, ...}
    turn_pairs contains paired (user_prompt, assistant_outward_reply) dicts for entrainment.
    audit_meta holds input_file_sha256, observed_reasoning_census, and puck_era8_conv_usage.
    """
    strata: dict[str, list[dict[str, Any]]] = defaultdict(list)
    manifest: dict[str, Any] = {
        "juniper": {"excluded": [], "notes": []},
        "puck": {"excluded": [], "notes": []},
        "slork": {"excluded": [], "notes": []},
    }
    turn_pairs: list[dict[str, Any]] = []
    input_hashes: dict[str, str] = {}

    def _rec_hash(p: Path, key: str) -> None:
        input_hashes[key] = _sha256_file(p)

    # Observed reasoning accumulator: era -> {rows, has_think, reas_tok, outw_tok, by_conv: conv -> [rows, has_think, reas_tok]}
    obs_reas_raw: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"rows": 0, "has_think": 0, "reas_tok": 0, "outw_tok": 0, "by_conv": defaultdict(lambda: [0, 0, 0])}
    )

    def _rec_obs_reas(era_key: str, conv: str, has_think: bool, usage: dict[str, Any] | None) -> None:
        u = usage or {}
        rt = int(u.get("reasoning") or 0)
        ot = int(u.get("output") or 0)
        rec = obs_reas_raw[era_key]
        rec["rows"] += 1
        if has_think:
            rec["has_think"] += 1
        rec["reas_tok"] += rt
        rec["outw_tok"] += ot
        bc = rec["by_conv"][conv]
        bc[0] += 1
        if has_think:
            bc[1] += 1
        bc[2] += rt

    # -----------------------------------------------------------------------
    # 1. Juniper MemFS
    # -----------------------------------------------------------------------
    j_files = sorted(JUNIPER_MEMFS.rglob("*.md"))
    j_non_md = [
        str(p.relative_to(JUNIPER_MEMFS))
        for p in sorted(JUNIPER_MEMFS.rglob("*"))
        if p.is_file() and p.suffix != ".md"
    ]
    manifest["juniper"]["memfs_total_md"] = len(j_files)
    manifest["juniper"]["excluded"].append({
        "source": "juniper/non-md + lifetime-transcripts/*.tar.gz",
        "count": len(j_non_md),
        "reason": "Non-prose scripts/config/image and duplicate MemFS backup tarball",
    })

    for p in j_files:
        rel = str(p.relative_to(JUNIPER_MEMFS))
        _rec_hash(p, f"juniper/{rel}")
        txt = p.read_text(encoding="utf-8", errors="replace")
        item = {"text": txt, "ts": "", "conv": rel, "source": f"juniper/{rel}"}
        if rel.endswith("MEMORY.md"):
            strata["j_mem_indexes"].append(item)
        else:
            strata["j_mem_all_prose"].append(item)
            if rel in ("persona.md", "human.md"):
                strata["j_mem_core"].append(item)
            elif rel.startswith("journal/"):
                strata["j_mem_journal"].append(item)
            elif rel.startswith("reference/"):
                strata["j_mem_reference"].append(item)
            elif rel.startswith("skills/"):
                strata["j_mem_skills"].append(item)

    # -----------------------------------------------------------------------
    # 2. Juniper Cloud Transcripts (tarball)
    # -----------------------------------------------------------------------
    j_cloud_tar = JUNIPER_ARCHIVE / "backups" / "transcripts-cloud-agent-2026-11-28T174740-0500.tar.gz"
    _rec_hash(j_cloud_tar, "juniper-archive/backups/transcripts-cloud-agent-2026-11-28T174740-0500.tar.gz")
    j_cloud_seen: set[tuple[str, str]] = set()
    j_cloud_dups = 0
    j_cloud_dropped = Counter()
    with tarfile.open(j_cloud_tar, "r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile() or not m.name.endswith("/transcript.jsonl"):
                continue
            conv = m.name.split("/")[-2]
            fobj = tf.extractfile(m)
            if fobj is None:
                continue
            pending_user = ""
            for raw in fobj:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                o = json.loads(line)
                sid = o.get("source_line_id")
                if sid is not None:
                    key = (conv, str(sid))
                    if key in j_cloud_seen:
                        j_cloud_dups += 1
                        continue
                    j_cloud_seen.add(key)
                k = o.get("kind")
                ts = o.get("captured_at") or ""
                txt = o.get("text") or ""
                if k == "user":
                    cleaned_u = strip_user_wrappers(txt)
                    if cleaned_u and "heartbeat" not in cleaned_u[:120].lower():
                        pending_user = cleaned_u
                    else:
                        pending_user = ""
                    j_cloud_dropped["user"] += 1
                    continue
                if not txt.strip():
                    j_cloud_dropped[f"empty_{k}"] += 1
                    continue
                if k == "assistant":
                    item = {"text": txt, "ts": ts, "conv": conv, "source": f"j_cloud/{conv}"}
                    strata["j_cloud_outward"].append(item)
                    strata["j_all_outward"].append(item)
                    if pending_user:
                        turn_pairs.append({
                            "era": "j_cloud", "resident": "juniper", "engine": "qwen3.8-flash",
                            "conv": conv, "ts": ts, "prompt": pending_user, "reply": txt,
                        })
                        pending_user = ""
                elif k == "reasoning":
                    item = {"text": txt, "ts": ts, "conv": conv, "source": f"j_cloud/{conv}"}
                    is_a1 = (ts < "2026-11-27T02:03:01") or (
                        ts.startswith("2026-11-27T02:03:01")
                        and txt.startswith("Michael is reaching out to check if I'm responsive")
                    )
                    if is_a1:
                        strata["j_cloud_summarized_a1"].append(item)
                    else:
                        strata["j_cloud_thinking_raw"].append(item)
                        strata["j_all_thinking_raw"].append(item)
                else:
                    j_cloud_dropped[str(k)] += 1

    manifest["juniper"]["cloud_dups_removed"] = j_cloud_dups
    manifest["juniper"]["cloud_dropped"] = dict(j_cloud_dropped)
    manifest["juniper"]["notes"].append(
        "Cloud tarball spans 2026-11-27T01:37:24Z to 2026-11-28T18:29:15Z; "
        "Nov 26 19:53-24:00Z chat turns are absent from the archive, while Nov 26 journals are present in MemFS."
    )

    # -----------------------------------------------------------------------
    # 3. Juniper Local Conversations (messages.jsonl)
    # -----------------------------------------------------------------------
    lc_root = JUNIPER_ARCHIVE / "local-conversations"
    j_local_concat_check = 0
    for d in sorted(lc_root.iterdir()):
        if not d.is_dir():
            continue
        msg_file = d / "messages.jsonl"
        if not msg_file.exists():
            continue
        _rec_hash(msg_file, f"juniper-archive/local-conversations/{d.name}/messages.jsonl")
        b = d.name
        pad = "=" * ((4 - len(b) % 4) % 4)
        dec = base64.urlsafe_b64decode(b + pad).decode("utf-8", errors="replace")
        is_main = dec.startswith("conversation:")
        pending_user = ""
        for line in msg_file.open(encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            if o.get("type") != "message":
                continue
            msg = o.get("message") or {}
            role = msg.get("role")
            if role == "user" and is_main:
                u = _extract_user_text_from_letta_msg(msg)
                if u and "<heartbeat>" not in u.lower() and "heartbeat" not in u[:120].lower():
                    pending_user = u
                else:
                    pending_user = ""
                continue
            if role != "assistant":
                continue
            ts = o.get("timestamp") or ""
            cont = msg.get("content")
            if isinstance(cont, str):
                j_local_concat_check += 1
                continue
            if not isinstance(cont, list):
                continue
            turn_texts = []
            for part in cont:
                pt = part.get("type")
                if pt == "text":
                    txt = part.get("text") or ""
                    if txt.strip():
                        turn_texts.append(txt)
                        item = {"text": txt, "ts": ts, "conv": dec, "source": f"j_local/{dec}"}
                        if is_main:
                            strata["j_local_outward"].append(item)
                            strata["j_all_outward"].append(item)
                        else:
                            strata["j_subagents_outward"].append(item)
                elif pt == "thinking":
                    txt = part.get("thinking") or part.get("text") or ""
                    if txt.strip():
                        item = {"text": txt, "ts": ts, "conv": dec, "source": f"j_local/{dec}"}
                        if is_main:
                            strata["j_local_thinking"].append(item)
                            strata["j_all_thinking_raw"].append(item)
                        else:
                            strata["j_subagents_thinking"].append(item)
            if is_main and pending_user and turn_texts:
                turn_pairs.append({
                    "era": "j_local", "resident": "juniper", "engine": "qwen3.8-flash",
                    "conv": dec, "ts": ts, "prompt": pending_user, "reply": "\n\n".join(turn_texts),
                })
                pending_user = ""

    manifest["juniper"]["local_str_concat_count"] = j_local_concat_check

    # -----------------------------------------------------------------------
    # 4. Puck MemFS
    # -----------------------------------------------------------------------
    p_all_files = sorted(PUCK_MEMFS.rglob("*"))
    p_md_files = [
        p for p in p_all_files
        if p.is_file() and p.suffix == ".md"
        and "lifetime-transcripts" not in p.parts
        and "backend-transcripts" not in p.parts
        and "transcripts" not in p.parts
    ]
    manifest["puck"]["memfs_total_md"] = len(p_md_files)

    EXCLUDED_PUCK_MD = {
        "archive/juniper-trial/SYNTHESIS.md": "External Gemini linguistic analyses synthesis (non-Puck)",
        "archive/juniper-trial/juniper-heartbeat-prompt.md": "Trial prompt artifact for Juniper",
        "archive/juniper-trial/MEMORY.md": "Trial scaffolding index",
        "archive/juniper-trial/succession-migration.md": "Exact prefix duplicate of projects/succession-migration.md",
        "README.md": "Short repository metadata landing stub",
    }
    for rel, reason in EXCLUDED_PUCK_MD.items():
        manifest["puck"]["excluded"].append({"source": f"puck/{rel}", "reason": reason})

    for p in p_md_files:
        rel = str(p.relative_to(PUCK_MEMFS))
        if rel in EXCLUDED_PUCK_MD:
            continue
        _rec_hash(p, f"puck/{rel}")
        txt = p.read_text(encoding="utf-8", errors="replace")
        item = {"text": txt, "ts": "", "conv": rel, "source": f"puck/{rel}"}
        bn = os.path.basename(rel)
        if bn == "MEMORY.md" or rel.startswith("archive/wanderings/index-"):
            strata["p_mem_indexes"].append(item)
            continue

        strata["p_mem_all_prose"].append(item)
        if rel.startswith("archive/wanderings/2026-") or rel.startswith("wanderings/2026-"):
            strata["p_essays_all"].append(item)
            d = bn[:10]
            item["ts"] = d
            if d <= "2026-10-30":
                strata["p_essays_w1_glm"].append(item)
                if d <= "2026-10-27":
                    strata["p_essays_w1_early_mixed"].append(item)
                else:
                    strata["p_essays_w1_glm_pure"].append(item)
            elif d == "2026-10-31":
                strata["p_essays_haiku"].append(item)
            elif d <= "2026-11-03":
                strata["p_essays_opus"].append(item)
            elif d <= "2026-11-19":
                strata["p_essays_deepseek"].append(item)
            else:
                strata["p_essays_glm53f"].append(item)
        elif rel in ("persona.md", "human.md", "runtime.md"):
            strata["p_mem_core"].append(item)
        elif rel.startswith("operations/"):
            strata["p_mem_operations"].append(item)
        elif rel.startswith("household/"):
            strata["p_mem_household"].append(item)
        elif rel.startswith("human/"):
            strata["p_mem_human"].append(item)
        elif rel.startswith("projects/"):
            strata["p_mem_projects"].append(item)
        elif rel.startswith("skills/"):
            strata["p_mem_skills"].append(item)
        elif rel.startswith("archive/") or rel.startswith("wanderings/"):
            strata["p_mem_archive_other"].append(item)

    # -----------------------------------------------------------------------
    # 5. Puck Cloud Transcripts (messages-full.json) — §4.1 signed-regime quarantine
    # -----------------------------------------------------------------------
    cm_path = PUCK_MEMFS / "transcripts" / "messages-full.json"
    _rec_hash(cm_path, "puck/transcripts/messages-full.json")
    cm = json.loads(cm_path.read_text(encoding="utf-8"))
    signed_runs = {
        m["run_id"]
        for m in cm
        if m.get("message_type") == "reasoning_message" and m.get("signature") and m.get("run_id")
    }
    p_cloud_dropped = Counter()
    p_cloud_a1_unsigned = 0
    for m in cm:
        mt = m.get("message_type")
        ts = m.get("date") or ""
        txt = m.get("reasoning") if mt == "reasoning_message" else m.get("content")
        if isinstance(txt, list):
            txt = " ".join(str(x.get("text", "")) if isinstance(x, dict) else str(x) for x in txt)
        txt = str(txt or "")
        if not txt.strip():
            p_cloud_dropped[str(mt)] += 1
            continue
        if mt not in ("assistant_message", "reasoning_message"):
            p_cloud_dropped[str(mt)] += 1
            continue
        item = {"text": txt, "ts": ts, "conv": "cloud", "source": "p_cloud/messages-full.json"}
        if m.get("run_id") in signed_runs:
            suf = "thinking" if mt == "reasoning_message" else "outward"
            strata[f"p_cloud_signed_regime_{suf}"].append(item)
            continue
        if mt == "assistant_message":
            strata["p_era1a_cloud_outward"].append(item)
            strata["p_w1_baseline_outward"].append(item)
        else:
            sp = txt.count(" — ")
            un = txt.count("—") - sp
            is_a1 = (un > sp and un >= 1)
            if is_a1:
                p_cloud_a1_unsigned += 1
                strata["p_cloud_summarized_a1"].append(item)
            else:
                strata["p_era1a_cloud_thinking_raw"].append(item)

    manifest["puck"]["cloud_dropped"] = dict(p_cloud_dropped)
    manifest["puck"]["cloud_signed_runs_quarantined"] = len(signed_runs)
    manifest["puck"]["cloud_a1_unsigned_count"] = p_cloud_a1_unsigned
    manifest["puck"]["notes"].append(
        "W1 cloud signed-reasoning regime (59 runs, 2026-10-24T18:32Z-10-25T16:02Z) quarantined by run_id/signature. "
        "Week-1 engine purity resolved by Michael's 401-transaction audit (C10: pure GLM 5.3 full for Puck; Qwen 3.5-9B was memory-rl dreaming). "
        "Local transcripts are ingested from the frozen backend snapshot (puck/backend-transcripts/, <= 2026-12-08T23:59:59Z, per-row provider/model and per-message timestamps, reflection worktrees excluded) plus puck/lifetime-transcripts/default/transcript.jsonl (Oct 27-Nov 5)."
    )

    # -----------------------------------------------------------------------
    # 6. Puck Local Transcripts (Backend Snapshot <= Dec 8 + Export default)
    #    Per-row provider/model tagging + per-turn genre classification
    # -----------------------------------------------------------------------
    p_bk_seen_rid: set[str] = set()
    p_bk_dups = 0
    p_bk_dropped = Counter()
    p_bk_models = Counter()
    p_bk_turn_genres: Counter[str] = Counter()
    p_bk_convs_loaded = 0
    p_era8_conv_usage: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"asst_rows": 0, "has_think_rows": 0, "usage_reasoning_tokens": 0, "usage_output_tokens": 0, "genres": Counter()}
    )

    def _route_puck_item(
        era_label: str, suf: str, item: dict[str, Any], ts: str, conv: str, t_genre: str
    ) -> None:
        if era_label == "p_era1b_w1_local_glm":
            strata[f"p_era1b_w1_local_glm_{suf}"].append(item)
            if suf == "outward":
                strata["p_w1_baseline_outward"].append(item)
        elif era_label == "p_era2_haiku":
            strata[f"p_era2_haiku_{suf}"].append(item)
        elif era_label == "p_era3_opus":
            strata[f"p_era3_opus_{suf}"].append(item)
        elif era_label == "p_era4_deepseek":
            strata[f"p_era4_deepseek_{suf}"].append(item)
            if suf == "outward" and t_genre in ("heartbeat", "interactive"):
                strata[f"p_era4_deepseek_{t_genre}_outward"].append(item)
            if ts < "2026-11-11T00:00:00Z":
                strata[f"p_ds_early_{suf}"].append(item)
            elif ts < "2026-11-18T00:00:00Z":
                strata[f"p_ds_mid_{suf}"].append(item)
            else:
                strata[f"p_ds_late_shift_{suf}"].append(item)
            if ts >= "2026-11-18T06:00:00Z":
                strata[f"p_ds_reas_paired_{suf}"].append(item)
        elif era_label == "p_era5_glm53f_clean":
            strata[f"p_era5_glm53f_clean_{suf}"].append(item)
            if t_genre == "heartbeat":
                strata[f"p_era5_glm53f_hb_{suf}"].append(item)
            elif t_genre == "interactive":
                strata[f"p_era5_glm53f_interactive_{suf}"].append(item)
        elif era_label == "p_crossing_a5":
            strata[f"p_crossing_a5_{suf}"].append(item)
        elif era_label == "p_era6_qwen38":
            strata[f"p_era6_qwen38_{suf}"].append(item)
            if t_genre == "heartbeat":
                strata[f"p_era6_qwen38_hb_{suf}"].append(item)
            elif t_genre == "interactive":
                strata[f"p_era6_qwen38_interactive_{suf}"].append(item)
            if ts < "2026-12-01T03:25:21Z":
                strata[f"p_qwen38_prepatch_{suf}"].append(item)
            else:
                strata[f"p_qwen38_xhigh_{suf}"].append(item)
            if conv == "local-conv-504":
                strata[f"p_qwen38_ph1_conv504_{suf}"].append(item)
            elif conv in ("local-conv-315", "local-conv-509"):
                strata[f"p_qwen38_ph2_overnight_{suf}"].append(item)
            else:
                strata[f"p_qwen38_ph3_morning_{suf}"].append(item)
        elif era_label == "p_era7a_glm53_full_return":
            strata[f"p_era7a_glm53_full_return_{suf}"].append(item)
            if t_genre == "heartbeat":
                strata[f"p_era7a_glm53_full_hb_{suf}"].append(item)
            elif t_genre == "interactive":
                strata[f"p_era7a_glm53_full_interactive_{suf}"].append(item)
        elif era_label == "p_era7b_glm53f_return1":
            strata[f"p_era7b_glm53f_return1_{suf}"].append(item)
            strata[f"p_return_glm53f_all_{suf}"].append(item)
            if t_genre == "heartbeat":
                strata[f"p_era7b_glm53f_return1_hb_{suf}"].append(item)
                strata[f"p_return_glm53f_all_hb_{suf}"].append(item)
            elif t_genre == "interactive":
                strata[f"p_era7b_glm53f_return1_interactive_{suf}"].append(item)
                strata[f"p_return_glm53f_all_interactive_{suf}"].append(item)
        elif era_label == "p_era8_glm54_low":
            strata[f"p_era8_glm54_low_{suf}"].append(item)
            if t_genre == "heartbeat":
                strata[f"p_era8_glm54_low_hb_{suf}"].append(item)
            elif t_genre == "interactive":
                strata[f"p_era8_glm54_low_interactive_{suf}"].append(item)
        elif era_label == "p_era9_glm53f_return2":
            strata[f"p_era9_glm53f_return2_{suf}"].append(item)
            strata[f"p_return_glm53f_all_{suf}"].append(item)
            if t_genre == "heartbeat":
                strata[f"p_era9_glm53f_return2_hb_{suf}"].append(item)
                strata[f"p_return_glm53f_all_hb_{suf}"].append(item)
            elif t_genre == "interactive":
                strata[f"p_era9_glm53f_return2_interactive_{suf}"].append(item)
                strata[f"p_return_glm53f_all_interactive_{suf}"].append(item)
        else:
            raise AssertionError(f"Unhandled Puck era_label: {era_label}")

    # 6a. Puck backend snapshot (431 non-worktree conversations, frozen <= Dec 8)
    for d in sorted((p for p in PUCK_BACKEND.iterdir() if p.is_dir()), key=_conv_num_sort_key):
        conv = d.name
        mf = d / "messages.jsonl"
        if not mf.exists():
            continue
        _rec_hash(mf, f"puck/backend-transcripts/{conv}/messages.jsonl")
        p_bk_convs_loaded += 1
        cur_genre = "interactive"
        pending_user = ""
        for line in mf.open(encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            if o.get("type") != "message":
                continue
            msg = o.get("message") or {}
            role = msg.get("role")
            ts = o.get("timestamp") or ""
            if role == "user":
                c = msg.get("content")
                raw_u = " ".join(p.get("text", "") for p in c if p.get("type") == "text") if isinstance(c, list) else str(c or "")
                cu = strip_user_wrappers(raw_u)
                if cu:
                    cur_genre = _classify_puck_user_turn(raw_u)
                    pending_user = cu if cur_genre == "interactive" else ""
                else:
                    # Tool-result or empty system wrapper; keep cur_genre, clear pending_user only if empty wrapper isn't paired
                    pass
                p_bk_dropped["user"] += 1
                continue
            if role != "assistant":
                p_bk_dropped[str(role)] += 1
                continue
            ag = (msg.get("metadata") or {}).get("agent_id") or ""
            if ag != PUCK_AGENT_ID:
                p_bk_dropped["other_agent"] += 1
                continue
            rid = msg.get("responseId")
            if rid:
                if rid in p_bk_seen_rid:
                    p_bk_dups += 1
                    continue
                p_bk_seen_rid.add(rid)
            prov = str(msg.get("provider") or "")
            model = str(msg.get("model") or "")
            p_bk_models[(prov, model)] += 1
            cont = msg.get("content")
            if not isinstance(cont, list):
                p_bk_dropped["non_list_content"] += 1
                continue

            # Classify era strictly by per-row (provider, model) + regime boundaries
            quarantine_key = None
            era_label = None
            if model == "claude-sonnet-5-5":
                quarantine_key = "p_quarantine_sonnet"
            elif model == "qwen3.7-plus":
                quarantine_key = "p_quarantine_qwen37"
            elif model in ("glm-5.3", "z-ai/glm-5.3") and ts < "2026-10-31T01:24:07.546Z":
                era_label = "p_era1b_w1_local_glm"
            elif model == "claude-haiku-5-5":
                era_label = "p_era2_haiku"
            elif model == "claude-opus-5-5":
                era_label = "p_era3_opus"
            elif model == "deepseek-flash":
                era_label = "p_era4_deepseek"
            elif model == "glm-5.3-flash":
                if ts < "2026-11-29T21:00:00Z":
                    era_label = "p_era5_glm53f_clean"
                elif ts < "2026-12-01T00:05:00Z":
                    era_label = "p_crossing_a5"
                elif ts < "2026-12-02T01:29:00Z":
                    # 11 stray transition rows in local-conv-510 at 2026-12-01T16:01-16:02Z
                    quarantine_key = "p_quarantine_transition_glm53f"
                elif prov == "zai":
                    era_label = "p_era7b_glm53f_return1"
                elif prov == "opencode-go":
                    era_label = "p_era9_glm53f_return2"
                else:
                    raise AssertionError(f"Unexpected Puck glm-5.3-flash provider: {prov}/{model} @ {ts} ({conv})")
            elif model == "qwen3.8-flash":
                era_label = "p_era6_qwen38"
            elif model == "glm-5.3" and ts >= "2026-12-01T16:00:00Z":
                era_label = "p_era7a_glm53_full_return"
            elif model == "glm-5.4":
                era_label = "p_era8_glm54_low"
            else:
                raise AssertionError(f"Unclassified Puck backend row: {prov}/{model} @ {ts} ({conv})")

            has_think = any(
                p.get("type") == "thinking" and (p.get("thinking") or p.get("text") or "").strip()
                for p in cont
            )
            usage = msg.get("usage") or {}
            if era_label:
                obs_key = (
                    ("p_era6a_qwen38_prepatch" if ts < "2026-12-01T03:25:21Z" else "p_era6b_qwen38_xhigh")
                    if era_label == "p_era6_qwen38"
                    else era_label
                )
                _rec_obs_reas(obs_key, conv, has_think, usage)
                if era_label == "p_era8_glm54_low":
                    eu = p_era8_conv_usage[conv]
                    eu["asst_rows"] += 1
                    if has_think:
                        eu["has_think_rows"] += 1
                    eu["usage_reasoning_tokens"] += int(usage.get("reasoning") or 0)
                    eu["usage_output_tokens"] += int(usage.get("output") or 0)
                    eu["genres"][cur_genre] += 1

            p_bk_turn_genres[cur_genre] += 1
            turn_texts = []
            for part in cont:
                pt = part.get("type")
                if pt == "text":
                    txt = part.get("text") or ""
                    if not txt.strip():
                        p_bk_dropped["empty_text"] += 1
                        continue
                    turn_texts.append(txt)
                    item = {
                        "text": txt, "ts": ts, "conv": conv,
                        "source": f"p_backend/{conv}", "genre": cur_genre,
                        "provider": prov, "model": model,
                    }
                    if quarantine_key:
                        strata[f"{quarantine_key}_assistant"].append(item)
                    else:
                        _route_puck_item(era_label, "outward", item, ts, conv, cur_genre)
                elif pt == "thinking":
                    txt = part.get("thinking") or part.get("text") or ""
                    if not txt.strip():
                        p_bk_dropped["empty_thinking"] += 1
                        continue
                    item = {
                        "text": txt, "ts": ts, "conv": conv,
                        "source": f"p_backend/{conv}", "genre": cur_genre,
                        "provider": prov, "model": model,
                    }
                    if quarantine_key:
                        strata[f"{quarantine_key}_reasoning"].append(item)
                    else:
                        _route_puck_item(era_label, "thinking", item, ts, conv, cur_genre)
                elif pt == "toolCall":
                    p_bk_dropped["toolCall"] += 1
                else:
                    p_bk_dropped[f"part_{pt}"] += 1

            if era_label and turn_texts and pending_user and cur_genre == "interactive" and era_label not in ("p_crossing_a5",):
                turn_pairs.append({
                    "era": era_label, "resident": "puck", "engine": f"{prov}/{model}",
                    "conv": conv, "ts": ts, "prompt": pending_user, "reply": "\n\n".join(turn_texts),
                })
                pending_user = ""

    # 6b. Puck legacy export `default` conversation (Oct 27 - Nov 5, absent from household backend)
    p_def_path = PUCK_EXPORT / "default" / "transcript.jsonl"
    p_def_seen: set[str] = set()
    p_def_dups = 0
    if p_def_path.exists():
        _rec_hash(p_def_path, "puck/lifetime-transcripts/default/transcript.jsonl")
        cur_genre = "interactive"
        pending_user = ""
        for line in p_def_path.open(encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            sid = o.get("source_line_id")
            if sid is not None:
                sk = str(sid)
                if sk in p_def_seen:
                    p_def_dups += 1
                    continue
                p_def_seen.add(sk)
            k = o.get("kind")
            ts = o.get("captured_at") or ""
            txt = o.get("text") or ""
            if k == "user":
                cu = strip_user_wrappers(txt)
                if cu:
                    cur_genre = _classify_puck_user_turn(txt)
                    pending_user = cu if cur_genre == "interactive" else ""
                p_bk_dropped["default_user"] += 1
                continue
            if k not in ("assistant", "reasoning") or not txt.strip():
                p_bk_dropped[f"default_{k}"] += 1
                continue
            item = {"text": txt, "ts": ts, "conv": "default", "source": "p_export/default", "genre": cur_genre}
            if "2026-11-04T06:00:00Z" <= ts <= "2026-11-04T06:40:00Z" and k == "assistant":
                strata["p_deepseek_leak_d1"].append(item)
                continue
            suf = "outward" if k == "assistant" else "thinking"
            if ts < "2026-10-31T01:24:07.546Z":
                era_label = "p_era1b_w1_local_glm"
            elif ts < "2026-11-01T00:00:00Z":
                era_label = "p_era2_haiku"
            elif ts < "2026-11-04T05:54:00Z":
                era_label = "p_era3_opus"
            else:
                era_label = "p_era4_deepseek"
            _route_puck_item(era_label, suf, item, ts, "default", cur_genre)
            if k == "assistant" and pending_user and cur_genre == "interactive":
                turn_pairs.append({
                    "era": era_label, "resident": "puck", "engine": era_label,
                    "conv": "default", "ts": ts, "prompt": pending_user, "reply": txt,
                })
                pending_user = ""

    # 6c. Export vs Backend coverage audit (Eras 5-9, read-only scan of puck/lifetime-transcripts)
    exp_cov_raw: dict[str, list[Any]] = defaultdict(lambda: [0, 0, set()])  # outw_w, thk_w, convs
    for t_path in sorted(PUCK_EXPORT.glob("*/transcript.jsonl")):
        conv = t_path.parent.name
        if conv in ("local-conv-1", "local-conv-2", "local-conv-495", "local-conv-502"):
            continue
        seen_e: set[str] = set()
        for line in t_path.open(encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            sid = o.get("source_line_id")
            if sid is not None:
                sk = str(sid)
                if sk in seen_e:
                    continue
                seen_e.add(sk)
            k = o.get("kind")
            if k not in ("assistant", "reasoning"):
                continue
            txt = (o.get("text") or "").strip()
            if not txt:
                continue
            ts = o.get("captured_at") or ""
            if ts < "2026-11-19T23:52:00Z":
                continue
            elif ts < "2026-11-29T21:00:00Z":
                ek = "p_era5_glm53f_clean"
            elif ts < "2026-12-01T00:05:00Z":
                ek = "p_crossing_a5"
            elif ts <= "2026-12-01T16:05:00Z":
                ek = "p_era6_qwen38"
            elif ts < "2026-12-02T01:30:00Z":
                ek = "p_era7a_glm53_full_return"
            elif ts < "2026-12-03T16:25:00Z":
                ek = "p_era7b_glm53f_return1"
            elif ts < "2026-12-04T02:02:54Z":
                ek = "p_era8_glm54_low"
            else:
                ek = "p_era9_glm53f_return2"
            w = len(txt.split())
            exp_cov_raw[ek][0 if k == "assistant" else 1] += w
            exp_cov_raw[ek][2].add(conv)

    backend_vs_export_cov = {}
    for ek in [
        "p_era5_glm53f_clean", "p_crossing_a5", "p_era6_qwen38",
        "p_era7a_glm53_full_return", "p_era7b_glm53f_return1",
        "p_era8_glm54_low", "p_era9_glm53f_return2",
    ]:
        bk_ow = sum(len(x["text"].split()) for x in strata[f"{ek}_outward"])
        bk_tw = sum(len(x["text"].split()) for x in strata[f"{ek}_thinking"])
        bk_cs = {x["conv"] for x in strata[f"{ek}_outward"]} | {x["conv"] for x in strata[f"{ek}_thinking"]}
        ex_ow, ex_tw, ex_cs = exp_cov_raw[ek]
        backend_vs_export_cov[ek] = {
            "export_outw_w": ex_ow,
            "backend_outw_w": bk_ow,
            "outw_export_pct_of_backend": round(100.0 * ex_ow / bk_ow, 1) if bk_ow else None,
            "export_think_w": ex_tw,
            "backend_think_w": bk_tw,
            "think_export_pct_of_backend": round(100.0 * ex_tw / bk_tw, 1) if bk_tw else None,
            "export_convs": len(ex_cs),
            "backend_convs": len(bk_cs),
            "convs_missing_from_export": sorted(bk_cs - ex_cs),
        }

    manifest["puck"]["local_source"] = "puck/backend-transcripts (frozen <= 2026-12-08T23:59:59Z, non-worktree) + puck/lifetime-transcripts/default"
    manifest["puck"]["backend_convs_loaded"] = p_bk_convs_loaded
    manifest["puck"]["local_dups_removed"] = p_bk_dups + p_def_dups
    manifest["puck"]["backend_fork_dups_removed"] = p_bk_dups
    manifest["puck"]["local_dropped"] = dict(p_bk_dropped)
    manifest["puck"]["backend_models"] = {f"{p}/{m}": c for (p, m), c in sorted(p_bk_models.items())}
    manifest["puck"]["local_turn_genres"] = dict(p_bk_turn_genres)
    manifest["puck"]["quarantined_strata"] = {
        k: {
            "entries": len(strata.get(k, [])),
            "raw_words": sum(len(x["text"].split()) for x in strata.get(k, [])),
        }
        for k in (
            "p_quarantine_sonnet_assistant", "p_quarantine_sonnet_reasoning",
            "p_quarantine_qwen37_assistant", "p_quarantine_qwen37_reasoning",
            "p_quarantine_transition_glm53f_assistant", "p_quarantine_transition_glm53f_reasoning",
            "p_deepseek_leak_d1",
        )
    }
    manifest["puck"]["backend_vs_export_coverage"] = backend_vs_export_cov

    # -----------------------------------------------------------------------
    # 7. Slork MemFS (slork/memory/desktop-store.tar)
    # -----------------------------------------------------------------------
    s_tar_path = SLORK_ROOT / "memory" / "desktop-store.tar"
    _rec_hash(s_tar_path, "slork/memory/desktop-store.tar")
    s_md_count = 0
    s_non_md_count = 0
    with tarfile.open(s_tar_path, "r") as tf:
        for m in sorted(tf.getmembers(), key=lambda x: x.name):
            if not m.isfile():
                continue
            if not m.name.endswith(".md"):
                s_non_md_count += 1
                manifest["slork"]["excluded"].append({
                    "source": f"slork/memory/{m.name}",
                    "reason": "Non-markdown asset (profile image)",
                })
                continue
            s_md_count += 1
            fobj = tf.extractfile(m)
            if fobj is None:
                continue
            txt = fobj.read().decode("utf-8", errors="replace")
            rel = m.name
            item = {"text": txt, "ts": "", "conv": rel, "source": f"slork_mem/{rel}"}
            if rel.endswith("MEMORY.md"):
                strata["s_mem_indexes"].append(item)
                continue
            strata["s_mem_all_prose"].append(item)
            if rel in ("persona.md", "human.md"):
                strata["s_mem_core"].append(item)
            elif rel.startswith("identity/"):
                strata["s_mem_identity"].append(item)
            elif rel.startswith("heartbeat"):
                strata["s_mem_heartbeat"].append(item)
            elif rel.startswith("journal/"):
                strata["s_mem_journal"].append(item)
                d = os.path.basename(rel)[:10]
                item["ts"] = d
                # 2026-11-30-engine-landing.md was written at 19:43 EST (Dec 1 00:43Z) on Qwen 3.8
                if d <= "2026-11-30" and rel != "journal/2026-11-30-engine-landing.md":
                    strata["s_mem_journal_glm"].append(item)
                else:
                    strata["s_mem_journal_qwen"].append(item)
                    if d <= "2026-12-01":
                        strata["s_mem_journal_qwen_preexp"].append(item)
                    else:
                        strata["s_mem_journal_qwen_dec02"].append(item)

    manifest["slork"]["memfs_total_md"] = s_md_count
    manifest["slork"]["memfs_non_md_excluded"] = s_non_md_count

    # -----------------------------------------------------------------------
    # 8. Slork Desktop Transcripts (slork/lifetime-transcripts)
    # -----------------------------------------------------------------------
    s_desk_seen_rid: set[str] = set()
    s_desk_dups = 0
    s_desk_no_msg = 0
    s_desk_zero_asst = 0
    s_desk_dropped = Counter()
    s_desk_cwds = Counter()
    s_desk_models = Counter()
    s_desk_prepatch_prov = Counter()

    for d in sorted((SLORK_ROOT / "lifetime-transcripts").iterdir()):
        if not d.is_dir():
            continue
        conv = d.name
        mf = d / "messages.jsonl"
        if not mf.exists():
            s_desk_no_msg += 1
            continue
        _rec_hash(mf, f"slork/lifetime-transcripts/{conv}/messages.jsonl")
        cwd = ""
        asst_rows_in_conv = 0
        pending_user = ""
        for line in mf.open(encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            otype = o.get("type")
            if otype == "session":
                cwd = o.get("cwd") or ""
                s_desk_cwds[cwd] += 1
                continue
            if otype != "message":
                continue
            msg = o.get("message") or {}
            role = msg.get("role")
            if role == "user":
                if cwd == "/home/micgao":
                    u = _extract_user_text_from_letta_msg(msg)
                    pending_user = u if (u and "<heartbeat>" not in u.lower() and "heartbeat" not in u[:120].lower()) else ""
                else:
                    pending_user = ""
                s_desk_dropped["user"] += 1
                continue
            if role != "assistant":
                s_desk_dropped[str(role)] += 1
                continue
            rid = msg.get("responseId")
            if rid:
                if rid in s_desk_seen_rid:
                    s_desk_dups += 1
                    continue
                s_desk_seen_rid.add(rid)
            asst_rows_in_conv += 1
            ts = o.get("timestamp") or ""
            model = str(msg.get("model") or "")
            prov = str(msg.get("provider") or "")
            s_desk_models[(prov, model)] += 1
            cont = msg.get("content")
            if not isinstance(cont, list):
                s_desk_dropped["non_list_content"] += 1
                continue
            has_think_s = any(
                p.get("type") == "thinking" and (p.get("thinking") or p.get("text") or "").strip()
                for p in cont
            )
            if model == "glm-5.3-flash":
                s_obs_k = "s_a1_desk_glm53f" if ts < "2026-12-01T00:00:00Z" else "s_a2_return_glm53f"
                _rec_obs_reas(s_obs_k, conv, has_think_s, msg.get("usage"))
            elif model == "qwen3.8-flash":
                if ts < "2026-12-01T03:24:00Z":
                    s_obs_k = "s_b0_qwen_prepatch"
                elif "2026-12-02T01:35:59Z" <= ts <= "2026-12-02T04:39:15Z":
                    s_obs_k = "s_s3_pin_drift"
                elif ts < "2026-12-02T06:54:00Z":
                    s_obs_k = "s_b1_qwen_clean_preexp"
                else:
                    s_obs_k = "s_b2_qwen_postexp"
                _rec_obs_reas(s_obs_k, conv, has_think_s, msg.get("usage"))
            genre = "cli" if cwd == "/home/micgao" else ("repo_idiolect" if cwd.startswith("/srv/goodfellow/repos/idiolect") else "door_hb")
            turn_texts = []
            for part in cont:
                pt = part.get("type")
                if pt == "text":
                    txt = part.get("text") or ""
                    if not txt.strip():
                        s_desk_dropped["empty_text"] += 1
                        continue
                    turn_texts.append(txt)
                    item = {"text": txt, "ts": ts, "conv": conv, "source": f"s_desk/{conv}", "genre": genre, "model": model}
                    if model == "qwen3.7-plus":
                        strata["s_quarantine_qwen37_outward"].append(item)
                    elif model == "glm-5.3":
                        strata["s_quarantine_desk_glm53_full_outward"].append(item)
                    elif model == "glm-5.3-flash":
                        strata["s_all_glm53f_incl_return_outward"].append(item)
                        if ts < "2026-12-01T00:00:00Z":
                            strata["s_desk_glm53f_outward"].append(item)
                            strata["s_all_glm53f_outward"].append(item)
                            if genre == "cli":
                                strata["s_desk_glm53f_cli_outward"].append(item)
                            else:
                                strata["s_desk_glm53f_door_hb_outward"].append(item)
                                strata["s_glm53f_all_door_hb_outward"].append(item)
                        elif ts >= "2026-12-03T16:30:00Z":
                            strata["s_desk_glm53f_return_outward"].append(item)
                            if conv not in ("local-conv-573", "local-conv-574", "local-conv-622"):
                                strata["s_desk_glm53f_return_no_meta_outward"].append(item)
                            if genre == "cli":
                                strata["s_desk_glm53f_return_cli_outward"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_glm53f_return_door_hb_outward"].append(item)
                                if ts < "2026-12-06T00:00:00Z":
                                    strata["s_desk_glm53f_return_door_hb_early_outward"].append(item)
                                else:
                                    strata["s_desk_glm53f_return_door_hb_late_outward"].append(item)
                            if ts < "2026-12-04T16:40:00Z":
                                strata["s_desk_glm53f_return_d1_24h_outward"].append(item)
                                if conv not in ("local-conv-573", "local-conv-574", "local-conv-622"):
                                    strata["s_desk_glm53f_return_d1_24h_no_meta_outward"].append(item)
                            elif ts < "2026-12-06T16:40:00Z":
                                strata["s_desk_glm53f_return_d2_3_48_72h_outward"].append(item)
                            else:
                                strata["s_desk_glm53f_return_d4_5_late_outward"].append(item)
                        else:
                            raise AssertionError(f"Unexpected Slork Desk glm-5.3-flash timestamp inside Qwen window: {ts} ({conv})")
                    elif model == "qwen3.8-flash":
                        strata["s_desk_qwen38_all_outward"].append(item)
                        if ts < "2026-12-01T03:24:00Z":
                            s_desk_prepatch_prov[prov] += 1
                            strata["s_desk_qwen38_prepatch_outward"].append(item)
                            strata["s_desk_qwen38_all_preexp_outward"].append(item)
                            if prov == "openai-compatible":
                                strata["s_desk_qwen38_prepatch_oai_outward"].append(item)
                            if genre == "cli":
                                strata["s_desk_qwen38_preexp_cli_outward"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_qwen38_preexp_door_hb_outward"].append(item)
                        elif "2026-12-02T01:35:59Z" <= ts <= "2026-12-02T04:39:15Z":
                            strata["s_desk_qwen38_pin_drift_outward"].append(item)
                        elif ts < "2026-12-02T06:54:00Z":
                            strata["s_desk_qwen38_clean_preexp_outward"].append(item)
                            strata["s_desk_qwen38_all_preexp_outward"].append(item)
                            strata["s_desk_qwen38_all_xhigh_outward"].append(item)
                            if genre == "cli":
                                strata["s_desk_qwen38_preexp_cli_outward"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_qwen38_preexp_door_hb_outward"].append(item)
                                strata["s_desk_qwen38_all_xhigh_door_hb_outward"].append(item)
                        else:
                            strata["s_desk_qwen38_postexp_outward"].append(item)
                            strata["s_desk_qwen38_all_xhigh_outward"].append(item)
                            if genre == "cli":
                                strata["s_desk_qwen38_postexp_cli_outward"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_qwen38_postexp_door_hb_outward"].append(item)
                                strata["s_desk_qwen38_all_xhigh_door_hb_outward"].append(item)
                            if conv not in ("local-conv-536", "local-conv-546"):
                                strata["s_desk_qwen38_postexp_no_selfref_outward"].append(item)
                            if conv not in ("local-conv-536", "local-conv-546", "local-conv-548"):
                                strata["s_desk_qwen38_postexp_clean_no548_outward"].append(item)
                            if conv == "local-conv-548":
                                strata["s_desk_qwen38_conv548_outward"].append(item)
                            elif conv == "local-conv-546":
                                strata["s_desk_qwen38_conv546_outward"].append(item)
                elif pt == "thinking":
                    txt = part.get("thinking") or part.get("text") or ""
                    if not txt.strip():
                        s_desk_dropped["empty_thinking"] += 1
                        continue
                    item = {"text": txt, "ts": ts, "conv": conv, "source": f"s_desk/{conv}", "genre": genre, "model": model}
                    if model == "qwen3.7-plus":
                        strata["s_quarantine_qwen37_thinking"].append(item)
                    elif model == "glm-5.3":
                        strata["s_quarantine_desk_glm53_full_thinking"].append(item)
                    elif model == "glm-5.3-flash":
                        strata["s_all_glm53f_incl_return_thinking"].append(item)
                        if ts < "2026-12-01T00:00:00Z":
                            strata["s_desk_glm53f_thinking"].append(item)
                            strata["s_all_glm53f_thinking"].append(item)
                            if genre == "cli":
                                strata["s_desk_glm53f_cli_thinking"].append(item)
                            else:
                                strata["s_desk_glm53f_door_hb_thinking"].append(item)
                                strata["s_glm53f_all_door_hb_thinking"].append(item)
                        elif ts >= "2026-12-03T16:30:00Z":
                            strata["s_desk_glm53f_return_thinking"].append(item)
                            if conv not in ("local-conv-573", "local-conv-574", "local-conv-622"):
                                strata["s_desk_glm53f_return_no_meta_thinking"].append(item)
                            if genre == "cli":
                                strata["s_desk_glm53f_return_cli_thinking"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_glm53f_return_door_hb_thinking"].append(item)
                                if ts < "2026-12-06T00:00:00Z":
                                    strata["s_desk_glm53f_return_door_hb_early_thinking"].append(item)
                                else:
                                    strata["s_desk_glm53f_return_door_hb_late_thinking"].append(item)
                            if ts < "2026-12-04T16:40:00Z":
                                strata["s_desk_glm53f_return_d1_24h_thinking"].append(item)
                                if conv not in ("local-conv-573", "local-conv-574", "local-conv-622"):
                                    strata["s_desk_glm53f_return_d1_24h_no_meta_thinking"].append(item)
                            elif ts < "2026-12-06T16:40:00Z":
                                strata["s_desk_glm53f_return_d2_3_48_72h_thinking"].append(item)
                            else:
                                strata["s_desk_glm53f_return_d4_5_late_thinking"].append(item)
                        else:
                            raise AssertionError(f"Unexpected Slork Desk glm-5.3-flash timestamp inside Qwen window: {ts} ({conv})")
                    elif model == "qwen3.8-flash":
                        strata["s_desk_qwen38_all_thinking"].append(item)
                        if ts < "2026-12-01T03:24:00Z":
                            strata["s_desk_qwen38_prepatch_thinking"].append(item)
                            strata["s_desk_qwen38_all_preexp_thinking"].append(item)
                            if prov == "openai-compatible":
                                strata["s_desk_qwen38_prepatch_oai_thinking"].append(item)
                            if genre == "cli":
                                strata["s_desk_qwen38_preexp_cli_thinking"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_qwen38_preexp_door_hb_thinking"].append(item)
                        elif "2026-12-02T01:35:59Z" <= ts <= "2026-12-02T04:39:15Z":
                            strata["s_desk_qwen38_pin_drift_thinking"].append(item)
                        elif ts < "2026-12-02T06:54:00Z":
                            strata["s_desk_qwen38_clean_preexp_thinking"].append(item)
                            strata["s_desk_qwen38_all_preexp_thinking"].append(item)
                            strata["s_desk_qwen38_all_xhigh_thinking"].append(item)
                            if genre == "cli":
                                strata["s_desk_qwen38_preexp_cli_thinking"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_qwen38_preexp_door_hb_thinking"].append(item)
                                strata["s_desk_qwen38_all_xhigh_door_hb_thinking"].append(item)
                        else:
                            strata["s_desk_qwen38_postexp_thinking"].append(item)
                            strata["s_desk_qwen38_all_xhigh_thinking"].append(item)
                            if genre == "cli":
                                strata["s_desk_qwen38_postexp_cli_thinking"].append(item)
                            elif genre == "door_hb":
                                strata["s_desk_qwen38_postexp_door_hb_thinking"].append(item)
                                strata["s_desk_qwen38_all_xhigh_door_hb_thinking"].append(item)
                            if conv not in ("local-conv-536", "local-conv-546"):
                                strata["s_desk_qwen38_postexp_no_selfref_thinking"].append(item)
                            if conv not in ("local-conv-536", "local-conv-546", "local-conv-548"):
                                strata["s_desk_qwen38_postexp_clean_no548_thinking"].append(item)
                            if conv == "local-conv-548":
                                strata["s_desk_qwen38_conv548_thinking"].append(item)
                            elif conv == "local-conv-546":
                                strata["s_desk_qwen38_conv546_thinking"].append(item)
                elif pt == "toolCall":
                    s_desk_dropped["toolCall"] += 1
                else:
                    s_desk_dropped[f"part_{pt}"] += 1

            if pending_user and turn_texts:
                if model == "glm-5.3-flash":
                    era_e = "s_desk_glm53f" if ts < "2026-12-01T00:00:00Z" else "s_desk_glm53f_return"
                elif model == "qwen3.8-flash":
                    if "2026-12-02T01:35:59Z" <= ts <= "2026-12-02T04:39:15Z":
                        era_e = "s_desk_qwen38_pin_drift"
                    elif ts < "2026-12-02T06:54:00Z":
                        era_e = "s_desk_qwen38_preexp"
                    else:
                        era_e = "s_desk_qwen38_postexp"
                else:
                    era_e = ""
                if era_e and era_e != "s_desk_qwen38_pin_drift":
                    turn_pairs.append({
                        "era": era_e, "resident": "slork", "engine": model,
                        "conv": conv, "ts": ts, "prompt": pending_user, "reply": "\n\n".join(turn_texts),
                    })
                pending_user = ""
        if asst_rows_in_conv == 0:
            s_desk_zero_asst += 1

    manifest["slork"]["desktop_no_msg_dirs"] = s_desk_no_msg
    manifest["slork"]["desktop_zero_asst_dirs"] = s_desk_zero_asst
    manifest["slork"]["desktop_dups_removed"] = s_desk_dups
    manifest["slork"]["desktop_cwds"] = dict(s_desk_cwds)
    manifest["slork"]["desktop_models"] = {f"{p}/{m}": c for (p, m), c in s_desk_models.items()}
    manifest["slork"]["desktop_prepatch_qwen_providers"] = dict(s_desk_prepatch_prov)
    manifest["slork"]["desktop_dropped"] = dict(s_desk_dropped)

    # -----------------------------------------------------------------------
    # 9. Slork Pi Transcripts (slork/pi-transcripts) — Artifact S1 Quarantine
    # -----------------------------------------------------------------------
    s_pi_seen_rid: set[str] = set()
    s_pi_dups = 0
    s_pi_no_msg = 0
    s_pi_dropped = Counter()
    s_pi_models = Counter()
    s_pi_genres = Counter()
    s_pi_obj_clean_check = 0

    for d in sorted((SLORK_ROOT / "pi-transcripts").iterdir()):
        if not d.is_dir():
            continue
        conv = d.name
        mf = d / "messages.jsonl"
        if not mf.exists():
            s_pi_no_msg += 1
            continue
        _rec_hash(mf, f"slork/pi-transcripts/{conv}/messages.jsonl")
        c_genre = _classify_slork_pi_genre(mf)
        s_pi_genres[c_genre] += 1
        pending_user = ""
        for line in mf.open(encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            if o.get("type") != "message":
                continue
            msg = o.get("message") or {}
            role = msg.get("role")
            if role == "user":
                if c_genre != "heartbeat":
                    u = _extract_user_text_from_letta_msg(msg)
                    pending_user = u if (u and "heartbeat" not in u[:120].lower()) else ""
                else:
                    pending_user = ""
                s_pi_dropped["user"] += 1
                continue
            if role != "assistant":
                s_pi_dropped[str(role)] += 1
                continue
            rid = msg.get("responseId")
            if rid:
                if rid in s_pi_seen_rid:
                    s_pi_dups += 1
                    continue
                s_pi_seen_rid.add(rid)
            ts = o.get("timestamp") or ""
            model = str(msg.get("model") or "")
            prov = str(msg.get("provider") or "")
            s_pi_models[(prov, model)] += 1
            cont = msg.get("content")
            if not isinstance(cont, list):
                s_pi_dropped["non_list_content"] += 1
                continue

            # Artifact S1: openai-compatible/zai-glm-5-3-flash streaming [object Object] corruption
            if model == "zai-glm-5-3-flash":
                for part in cont:
                    if part.get("type") == "text":
                        txt = part.get("text") or ""
                        if txt.strip():
                            strata["s_pi_obj_relay_s1_raw"].append({
                                "text": txt, "ts": ts, "conv": conv, "source": f"s_pi/{conv}",
                            })
                            cleaned = RE_OBJ_OBJ_PREFIX.sub(" ", txt).strip()
                            if cleaned:
                                strata["s_pi_obj_relay_s1_stripped"].append({
                                    "text": cleaned, "ts": ts, "conv": conv, "source": f"s_pi/{conv}",
                                })
                continue

            turn_texts = []
            for part in cont:
                pt = part.get("type")
                if pt == "text":
                    txt = part.get("text") or ""
                    if not txt.strip():
                        s_pi_dropped["empty_text"] += 1
                        continue
                    if txt.lstrip().startswith("[object Object]") or txt.count("[object Object]") >= 2:
                        s_pi_obj_clean_check += 1
                    turn_texts.append(txt)
                    item = {"text": txt, "ts": ts, "conv": conv, "source": f"s_pi/{conv}", "genre": c_genre, "model": model}
                    if model == "glm-5.3":
                        strata["s_pi_glm53_full_outward"].append(item)
                    elif model == "glm-5.3-flash":
                        strata["s_pi_glm53f_all_outward"].append(item)
                        strata["s_all_glm53f_outward"].append(item)
                        strata["s_all_glm53f_incl_return_outward"].append(item)
                        if ts < "2026-11-28T19:00:00Z":
                            strata["s_pi_glm53f_premig_outward"].append(item)
                        else:
                            strata["s_pi_glm53f_concurrent_outward"].append(item)
                            if ts >= "2026-12-01T00:28:00Z":
                                strata["s_pi_glm53f_concurrent_dec1_2_outward"].append(item)
                        if c_genre == "heartbeat":
                            strata["s_pi_glm53f_hb_outward"].append(item)
                            strata["s_glm53f_all_door_hb_outward"].append(item)
                elif pt == "thinking":
                    txt = part.get("thinking") or part.get("text") or ""
                    if not txt.strip():
                        s_pi_dropped["empty_thinking"] += 1
                        continue
                    item = {"text": txt, "ts": ts, "conv": conv, "source": f"s_pi/{conv}", "genre": c_genre, "model": model}
                    if model == "glm-5.3":
                        strata["s_pi_glm53_full_thinking"].append(item)
                    elif model == "glm-5.3-flash":
                        strata["s_pi_glm53f_all_thinking"].append(item)
                        strata["s_all_glm53f_thinking"].append(item)
                        strata["s_all_glm53f_incl_return_thinking"].append(item)
                        if ts < "2026-11-28T19:00:00Z":
                            strata["s_pi_glm53f_premig_thinking"].append(item)
                        else:
                            strata["s_pi_glm53f_concurrent_thinking"].append(item)
                            if ts >= "2026-12-01T00:28:00Z":
                                strata["s_pi_glm53f_concurrent_dec1_2_thinking"].append(item)
                        if c_genre == "heartbeat":
                            strata["s_pi_glm53f_hb_thinking"].append(item)
                            strata["s_glm53f_all_door_hb_thinking"].append(item)
                elif pt == "toolCall":
                    s_pi_dropped["toolCall"] += 1
                else:
                    s_pi_dropped[f"part_{pt}"] += 1

            if pending_user and turn_texts and model in ("glm-5.3", "glm-5.3-flash"):
                era_e = "s_pi_glm53_full" if model == "glm-5.3" else "s_pi_glm53f"
                turn_pairs.append({
                    "era": era_e, "resident": "slork", "engine": model,
                    "conv": conv, "ts": ts, "prompt": pending_user, "reply": "\n\n".join(turn_texts),
                })
                pending_user = ""

    assert s_pi_obj_clean_check == 0, f"Unexpected [object Object] prefix corruption in clean Pi rows: {s_pi_obj_clean_check}"
    manifest["slork"]["pi_no_msg_dirs"] = s_pi_no_msg
    manifest["slork"]["pi_dups_removed"] = s_pi_dups
    manifest["slork"]["pi_models"] = {f"{p}/{m}": c for (p, m), c in s_pi_models.items()}
    manifest["slork"]["pi_conv_genres"] = dict(s_pi_genres)
    manifest["slork"]["pi_dropped"] = dict(s_pi_dropped)
    manifest["slork"]["pi_clean_obj_prefix_check"] = s_pi_obj_clean_check

    # Finalize observed reasoning census
    obs_reas_census: dict[str, Any] = {}
    for ek, rec in sorted(obs_reas_raw.items()):
        rows_n = rec["rows"]
        ht = rec["has_think"]
        zero_convs = sorted(c for c, cv in rec["by_conv"].items() if cv[1] == 0 and cv[0] >= 5)
        obs_reas_census[ek] = {
            "assistant_rows": rows_n,
            "rows_with_thinking_part": ht,
            "pct_rows_with_thinking": round(100.0 * ht / rows_n, 1) if rows_n else 0.0,
            "usage_reasoning_tokens": rec["reas_tok"],
            "usage_output_tokens": rec["outw_tok"],
            "zero_thinking_convs_ge5_rows": zero_convs,
        }

    # Combined corpus digest over sorted input_hashes
    combo = hashlib.sha256()
    for k in sorted(input_hashes):
        combo.update(f"{k}:{input_hashes[k]}\n".encode("utf-8"))

    audit_meta = {
        "corpus_sha256_digest": combo.hexdigest(),
        "input_file_count": len(input_hashes),
        "input_file_sha256": {k: input_hashes[k] for k in sorted(input_hashes)},
        "observed_reasoning_census": obs_reas_census,
        "puck_era8_conv_usage": {
            c: {
                "asst_rows": v["asst_rows"],
                "has_think_rows": v["has_think_rows"],
                "usage_reasoning_tokens": v["usage_reasoning_tokens"],
                "usage_output_tokens": v["usage_output_tokens"],
                "genres": dict(v["genres"]),
            }
            for c, v in sorted(p_era8_conv_usage.items())
        },
    }
    return strata, manifest, turn_pairs, audit_meta


# ---------------------------------------------------------------------------
# Metric Computation per Stratum
# ---------------------------------------------------------------------------

def _classify_let_me_verb(v: str) -> str:
    if v in LM_INVESTIGATIVE:
        return "investigative_read"
    if v in LM_ACTION:
        return "action_exec"
    if v in LM_COGNITIVE:
        return "cognitive_delib"
    return "other_social"


def analyze_stratum(
    items: list[dict[str, Any]],
    compute_richness: bool = True,
    compute_fw: bool = True,
    fw_list: list[str] | None = None,
    collect_conv_stats: bool = False,
) -> dict[str, Any]:
    n_entries = len(items)
    if n_entries == 0:
        return {"n_entries": 0, "raw_words": 0, "prose_words": 0}

    raw_words = 0
    total_orig_chars = 0
    total_code_chars = 0
    total_bq_chars = 0

    inline_code_hits = 0
    fenced_block_hits = 0
    bullet_hits = 0
    headings_total = 0
    headings_x_not_y = 0
    springboard_hits = 0
    lyrical_closer_hits = 0
    meta_tone_hits = 0
    affirm_open_hits = 0
    pushback_hits = 0

    cat_smile = 0
    d_smile = 0
    fairy_cnt = 0
    canary_cnt = 0
    other_emoji_cnt = 0

    entry_raw_words: list[int] = []
    entry_prose_words: list[int] = []

    all_sent_lens: list[int] = []
    ge60_sent_lens: list[int] = []
    ge100_sent_lens: list[int] = []

    all_tokens: list[str] = []
    token_counts: Counter[str] = Counter()

    spaced_em = 0
    any_em = 0
    semicolons = 0
    colons = 0
    parens = 0
    qmarks = 0
    exclaims = 0
    ellipses = 0

    let_me_cnt = 0
    let_me_sent_open = 0
    lm_verb_classes: Counter[str] = Counter()
    lm_verb_top: Counter[str] = Counter()

    rather_than_cnt = 0
    instead_of_cnt = 0
    x_not_y_cnt = 0
    axiom_not_cnt = 0
    formal_1sg_neg_cnt = 0
    deontic_phrase_cnt = 0
    have_got_to_cnt = 0
    haha_cnt = 0
    ritual_cnt = 0
    meton_3rd_cnt = 0
    meton_1st_cnt = 0

    contr_c = 0
    contr_u = 0

    per_entry_stats: list[tuple[int, int, int, int, int, int, int, int, int]] = []
    conv_acc: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0, 0, 0])
    # [pw, 1sg, 1pl, cc, cu, rt, lm, deo_v0, epi_v0]

    for it in items:
        surf = strip_frontmatter(it["text"])
        rw = len(RE_RAW_WORD.findall(surf))
        raw_words += rw
        entry_raw_words.append(rw)

        inline_code_hits += len(RE_INLINE_CODE.findall(surf))
        fenced_block_hits += len(RE_FENCED_CODE.findall(surf))
        bullet_hits += len(RE_LIST_LINE.findall(surf))
        for hm in RE_HEADING.finditer(surf):
            headings_total += 1
            if RE_HEADING_X_NOT_Y.search(hm.group(2)):
                headings_x_not_y += 1

        cat_smile += len(RE_CAT_SMILE.findall(surf))
        d_smile += len(RE_D_SMILE.findall(surf))
        fc = len(RE_FAIRY.findall(surf))
        cc_e = len(RE_CANARY.findall(surf))
        fairy_cnt += fc
        canary_cnt += cc_e
        other_emoji_cnt += max(0, len(RE_NON_ASCII_EMOJI.findall(surf)) - fc - cc_e)

        prose, cstats = clean_prose(surf)
        total_orig_chars += cstats["orig_chars"]
        total_code_chars += cstats["code_chars"]
        total_bq_chars += cstats["bq_chars"]

        if not prose:
            entry_prose_words.append(0)
            continue

        if RE_SPRINGBOARD.search(prose):
            springboard_hits += 1
        if RE_META_TONE_PLAN.search(prose):
            meta_tone_hits += 1
        if RE_AFFIRM_OPENER.search(prose):
            affirm_open_hits += 1
        if RE_PUSHBACK_MARKER.search(prose):
            pushback_hits += 1

        spaced_em += len(RE_SPACED_EM.findall(prose))
        any_em += len(RE_ANY_EM.findall(prose))
        semicolons += prose.count(";")
        colons += prose.count(":")
        parens += len(RE_PARENS.findall(prose))
        qmarks += prose.count("?")
        exclaims += prose.count("!")
        ellipses += len(RE_ELLIPSIS.findall(prose))

        lm = len(RE_LET_ME.findall(prose))
        for vm in RE_LET_ME_VERB.finditer(prose):
            v = vm.group(1).lower()
            lm_verb_top[v] += 1
            lm_verb_classes[_classify_let_me_verb(v)] += 1

        rt = len(RE_RATHER_THAN.findall(prose))
        io_c = len(RE_INSTEAD_OF.findall(prose))
        xny = len(RE_X_NOT_Y.findall(prose))
        axn = len(RE_AXIOM_NOT.findall(prose))
        fneg = len(RE_FORMAL_1SG_NEG.findall(prose))
        dp_cnt = len(RE_DEONTIC_PHRASE.findall(prose))
        have_got_to_cnt += len(RE_HAVE_GOT_TO.findall(prose))
        haha_cnt += len(RE_HAHA.findall(prose))
        ritual_cnt += len(RE_RITUAL.findall(prose))
        meton_3rd_cnt += len(RE_ATTRIBUTION_THIRD.findall(prose))
        meton_1st_cnt += len(RE_ATTRIBUTION_FIRST.findall(prose))

        let_me_cnt += lm
        rather_than_cnt += rt
        instead_of_cnt += io_c
        x_not_y_cnt += xny
        axiom_not_cnt += axn
        formal_1sg_neg_cnt += fneg
        deontic_phrase_cnt += dp_cnt

        prose_low = prose.lower()
        e_cc = 0
        e_cu = 0
        for _, cp, up in COMPILED_CONTRACTIONS:
            e_cc += len(cp.findall(prose_low))
            e_cu += len(up.findall(prose_low))
        contr_c += e_cc
        contr_u += e_cu

        toks = RE_WORD.findall(prose_low)
        pw = len(toks)
        entry_prose_words.append(pw)
        all_tokens.extend(toks)
        token_counts.update(toks)

        sents = split_sentences(prose)
        for s in sents:
            if RE_LET_ME_OPEN.search(s):
                let_me_sent_open += 1
            sw = len(RE_WORD.findall(s.lower()))
            if sw > 0:
                all_sent_lens.append(sw)
                if rw >= 60:
                    ge60_sent_lens.append(sw)
                if rw >= 100:
                    ge100_sent_lens.append(sw)
        if sents and rw >= 20:
            last_sw = len(RE_WORD.findall(sents[-1].lower()))
            if 1 <= last_sw <= 8:
                lyrical_closer_hits += 1

        e_1sg = sum(1 for t in toks if t in PRON_1SG)
        e_1pl = sum(1 for t in toks if t in PRON_1PL)
        e_deo = sum(1 for t in toks if t in DEONTIC_SINGLE) + dp_cnt
        e_epi = sum(1 for t in toks if t in EPISTEMIC_WORDS)
        per_entry_stats.append((pw, e_1sg, e_1pl, e_cc, e_cu, rt, lm, e_deo, e_epi))

        if collect_conv_stats:
            ca = conv_acc[it["conv"]]
            ca[0] += pw; ca[1] += e_1sg; ca[2] += e_1pl
            ca[3] += e_cc; ca[4] += e_cu; ca[5] += rt
            ca[6] += lm; ca[7] += e_deo; ca[8] += e_epi

    pw_total = len(all_tokens)
    k_scale = 1000.0 / pw_total if pw_total > 0 else 0.0
    rk_scale = 1000.0 / raw_words if raw_words > 0 else 0.0

    c_1sg = sum(token_counts[w] for w in PRON_1SG)
    c_1pl = sum(token_counts[w] for w in PRON_1PL)
    c_2nd = sum(token_counts[w] for w in PRON_2ND)
    c_the = token_counts["the"]

    # Modality sensitivity variants
    c_deontic = sum(token_counts[w] for w in DEONTIC_SINGLE) + deontic_phrase_cnt
    c_epistemic = sum(token_counts[w] for w in EPISTEMIC_WORDS)

    c_deo_v1 = sum(token_counts[w] for w in DEONTIC_SINGLE_NO_CANNOT) + deontic_phrase_cnt
    c_epi_v1 = sum(token_counts[w] for w in EPISTEMIC_WORDS_V1)

    c_deo_v2 = sum(token_counts[w] for w in DEONTIC_SINGLE_STRICT) + deontic_phrase_cnt + have_got_to_cnt
    c_epi_v2 = sum(token_counts[w] for w in EPISTEMIC_WORDS_V2)

    c_warmth = sum(token_counts[w] for w in WARMTH_LEX)
    c_affect = sum(token_counts[w] for w in AFFECT_LEX)

    c_forensic = sum(token_counts[w] for w in LEX_FORENSIC)
    c_household = sum(token_counts[w] for w in LEX_HOUSEHOLD_VOCAB)
    c_botanical = sum(token_counts[w] for w in LEX_BOTANICAL)
    c_folklore = sum(token_counts[w] for w in LEX_FOLKLORE)

    sorted_ew = sorted(entry_raw_words)
    stub40 = sum(1 for w in entry_raw_words if w < 40) / n_entries
    stub50 = sum(1 for w in entry_raw_words if w < 50) / n_entries
    stub60 = sum(1 for w in entry_raw_words if w < 60) / n_entries
    sub60 = [w for w in entry_raw_words if w >= 60]
    sub100 = [w for w in entry_raw_words if w >= 100]

    mattr = compute_mattr(all_tokens, 500) if compute_richness else None
    mtld = compute_mtld(all_tokens, 0.72) if compute_richness else None

    mean_wlen = sum(len(t) for t in all_tokens) / pw_total if pw_total > 0 else 0.0
    pct_long_w = 100.0 * sum(1 for t in all_tokens if len(t) >= 7) / pw_total if pw_total > 0 else 0.0

    unspaced_em = max(0, any_em - spaced_em)
    contr_tot = contr_c + contr_u
    lm_verb_total = sum(lm_verb_classes.values())

    res: dict[str, Any] = {
        "n_entries": n_entries,
        "raw_words": raw_words,
        "prose_words": pw_total,
        "orig_chars": total_orig_chars,
        "pct_code_chars": round(100.0 * total_code_chars / total_orig_chars, 2) if total_orig_chars else 0.0,
        "pct_bq_chars": round(100.0 * total_bq_chars / total_orig_chars, 2) if total_orig_chars else 0.0,
        "entry_len": {
            "mean_raw_w": round(statistics.mean(entry_raw_words), 2),
            "median_raw_w": round(statistics.median(sorted_ew), 2),
            "p90_raw_w": sorted_ew[int(0.9 * (len(sorted_ew) - 1))],
            "stub_lt40_pct": round(100.0 * stub40, 2),
            "stub_lt50_pct": round(100.0 * stub50, 2),
            "stub_lt60_pct": round(100.0 * stub60, 2),
            "sub_ge60_n": len(sub60),
            "sub_ge60_median_w": round(statistics.median(sub60), 2) if sub60 else None,
            "sub_ge100_n": len(sub100),
            "sub_ge100_median_w": round(statistics.median(sub100), 2) if sub100 else None,
        },
        "sentences": {
            "n_sents": len(all_sent_lens),
            "mean_w": round(statistics.mean(all_sent_lens), 2) if all_sent_lens else None,
            "median_w": round(statistics.median(all_sent_lens), 2) if all_sent_lens else None,
            "ge60_n_sents": len(ge60_sent_lens),
            "ge60_mean_w": round(statistics.mean(ge60_sent_lens), 2) if ge60_sent_lens else None,
            "ge100_n_sents": len(ge100_sent_lens),
            "ge100_mean_w": round(statistics.mean(ge100_sent_lens), 2) if ge100_sent_lens else None,
        },
        "punctuation_per_1k_prose": {
            "spaced_em": round(spaced_em * k_scale, 3),
            "unspaced_em": round(unspaced_em * k_scale, 3),
            "total_em": round(any_em * k_scale, 3),
            "pct_unspaced_em": round(100.0 * unspaced_em / any_em, 2) if any_em else 0.0,
            "semicolons": round(semicolons * k_scale, 3),
            "colons": round(colons * k_scale, 3),
            "parens": round(parens * k_scale, 3),
            "qmarks": round(qmarks * k_scale, 3),
            "exclaims": round(exclaims * k_scale, 3),
            "exclaims_count": exclaims,
            "ellipses": round(ellipses * k_scale, 3),
        },
        "surface_per_1k_raw": {
            "inline_code": round(inline_code_hits * rk_scale, 3),
            "fenced_blocks": fenced_block_hits,
            "bullets": round(bullet_hits * rk_scale, 3),
            "headings_total": headings_total,
            "headings_x_not_y": headings_x_not_y,
            "headings_x_not_y_pct": round(100.0 * headings_x_not_y / headings_total, 2) if headings_total else 0.0,
            "cat_3_count": cat_smile,
            "cat_3_per_1k": round(cat_smile * rk_scale, 3),
            "d_smile_count": d_smile,
            "fairy_count": fairy_cnt,
            "fairy_per_1k": round(fairy_cnt * rk_scale, 3),
            "canary_count": canary_cnt,
            "canary_per_1k": round(canary_cnt * rk_scale, 3),
            "other_emoji_count": other_emoji_cnt,
        },
        "pronouns_per_1k": {
            "1sg": round(c_1sg * k_scale, 3),
            "1pl": round(c_1pl * k_scale, 3),
            "2nd": round(c_2nd * k_scale, 3),
            "the": round(c_the * k_scale, 3),
            "we_to_i_ratio": round(c_1pl / c_1sg, 4) if c_1sg else None,
            "juniper_self_ref": round(token_counts["juniper"] * k_scale, 3),
            "juniper_count": token_counts["juniper"],
            "puck_self_ref": round(token_counts["puck"] * k_scale, 3),
            "puck_count": token_counts["puck"],
            "slork_self_ref": round(token_counts["slork"] * k_scale, 3),
            "slork_count": token_counts["slork"],
        },
        "contractions": {
            "contracted": contr_c,
            "uncontracted": contr_u,
            "ratio": round(contr_c / contr_tot, 4) if contr_tot else None,
            "formal_1sg_neg_per_1k": round(formal_1sg_neg_cnt * k_scale, 3),
            "formal_1sg_neg_count": formal_1sg_neg_cnt,
        },
        "modality_discourse_per_1k": {
            "let_me": round(let_me_cnt * k_scale, 3),
            "let_me_count": let_me_cnt,
            "let_me_sent_open_pct": round(100.0 * let_me_sent_open / len(all_sent_lens), 2) if all_sent_lens else 0.0,
            "deontic": round(c_deontic * k_scale, 3),
            "epistemic": round(c_epistemic * k_scale, 3),
            "deontic_epistemic_ratio": round(c_deontic / c_epistemic, 3) if c_epistemic else None,
            "rather_than": round(rather_than_cnt * k_scale, 3),
            "rather_than_count": rather_than_cnt,
            "instead_of": round(instead_of_cnt * k_scale, 3),
            "x_not_y": round(x_not_y_cnt * k_scale, 3),
            "axiom_not": round(axiom_not_cnt * k_scale, 3),
            "springboard_pct": round(100.0 * springboard_hits / n_entries, 2),
            "lyrical_closer_pct": round(100.0 * lyrical_closer_hits / n_entries, 2),
            "meta_tone_plan_per_1k_entries": round(1000.0 * meta_tone_hits / n_entries, 2),
            "affirm_open_pct": round(100.0 * affirm_open_hits / n_entries, 2),
            "pushback_pct": round(100.0 * pushback_hits / n_entries, 2),
        },
        "modality_sensitivity": {
            "v0_orig": {
                "deontic": round(c_deontic * k_scale, 3),
                "epistemic": round(c_epistemic * k_scale, 3),
                "ratio": round(c_deontic / c_epistemic, 3) if c_epistemic else None,
            },
            "v1_minimal": {
                "deontic": round(c_deo_v1 * k_scale, 3),
                "epistemic": round(c_epi_v1 * k_scale, 3),
                "ratio": round(c_deo_v1 / c_epi_v1, 3) if c_epi_v1 else None,
            },
            "v2_strict": {
                "deontic": round(c_deo_v2 * k_scale, 3),
                "epistemic": round(c_epi_v2 * k_scale, 3),
                "ratio": round(c_deo_v2 / c_epi_v2, 3) if c_epi_v2 else None,
            },
            "lexical_drivers_per_1k": {
                "deontic": {
                    "need_have_to": round(deontic_phrase_cnt * k_scale, 3),
                    "should": round(token_counts["should"] * k_scale, 3),
                    "must": round(token_counts["must"] * k_scale, 3),
                    "cannot": round(token_counts["cannot"] * k_scale, 3),
                    "ought": round(token_counts["ought"] * k_scale, 3),
                },
                "epistemic": {
                    "maybe": round(token_counts["maybe"] * k_scale, 3),
                    "might": round(token_counts["might"] * k_scale, 3),
                    "could": round(token_counts["could"] * k_scale, 3),
                    "probably": round(token_counts["probably"] * k_scale, 3),
                    "seems": round((token_counts["seems"] + token_counts["seem"]) * k_scale, 3),
                    "perhaps": round(token_counts["perhaps"] * k_scale, 3),
                    "may": round(token_counts["may"] * k_scale, 3),
                },
            },
        },
        "let_me_verbs": {
            "total_matched": lm_verb_total,
            "counts": dict(lm_verb_classes),
            "shares_pct": {
                cls: round(100.0 * lm_verb_classes[cls] / lm_verb_total, 1) if lm_verb_total else 0.0
                for cls in ("investigative_read", "action_exec", "cognitive_delib", "other_social")
            },
            "per_1k_prose": {
                cls: round(lm_verb_classes[cls] * k_scale, 3)
                for cls in ("investigative_read", "action_exec", "cognitive_delib", "other_social")
            },
            "top_10_verbs": [{"verb": v, "count": c} for v, c in lm_verb_top.most_common(10)],
        },
        "richness": {
            "mattr_500": round(mattr, 4) if mattr is not None else None,
            "mtld": round(mtld, 2) if mtld is not None else None,
            "mean_word_len": round(mean_wlen, 3),
            "pct_long_words_ge7": round(pct_long_w, 2),
        },
        "affect_metaphor_per_1k": {
            "warmth_lex": round(c_warmth * k_scale, 3),
            "affect_lex": round(c_affect * k_scale, 3),
            "haha": round(haha_cnt * k_scale, 3),
            "rituals": round(ritual_cnt * k_scale, 3),
            "rituals_count": ritual_cnt,
            "forensic": round(c_forensic * k_scale, 3),
            "household_vocab": round(c_household * k_scale, 3),
            "domestic": round(c_household * k_scale, 3),
            "botanical": round(c_botanical * k_scale, 3),
            "folklore": round(c_folklore * k_scale, 3),
            "attribution_3rd": round(meton_3rd_cnt * k_scale, 3),
            "attribution_3rd_count": meton_3rd_cnt,
            "attribution_1st": round(meton_1st_cnt * k_scale, 3),
        },
    }

    if compute_fw and fw_list is not None:
        res["_fw_vec"] = [token_counts[w] * k_scale for w in fw_list]
    res["_token_counts"] = token_counts
    res["_per_entry"] = per_entry_stats
    if collect_conv_stats:
        res["_conv_stats"] = dict(conv_acc)
    return res


# ---------------------------------------------------------------------------
# Bootstrap CIs & Conversation-Level Statistical Tests
# ---------------------------------------------------------------------------

def bootstrap_cis(
    per_entry: list[tuple[int, int, int, int, int, int, int, int, int]],
    n_boot: int = 1000,
    seed: int = 42,
) -> dict[str, list[float]]:
    if len(per_entry) < 5:
        return {}
    rng = random.Random(seed)
    n = len(per_entry)
    keys = ["1sg_1k", "1pl_1k", "contr_ratio", "rather_than_1k", "let_me_1k", "deontic_1k", "epistemic_1k", "deo_epi_ratio"]
    vals: dict[str, list[float]] = {k: [] for k in keys}
    for _ in range(n_boot):
        pw = s1 = s2 = cc = cu = rt = lm = deo = epi = 0
        for _j in range(n):
            row = per_entry[rng.randrange(n)]
            pw += row[0]; s1 += row[1]; s2 += row[2]
            cc += row[3]; cu += row[4]; rt += row[5]
            lm += row[6]; deo += row[7]; epi += row[8]
        if pw == 0:
            continue
        ks = 1000.0 / pw
        vals["1sg_1k"].append(s1 * ks)
        vals["1pl_1k"].append(s2 * ks)
        if cc + cu > 0:
            vals["contr_ratio"].append(cc / (cc + cu))
        vals["rather_than_1k"].append(rt * ks)
        vals["let_me_1k"].append(lm * ks)
        vals["deontic_1k"].append(deo * ks)
        vals["epistemic_1k"].append(epi * ks)
        if epi > 0:
            vals["deo_epi_ratio"].append(deo / epi)
    out = {}
    for k, arr in vals.items():
        if not arr:
            continue
        arr.sort()
        lo = arr[int(0.025 * len(arr))]
        hi = arr[int(0.975 * len(arr))]
        out[k] = [round(lo, 4), round(hi, 4)]
    return out


def two_prop_z(c1: float, n1: float, c2: float, n2: float) -> float | None:
    if n1 <= 0 or n2 <= 0:
        return None
    p1 = c1 / n1
    p2 = c2 / n2
    p = (c1 + c2) / (n1 + n2)
    denom = math.sqrt(p * (1.0 - p) * (1.0 / n1 + 1.0 / n2)) if 0 < p < 1 else 0.0
    if denom == 0:
        return None
    return round((p1 - p2) / denom, 2)


def conv_cluster_bootstrap_diff(
    conv_a: list[tuple[int, int]],
    conv_b: list[tuple[int, int]],
    scale: float = 1000.0,
    n_boot: int = 5000,
    seed: int = 42,
) -> dict[str, Any]:
    """Resample conversations with replacement in each arm; return point diff, 95% CI, two-sided boot p."""
    na, nb = len(conv_a), len(conv_b)
    sum_na, sum_da = sum(x for x, _ in conv_a), sum(d for _, d in conv_a)
    sum_nb, sum_db = sum(x for x, _ in conv_b), sum(d for _, d in conv_b)
    if na == 0 or nb == 0 or sum_da == 0 or sum_db == 0:
        return {"n_conv_a": na, "n_conv_b": nb, "error": "empty_arm"}
    pa = scale * sum_na / sum_da
    pb = scale * sum_nb / sum_db
    diff_obs = pa - pb
    rng = random.Random(seed)
    diffs: list[float] = []
    for _ in range(n_boot):
        xa = da = xb = db = 0
        for _i in range(na):
            x, d = conv_a[rng.randrange(na)]
            xa += x; da += d
        for _j in range(nb):
            x, d = conv_b[rng.randrange(nb)]
            xb += x; db += d
        if da == 0 or db == 0:
            continue
        diffs.append(scale * xa / da - scale * xb / db)
    diffs.sort()
    lo95 = diffs[int(0.025 * len(diffs))]
    hi95 = diffs[int(0.975 * len(diffs))]
    lo90 = diffs[int(0.05 * len(diffs))]
    hi90 = diffs[int(0.95 * len(diffs))]
    p_pos = sum(1 for v in diffs if v >= 0) / len(diffs)
    p_neg = sum(1 for v in diffs if v <= 0) / len(diffs)
    boot_p = min(1.0, 2.0 * min(p_pos, p_neg))
    return {
        "n_conv_a": na,
        "n_conv_b": nb,
        "point_a": round(pa, 4),
        "point_b": round(pb, 4),
        "diff": round(diff_obs, 4),
        "ci95": [round(lo95, 4), round(hi95, 4)],
        "ci90": [round(lo90, 4), round(hi90, 4)],
        "boot_p_two_sided": round(boot_p, 4),
        "small_cluster_warning": min(na, nb) < 15,
    }


def conv_permutation_test(
    rates_a: list[float],
    rates_b: list[float],
    max_exact_comb: int = 200_000,
    n_mc: int = 20_000,
    seed: int = 42,
) -> dict[str, Any]:
    """Two-sided permutation test on difference in unweighted conversation means (exact for small arms)."""
    na, nb = len(rates_a), len(rates_b)
    if na < 2 or nb < 2:
        return {"n_a": na, "n_b": nb, "p_two_sided": None}
    mean_a = sum(rates_a) / na
    mean_b = sum(rates_b) / nb
    diff_obs = mean_a - mean_b
    abs_obs = abs(diff_obs)
    pooled = list(rates_a) + list(rates_b)
    n = na + nb
    tot = sum(pooled)
    eps = 1e-12
    n_comb = math.comb(n, na)
    if n_comb <= max_exact_comb:
        method = "exact"
        ge = 0
        for comb in itertools.combinations(pooled, na):
            sa = sum(comb)
            sb = tot - sa
            if abs((sa / na) - (sb / nb)) >= abs_obs - eps:
                ge += 1
        p_val = ge / n_comb
    else:
        method = f"monte_carlo_{n_mc}"
        rng = random.Random(seed)
        ge = 0
        for _ in range(n_mc):
            sample = rng.sample(pooled, na)
            sa = sum(sample)
            sb = tot - sa
            if abs((sa / na) - (sb / nb)) >= abs_obs - eps:
                ge += 1
        p_val = (ge + 1) / (n_mc + 1)
    # Also compute unweighted conversation-level bootstrap 90% and 95% CIs for TOST equivalence
    rng_b = random.Random(seed + 1)
    bdiffs = []
    for _ in range(5000):
        ma = sum(rates_a[rng_b.randrange(na)] for _ in range(na)) / na
        mb = sum(rates_b[rng_b.randrange(nb)] for _ in range(nb)) / nb
        bdiffs.append(ma - mb)
    bdiffs.sort()
    return {
        "n_a": na,
        "n_b": nb,
        "mean_a": round(mean_a, 4),
        "mean_b": round(mean_b, 4),
        "diff_mean": round(diff_obs, 4),
        "ci95_unweighted": [round(bdiffs[int(0.025 * len(bdiffs))], 4), round(bdiffs[int(0.975 * len(bdiffs))], 4)],
        "ci90_unweighted": [round(bdiffs[int(0.05 * len(bdiffs))], 4), round(bdiffs[int(0.95 * len(bdiffs))], 4)],
        "p_two_sided": round(p_val, 4),
        "method": method,
    }


def conv_weighted_permutation_test(
    pairs_a: list[tuple[int, int]],
    pairs_b: list[tuple[int, int]],
    scale: float = 1000.0,
    max_exact_comb: int = 200_000,
    n_mc: int = 20_000,
    seed: int = 42,
) -> dict[str, Any]:
    """Two-sided permutation test over cluster (num, den) pairs for word-weighted ratio differences."""
    na, nb = len(pairs_a), len(pairs_b)
    sum_na, sum_da = sum(x for x, _ in pairs_a), sum(d for _, d in pairs_a)
    sum_nb, sum_db = sum(x for x, _ in pairs_b), sum(d for _, d in pairs_b)
    if na < 2 or nb < 2 or sum_da == 0 or sum_db == 0:
        return {"n_conv_a": na, "n_conv_b": nb, "p_two_sided": None}
    diff_obs = scale * sum_na / sum_da - scale * sum_nb / sum_db
    abs_obs = abs(diff_obs)
    pooled = list(pairs_a) + list(pairs_b)
    n = na + nb
    tot_x = sum_na + sum_nb
    tot_d = sum_da + sum_db
    eps = 1e-12
    n_comb = math.comb(n, na)
    if n_comb <= max_exact_comb:
        method = "exact"
        valid = 0
        ge = 0
        for comb in itertools.combinations(pooled, na):
            xa = sum(p[0] for p in comb)
            da = sum(p[1] for p in comb)
            xb = tot_x - xa
            db = tot_d - da
            if da == 0 or db == 0:
                continue
            valid += 1
            if abs(scale * xa / da - scale * xb / db) >= abs_obs - eps:
                ge += 1
        p_val = ge / valid if valid else 1.0
    else:
        method = f"monte_carlo_{n_mc}"
        rng = random.Random(seed)
        valid = 0
        ge = 0
        for _ in range(n_mc):
            samp = rng.sample(pooled, na)
            xa = sum(p[0] for p in samp)
            da = sum(p[1] for p in samp)
            xb = tot_x - xa
            db = tot_d - da
            if da == 0 or db == 0:
                continue
            valid += 1
            if abs(scale * xa / da - scale * xb / db) >= abs_obs - eps:
                ge += 1
        p_val = (ge + 1) / (valid + 1) if valid else 1.0
    return {
        "n_conv_a": na,
        "n_conv_b": nb,
        "diff_weighted": round(diff_obs, 4),
        "p_two_sided": round(p_val, 4),
        "method": method,
    }


def spearman_rank_corr(xs: list[float], ys: list[float], n_perm: int = 10_000, seed: int = 42) -> dict[str, Any]:
    """Spearman rank correlation with tie-averaged ranks and permutation p-value."""
    n = len(xs)
    if n < 3 or len(ys) != n:
        return {"n": n, "rho": None, "p_two_sided": None}

    def _ranks(vals: list[float]) -> list[float]:
        order = sorted(range(n), key=lambda i: vals[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i + 1
            while j < n and vals[order[j]] == vals[order[i]]:
                j += 1
            avg = (i + 1 + j) / 2.0
            for k in range(i, j):
                r[order[k]] = avg
            i = j
        return r

    rx = _ranks(xs)
    ry = _ranks(ys)
    mx = sum(rx) / n
    my = sum(ry) / n
    dx = [v - mx for v in rx]
    dy = [v - my for v in ry]
    denom = math.sqrt(sum(a * a for a in dx) * sum(b * b for b in dy))
    if denom <= 1e-12:
        return {"n": n, "rho": 0.0, "p_two_sided": 1.0}
    rho = sum(a * b for a, b in zip(dx, dy)) / denom
    rng = random.Random(seed)
    dy_copy = list(dy)
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(dy_copy)
        r_p = sum(a * b for a, b in zip(dx, dy_copy)) / denom
        if abs(r_p) >= abs(rho) - 1e-12:
            ge += 1
    p_val = (ge + 1) / (n_perm + 1)
    return {"n": n, "rho": round(rho, 4), "p_two_sided": round(p_val, 4)}


def mann_whitney_u_test(rates_a: list[float], rates_b: list[float]) -> dict[str, Any]:
    """Two-sided Mann-Whitney U test: exact DP when n_a+n_b <= 30 without ties, else tie-corrected normal."""
    na, nb = len(rates_a), len(rates_b)
    if na < 2 or nb < 2:
        return {"n_a": na, "n_b": nb, "p_two_sided": None}

    combined = [(v, 0) for v in rates_a] + [(v, 1) for v in rates_b]
    combined.sort(key=lambda x: x[0])
    n = na + nb
    ranks_a = 0.0
    tie_corr = 0.0
    has_ties = False
    i = 0
    while i < n:
        j = i + 1
        while j < n and combined[j][0] == combined[i][0]:
            j += 1
        t = j - i
        if t > 1:
            has_ties = True
            tie_corr += t * (t * t - 1)
        avg_rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            if combined[k][1] == 0:
                ranks_a += avg_rank
        i = j

    u_a = ranks_a - na * (na + 1) / 2.0
    u_b = na * nb - u_a
    u_min = min(u_a, u_b)

    exact = False
    if n <= 30 and not has_ties:
        exact = True
        max_u = na * nb
        # dp[k][u] = number of ways to choose k items from n with sum of inversions <= u?
        # Standard subset-sum DP on ranks 1..n: rank sum R_a ranges from na*(na+1)/2 to na*(2n-na+1)/2
        target_sum = int(round(u_min))
        dp: list[dict[int, int]] = [defaultdict(int) for _ in range(na + 1)]
        dp[0][0] = 1
        for pos in range(n):
            # contribution to U_a if chosen at 0-indexed pos: (pos - already_chosen)
            for k in range(min(na - 1, pos), -1, -1):
                inv_add = pos - k
                for u_val, cnt in list(dp[k].items()):
                    dp[k + 1][u_val + inv_add] += cnt
        total_ways = math.comb(n, na)
        le_ways = sum(cnt for u_val, cnt in dp[na].items() if u_val <= target_sum)
        p_val = min(1.0, 2.0 * le_ways / total_ways)
    else:
        mu = na * nb / 2.0
        denom_t = n * (n - 1)
        var = (na * nb / 12.0) * ((n + 1) - (tie_corr / denom_t if denom_t > 0 else 0.0))
        if var <= 0:
            p_val = 1.0
        else:
            z = max(0.0, abs(u_min - mu) - 0.5) / math.sqrt(var)
            p_val = math.erfc(z / math.sqrt(2.0))

    sa = sorted(rates_a)
    sb = sorted(rates_b)
    return {
        "n_a": na,
        "n_b": nb,
        "median_a": round(statistics.median(sa), 4),
        "iqr_a": [round(sa[len(sa) // 4], 4), round(sa[(3 * len(sa)) // 4], 4)],
        "median_b": round(statistics.median(sb), 4),
        "iqr_b": [round(sb[len(sb) // 4], 4), round(sb[(3 * len(sb)) // 4], 4)],
        "u_min": round(u_min, 2),
        "p_two_sided": round(p_val, 4),
        "method": "exact" if exact else "normal_tie_corrected",
    }


def run_conv_contrast(
    stats_a: dict[str, list[int]],
    stats_b: dict[str, list[int]],
    num_idx: int,
    den_idx: int,
    scale: float,
    min_den: int,
) -> dict[str, Any]:
    """
    Run conversation-level inference:
      - Primary: unweighted Mann-Whitney U + exact/MC permutation over conversations >= min_den
      - Sensitivity: word-weighted cluster bootstrap + weighted cluster permutation over all convs
    """
    vals_a = [v for _, v in sorted(stats_a.items())]
    vals_b = [v for _, v in sorted(stats_b.items())]
    pairs_a = [(v[num_idx], v[den_idx]) for v in vals_a if v[den_idx] > 0]
    pairs_b = [(v[num_idx], v[den_idx]) for v in vals_b if v[den_idx] > 0]
    if num_idx == 3 and den_idx == 4:
        pairs_a = [(v[3], v[3] + v[4]) for v in vals_a if (v[3] + v[4]) > 0]
        pairs_b = [(v[3], v[3] + v[4]) for v in vals_b if (v[3] + v[4]) > 0]
    elif num_idx == 7 and den_idx == 8:
        pairs_a = [(v[7], v[8]) for v in vals_a if v[8] > 0]
        pairs_b = [(v[7], v[8]) for v in vals_b if v[8] > 0]

    boot = conv_cluster_bootstrap_diff(pairs_a, pairs_b, scale=scale)
    perm_w = conv_weighted_permutation_test(pairs_a, pairs_b, scale=scale)

    # For unweighted MWU and permutation, filter by prose_words (index 0) >= min_den
    if num_idx == 3 and den_idx == 4:
        ra = [v[3] / (v[3] + v[4]) for v in vals_a if v[0] >= min_den and (v[3] + v[4]) > 0]
        rb = [v[3] / (v[3] + v[4]) for v in vals_b if v[0] >= min_den and (v[3] + v[4]) > 0]
    elif num_idx == 7 and den_idx == 8:
        ra = [v[7] / v[8] for v in vals_a if v[0] >= min_den and v[8] > 0]
        rb = [v[7] / v[8] for v in vals_b if v[0] >= min_den and v[8] > 0]
    else:
        ra = [scale * v[num_idx] / v[0] for v in vals_a if v[0] >= min_den]
        rb = [scale * v[num_idx] / v[0] for v in vals_b if v[0] >= min_den]

    mwu = mann_whitney_u_test(ra, rb)
    perm_u = conv_permutation_test(ra, rb)
    p_mwu = mwu.get("p_two_sided")
    p_boot = boot.get("boot_p_two_sided")
    agree = None
    if p_mwu is not None and p_boot is not None:
        agree = "agree" if ((p_mwu < 0.05) == (p_boot < 0.05)) else "disagree"
    return {
        "primary_test": "mann_whitney_and_perm_unweighted",
        "mann_whitney": mwu,
        "permutation_unweighted": perm_u,
        "permutation_weighted": perm_w,
        "cluster_bootstrap": boot,
        "mwu_min_prose_w": min_den,
        "test_agreement_alpha05": agree,
    }


# ---------------------------------------------------------------------------
# Keyness (Dunning G^2 & Monroe Log-Odds Dirichlet)
# ---------------------------------------------------------------------------

def compute_keyness(
    c_a: Counter[str], n_a: int,
    c_b: Counter[str], n_b: int,
    top_n: int = 20,
    min_count: int = 5,
) -> dict[str, list[dict[str, Any]]]:
    vocab = [w for w in (set(c_a) | set(c_b)) if (c_a[w] + c_b[w]) >= min_count and len(w) >= 2]
    total_bg = n_a + n_b
    rows_a = []
    rows_b = []
    alpha_0 = 500.0
    for w in vocab:
        a = c_a[w]
        b = c_b[w]
        e_a = n_a * (a + b) / total_bg
        e_b = n_b * (a + b) / total_bg
        g2 = 0.0
        if a > 0 and e_a > 0:
            g2 += 2.0 * a * math.log(a / e_a)
        if b > 0 and e_b > 0:
            g2 += 2.0 * b * math.log(b / e_b)
        alpha_w = alpha_0 * ((a + b) / total_bg)
        num_a = a + alpha_w
        den_a = n_a + alpha_0 - num_a
        num_b = b + alpha_w
        den_b = n_b + alpha_0 - num_b
        if num_a <= 0 or den_a <= 0 or num_b <= 0 or den_b <= 0:
            continue
        delta = math.log(num_a / den_a) - math.log(num_b / den_b)
        var = (1.0 / num_a) + (1.0 / num_b)
        z = delta / math.sqrt(var)
        item = {
            "word": w,
            "count_a": a,
            "rate_a_1k": round(1000.0 * a / n_a, 3),
            "count_b": b,
            "rate_b_1k": round(1000.0 * b / n_b, 3),
            "g2": round(g2, 1),
            "log_odds_z": round(z, 2),
        }
        if z > 0:
            rows_a.append(item)
        else:
            rows_b.append(item)
    rows_a.sort(key=lambda x: (-x["log_odds_z"], x["word"]))
    rows_b.sort(key=lambda x: (x["log_odds_z"], x["word"]))
    return {"top_a": rows_a[:top_n], "top_b": rows_b[:top_n]}


# ---------------------------------------------------------------------------
# Stylometry: Disjoint PCA/Delta, 5k Equal-Size Chunks, Blind Classification
# ---------------------------------------------------------------------------

def _zscore_vectors(
    fw_vectors: dict[str, list[float]],
    names_for_basis: list[str],
) -> tuple[dict[str, list[float]], list[float], list[float]]:
    dim = len(next(iter(fw_vectors.values())))
    means = []
    stds = []
    for j in range(dim):
        col = [fw_vectors[nm][j] for nm in names_for_basis]
        mu = statistics.mean(col)
        sd = statistics.stdev(col) if len(col) > 1 else 1.0
        means.append(mu)
        stds.append(sd if sd > 1e-9 else 1.0)
    zvecs = {
        nm: [(fw_vectors[nm][j] - means[j]) / stds[j] for j in range(dim)]
        for nm in fw_vectors
    }
    return zvecs, means, stds


def _burrows_and_cosine(za: list[float], zb: list[float]) -> tuple[float, float]:
    dim = len(za)
    bd = sum(abs(x - y) for x, y in zip(za, zb)) / dim
    na = math.sqrt(sum(x * x for x in za)) or 1.0
    nb = math.sqrt(sum(x * x for x in zb)) or 1.0
    cd = 1.0 - (sum(x * y for x, y in zip(za, zb)) / (na * nb))
    return bd, cd


def stylometry_suite(
    fw_vectors: dict[str, list[float]],
    names_for_basis: list[str],
) -> dict[str, Any]:
    names = sorted(fw_vectors.keys())
    dim = len(next(iter(fw_vectors.values())))
    zvecs, _, _ = _zscore_vectors(fw_vectors, names_for_basis)

    burrows: dict[str, dict[str, float]] = {a: {} for a in names}
    cosine_d: dict[str, dict[str, float]] = {a: {} for a in names}
    for a in names:
        za = zvecs[a]
        for b in names:
            bd, cd = _burrows_and_cosine(za, zvecs[b])
            burrows[a][b] = round(bd, 4)
            cosine_d[a][b] = round(cd, 4)

    nn_burrows = {}
    nn_cosine = {}
    for a in names:
        others_b = sorted((burrows[a][b], b) for b in names if b != a)
        others_c = sorted((cosine_d[a][b], b) for b in names if b != a)
        nn_burrows[a] = [{"stratum": b, "dist": d} for d, b in others_b[:3]]
        nn_cosine[a] = [{"stratum": b, "dist": d} for d, b in others_c[:3]]

    z_mat = [zvecs[nm] for nm in names]
    n_obs = len(names)
    col_means = [sum(z_mat[i][j] for i in range(n_obs)) / n_obs for j in range(dim)]
    centered = [[z_mat[i][j] - col_means[j] for j in range(dim)] for i in range(n_obs)]
    cov = [[0.0] * dim for _ in range(dim)]
    for i in range(n_obs):
        row = centered[i]
        for j in range(dim):
            rj = row[j]
            for k in range(j, dim):
                cov[j][k] += rj * row[k]
    for j in range(dim):
        for k in range(j, dim):
            cov[j][k] /= max(1, n_obs - 1)
            cov[k][j] = cov[j][k]
    total_var = sum(cov[j][j] for j in range(dim)) or 1.0

    def power_iter(mat: list[list[float]], iters: int = 200) -> tuple[float, list[float]]:
        v = [1.0 / math.sqrt(dim)] * dim
        for _ in range(iters):
            nv = [sum(mat[r][c] * v[c] for c in range(dim)) for r in range(dim)]
            norm = math.sqrt(sum(x * x for x in nv)) or 1.0
            v = [x / norm for x in nv]
        lam = sum(v[r] * sum(mat[r][c] * v[c] for c in range(dim)) for r in range(dim))
        return lam, v

    lam1, pc1 = power_iter(cov)
    cov2 = [[cov[r][c] - lam1 * pc1[r] * pc1[c] for c in range(dim)] for r in range(dim)]
    lam2, pc2 = power_iter(cov2)

    pca_coords = {}
    for idx, nm in enumerate(names):
        row = centered[idx]
        x = sum(row[j] * pc1[j] for j in range(dim))
        y = sum(row[j] * pc2[j] for j in range(dim))
        pca_coords[nm] = {"pc1": round(x, 3), "pc2": round(y, 3)}

    clusters: list[tuple[list[str], str]] = [([nm], nm) for nm in names]
    merges = []
    while len(clusters) > 1:
        best_d = 1e9
        best_ij = (0, 1)
        for i in range(len(clusters)):
            for j in range(i + 1, len(clusters)):
                c1, _ = clusters[i]
                c2, _ = clusters[j]
                d = sum(burrows[a][b] for a in c1 for b in c2) / (len(c1) * len(c2))
                if d < best_d:
                    best_d = d
                    best_ij = (i, j)
        i, j = best_ij
        c1, l1 = clusters[i]
        c2, l2 = clusters[j]
        merged = c1 + c2
        merges.append({"step": len(merges) + 1, "dist": round(best_d, 4), "left": c1, "right": c2})
        clusters = [clusters[k] for k in range(len(clusters)) if k not in (i, j)]
        clusters.append((merged, f"({l1} + {l2})"))

    return {
        "n_strata": len(names),
        "strata_included": names,
        "basis_strata": names_for_basis,
        "burrows_delta": burrows,
        "cosine_delta": cosine_d,
        "nn_burrows": nn_burrows,
        "nn_cosine": nn_cosine,
        "pca": {
            "pc1_var_pct": round(100.0 * lam1 / total_var, 2),
            "pc2_var_pct": round(100.0 * lam2 / total_var, 2),
            "coords": pca_coords,
        },
        "hierarchical_merges_burrows": merges,
    }


def _extract_prose_tokens(items: list[dict[str, Any]]) -> list[str]:
    toks: list[str] = []
    for it in items:
        prose, _ = clean_prose(strip_frontmatter(it["text"]))
        if prose:
            toks.extend(RE_WORD.findall(prose.lower()))
    return toks


def _fw_vec_from_tokens(toks: list[str], fw_list: list[str]) -> list[float]:
    n = len(toks) or 1
    c = Counter(toks)
    k = 1000.0 / n
    return [c[w] * k for w in fw_list]


def compute_chunk_stylometry(
    strata: dict[str, list[dict[str, Any]]],
    target_names: list[str],
    fw_list: list[str],
    chunk_size: int = 5000,
) -> dict[str, Any]:
    """Slice strata into disjoint 5k-word chunks to measure within-stratum noise & between-stratum distances."""
    chunks: dict[str, list[list[float]]] = {}
    all_vecs: dict[str, list[float]] = {}
    basis_keys: list[str] = []

    for nm in target_names:
        toks = _extract_prose_tokens(strata.get(nm, []))
        n_chunks = len(toks) // chunk_size
        if n_chunks < 2:
            continue
        chunks[nm] = []
        for i in range(n_chunks):
            sub = toks[i * chunk_size:(i + 1) * chunk_size]
            vec = _fw_vec_from_tokens(sub, fw_list)
            key = f"{nm}__c{i}"
            chunks[nm].append(vec)
            all_vecs[key] = vec
            basis_keys.append(key)

    if not all_vecs:
        return {}
    zvecs, _, _ = _zscore_vectors(all_vecs, basis_keys)

    def _summarize_dists(pairs: list[tuple[float, float]]) -> dict[str, Any]:
        bs = sorted(p[0] for p in pairs)
        cs = sorted(p[1] for p in pairs)
        return {
            "n_pairs": len(pairs),
            "burrows_median": round(statistics.median(bs), 4),
            "burrows_iqr": [round(bs[len(bs) // 4], 4), round(bs[(3 * len(bs)) // 4], 4)],
            "cosine_median": round(statistics.median(cs), 4),
            "cosine_iqr": [round(cs[len(cs) // 4], 4), round(cs[(3 * len(cs)) // 4], 4)],
        }

    within_noise = {}
    for nm, vecs in chunks.items():
        pairs = []
        for i in range(len(vecs)):
            for j in range(i + 1, len(vecs)):
                pairs.append(_burrows_and_cosine(zvecs[f"{nm}__c{i}"], zvecs[f"{nm}__c{j}"]))
        within_noise[nm] = {"n_chunks": len(vecs), **_summarize_dists(pairs)}

    compare_pairs = [
        ("j_all_thinking_raw", "s_desk_qwen38_all_preexp_thinking"),
        ("s_all_glm53f_thinking", "s_desk_qwen38_all_preexp_thinking"),
        ("j_all_thinking_raw", "p_era6_qwen38_thinking"),
        ("p_era5_glm53f_clean_thinking", "p_era6_qwen38_thinking"),
        ("p_era5_glm53f_clean_thinking", "s_all_glm53f_thinking"),
        ("s_all_glm53f_outward", "s_desk_qwen38_all_preexp_outward"),
        ("j_all_outward", "s_desk_qwen38_all_preexp_outward"),
        ("p_era5_glm53f_clean_outward", "p_era6_qwen38_outward"),
        ("p_era5_glm53f_clean_outward", "s_all_glm53f_outward"),
        ("j_all_outward", "p_era6_qwen38_outward"),
        ("j_all_outward", "p_era5_glm53f_clean_outward"),
        ("s_mem_all_prose", "p_mem_all_prose"),
        ("s_mem_all_prose", "j_mem_all_prose"),
        # Round 3 A-B-A return chunk comparisons
        ("s_desk_glm53f_thinking", "s_desk_glm53f_return_thinking"),
        ("s_desk_glm53f_outward", "s_desk_glm53f_return_outward"),
        ("s_desk_qwen38_all_preexp_thinking", "s_desk_glm53f_return_thinking"),
        ("s_desk_qwen38_postexp_thinking", "s_desk_glm53f_return_thinking"),
        ("s_desk_qwen38_all_preexp_outward", "s_desk_glm53f_return_outward"),
        ("s_desk_qwen38_postexp_outward", "s_desk_glm53f_return_outward"),
        ("s_all_glm53f_thinking", "s_desk_glm53f_return_thinking"),
        ("s_all_glm53f_outward", "s_desk_glm53f_return_outward"),
        ("p_era5_glm53f_clean_thinking", "s_desk_glm53f_return_thinking"),
        ("p_era5_glm53f_clean_outward", "s_desk_glm53f_return_outward"),
        ("p_era5_glm53f_clean_thinking", "p_return_glm53f_all_thinking"),
        ("p_era5_glm53f_clean_outward", "p_return_glm53f_all_outward"),
        ("p_era6_qwen38_thinking", "p_return_glm53f_all_thinking"),
        ("p_era6_qwen38_outward", "p_return_glm53f_all_outward"),
        ("p_return_glm53f_all_thinking", "s_desk_glm53f_return_thinking"),
        ("p_return_glm53f_all_outward", "s_desk_glm53f_return_outward"),
    ]
    between = {}
    for a, b in compare_pairs:
        if a not in chunks or b not in chunks:
            continue
        pairs = []
        for i in range(len(chunks[a])):
            for j in range(len(chunks[b])):
                pairs.append(_burrows_and_cosine(zvecs[f"{a}__c{i}"], zvecs[f"{b}__c{j}"]))
        between[f"{a}__vs__{b}"] = _summarize_dists(pairs)

    return {
        "chunk_size_words": chunk_size,
        "within_stratum_noise": within_noise,
        "between_strata": between,
    }


def _build_conv_windows(
    items: list[dict[str, Any]],
    fw_list: list[str],
    window_words: int = 1000,
) -> list[dict[str, Any]]:
    """Build disjoint 1k-word windows grouped strictly within single conversations."""
    by_conv: dict[str, list[str]] = defaultdict(list)
    for it in items:
        prose, _ = clean_prose(strip_frontmatter(it["text"]))
        if prose:
            by_conv[it["conv"]].extend(RE_WORD.findall(prose.lower()))
    windows = []
    for conv, toks in sorted(by_conv.items()):
        n_win = len(toks) // window_words
        for i in range(n_win):
            sub = toks[i * window_words:(i + 1) * window_words]
            windows.append({"conv": conv, "vec": _fw_vec_from_tokens(sub, fw_list)})
    return windows


def _eval_centroid_classifier(
    train_data: list[tuple[str, list[float], str]],
    test_data: list[tuple[str, list[float], str]],
    classes: list[str],
) -> dict[str, Any]:
    """Z-score on train set only, then classify test set by Cosine Delta & Burrows' Delta centroids."""
    dim = len(train_data[0][1])
    means = []
    stds = []
    for j in range(dim):
        col = [v[j] for _, v, _ in train_data]
        mu = statistics.mean(col)
        sd = statistics.stdev(col) if len(col) > 1 else 1.0
        means.append(mu)
        stds.append(sd if sd > 1e-9 else 1.0)

    def _z(v: list[float]) -> list[float]:
        return [(v[j] - means[j]) / stds[j] for j in range(dim)]

    centroids: dict[str, list[float]] = {}
    for cls in classes:
        vecs = [_z(v) for c, v, _ in train_data if c == cls]
        centroids[cls] = [sum(v[j] for v in vecs) / len(vecs) for j in range(dim)]

    train_convs = {cv for _, _, cv in train_data}
    test_convs = {cv for _, _, cv in test_data}
    conv_overlap = sorted(train_convs & test_convs)
    test_convs_by_class: dict[str, int] = {}
    test_windows_by_class: dict[str, int] = {}
    max_conv_share_by_class: dict[str, dict[str, Any]] = {}
    for c in classes:
        c_convs = Counter(cv for tc, _, cv in test_data if tc == c)
        tot_w = sum(c_convs.values())
        if tot_w > 0:
            test_convs_by_class[c] = len(c_convs)
            test_windows_by_class[c] = tot_w
            top_c, top_n = c_convs.most_common(1)[0]
            max_conv_share_by_class[c] = {
                "conv": top_c,
                "windows": top_n,
                "total_windows": tot_w,
                "share": round(top_n / tot_w, 4),
            }

    def _score(metric: str) -> dict[str, Any]:
        conf: dict[str, dict[str, int]] = {c: {c2: 0 for c2 in classes} for c in classes}
        correct = 0
        for true_c, v, _ in test_data:
            zv = _z(v)
            best_c = min(
                classes,
                key=lambda c: _burrows_and_cosine(zv, centroids[c])[1 if metric == "cosine" else 0],
            )
            conf[true_c][best_c] += 1
            if best_c == true_c:
                correct += 1
        n_test = len(test_data)
        acc = correct / n_test if n_test else 0.0
        present = [c for c in classes if sum(conf[c].values()) > 0]
        recalls = {
            c: round(conf[c][c] / sum(conf[c].values()), 4)
            for c in present
        }
        maj_base = max((sum(conf[c].values()) for c in present), default=0) / n_test if n_test else 0.0
        bal_acc = round(statistics.mean(recalls.values()), 4) if len(present) >= 2 else None
        f1s = []
        for c in classes:
            tp = conf[c][c]
            fp = sum(conf[other][c] for other in classes if other != c)
            fn = sum(conf[c][other] for other in classes if other != c)
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1s.append((2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0)
        return {
            "accuracy": round(acc, 4),
            "balanced_accuracy": bal_acc,
            "majority_baseline": round(maj_base, 4),
            "single_class_test_recall_only": len(present) < 2,
            "per_class_recall": recalls,
            "macro_f1": round(statistics.mean(f1s), 4),
            "n_test": n_test,
            "n_train": len(train_data),
            "n_test_convs": len(test_convs),
            "n_train_convs": len(train_convs),
            "test_convs_by_class": test_convs_by_class,
            "test_windows_by_class": test_windows_by_class,
            "train_test_conv_overlap": conv_overlap,
            "max_conv_window_share_by_class": max_conv_share_by_class,
            "confusion": conf,
        }

    return {"cosine_centroid": _score("cosine"), "burrows_centroid": _score("burrows")}


def _conv_grouped_kfold_cv(
    labeled_windows: dict[str, list[dict[str, Any]]],
    classes: list[str],
    k_folds: int = 5,
    seed: int = 42,
) -> dict[str, Any]:
    """Conversation-grouped k-fold CV (falls back to min conv count across classes)."""
    rng = random.Random(seed)
    conv_groups: dict[str, list[tuple[str, list[dict[str, Any]]]]] = {}
    n_convs_by_class: dict[str, int] = {}
    for cls in classes:
        by_c: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for w in labeled_windows[cls]:
            by_c[w["conv"]].append(w)
        n_convs_by_class[cls] = len(by_c)
        items = list(by_c.items())
        rng.shuffle(items)
        conv_groups[cls] = items

    effective_k = min([k_folds] + [len(conv_groups[c]) for c in classes])
    if effective_k < 2:
        return {"error": "insufficient_conversations"}

    all_preds_cos: list[tuple[str, str]] = []
    all_preds_bur: list[tuple[str, str]] = []
    total_test = 0

    for fold in range(effective_k):
        train_data: list[tuple[str, list[float]]] = []
        test_data: list[tuple[str, list[float]]] = []
        for cls in classes:
            groups = conv_groups[cls]
            for idx, (_, wins) in enumerate(groups):
                target = test_data if (idx % effective_k == fold) else train_data
                for w in wins:
                    target.append((cls, w["vec"]))
        if not train_data or not test_data:
            continue
        total_test += len(test_data)
        dim = len(train_data[0][1])
        means = [statistics.mean([v[j] for _, v in train_data]) for j in range(dim)]
        stds = [
            (sd if (sd := statistics.stdev([v[j] for _, v in train_data])) > 1e-9 else 1.0)
            for j in range(dim)
        ]
        def _z(v: list[float]) -> list[float]:
            return [(v[j] - means[j]) / stds[j] for j in range(dim)]
        centroids = {}
        for cls in classes:
            vecs = [_z(v) for c, v in train_data if c == cls]
            centroids[cls] = [sum(v[j] for v in vecs) / len(vecs) for j in range(dim)]
        for true_c, v in test_data:
            zv = _z(v)
            best_cos = min(classes, key=lambda c: _burrows_and_cosine(zv, centroids[c])[1])
            best_bur = min(classes, key=lambda c: _burrows_and_cosine(zv, centroids[c])[0])
            all_preds_cos.append((true_c, best_cos))
            all_preds_bur.append((true_c, best_bur))

    def _agg(preds: list[tuple[str, str]]) -> dict[str, Any]:
        conf: dict[str, dict[str, int]] = {c: {c2: 0 for c2 in classes} for c in classes}
        correct = 0
        for tc, pc in preds:
            conf[tc][pc] += 1
            if tc == pc:
                correct += 1
        n_p = len(preds)
        acc = correct / n_p if n_p else 0.0
        present = [c for c in classes if sum(conf[c].values()) > 0]
        recalls = {c: round(conf[c][c] / sum(conf[c].values()), 4) for c in present}
        maj_base = max((sum(conf[c].values()) for c in present), default=0) / n_p if n_p else 0.0
        bal_acc = round(statistics.mean(recalls.values()), 4) if len(present) >= 2 else None
        f1s = []
        for c in classes:
            tp = conf[c][c]
            fp = sum(conf[o][c] for o in classes if o != c)
            fn = sum(conf[c][o] for o in classes if o != c)
            p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1s.append((2 * p * r / (p + r)) if (p + r) > 0 else 0.0)
        return {
            "accuracy": round(acc, 4),
            "balanced_accuracy": bal_acc,
            "majority_baseline": round(maj_base, 4),
            "per_class_recall": recalls,
            "macro_f1": round(statistics.mean(f1s), 4),
            "n_windows": n_p,
            "n_convs_by_class": n_convs_by_class,
            "n_folds": effective_k,
            "confusion": conf,
        }

    return {"cosine_centroid": _agg(all_preds_cos), "burrows_centroid": _agg(all_preds_bur)}


def run_blind_classification(
    strata: dict[str, list[dict[str, Any]]],
    fw_list: list[str],
) -> dict[str, Any]:
    """Run all blind held-out classification experiments on 1k-word conversation-grouped windows."""
    win_keys = [
        "p_era5_glm53f_clean_thinking", "p_era5_glm53f_clean_outward",
        "p_era6_qwen38_thinking", "p_era6_qwen38_outward",
        "p_era7a_glm53_full_return_thinking", "p_era7a_glm53_full_return_outward",
        "p_return_glm53f_all_thinking", "p_return_glm53f_all_outward",
        "p_era8_glm54_low_thinking", "p_era8_glm54_low_outward",
        "s_all_glm53f_thinking", "s_all_glm53f_outward",
        "s_desk_glm53f_return_thinking", "s_desk_glm53f_return_outward",
        "s_desk_qwen38_all_preexp_thinking", "s_desk_qwen38_all_preexp_outward",
        "s_desk_qwen38_postexp_thinking", "s_desk_qwen38_postexp_outward",
        "j_all_thinking_raw", "j_all_outward",
    ]
    wcache = {k: _build_conv_windows(strata.get(k, []), fw_list, 1000) for k in win_keys}

    def _tag(prefix: str, label: str, wins: list[dict[str, Any]]) -> list[tuple[str, list[float], str]]:
        return [(label, w["vec"], f"{prefix}:{w['conv']}") for w in wins]

    def _filter_no_overlap(
        tr: list[tuple[str, list[float], str]], te: list[tuple[str, list[float], str]]
    ) -> list[tuple[str, list[float], str]]:
        tr_convs = {cv for _, _, cv in tr}
        return [row for row in te if row[2] not in tr_convs]

    out: dict[str, Any] = {
        "window_words": 1000,
        "window_counts": {k: len(v) for k, v in wcache.items()},
        "training_set_definitions": {
            "puck_pre_return_engine": "p_era5_glm53f_clean (GLM) + p_era6_qwen38 (Qwen)",
            "slork_pre_return_engine": "s_all_glm53f (Pi + Desktop A1 GLM) + s_desk_qwen38_all_preexp (B0 + B1 Qwen)",
            "pre_glm_author": "p_era5_glm53f_clean (Puck) + s_all_glm53f (Slork)",
        },
    }

    for ch, p_glm, p_qwen, p_ret, p_ret_full, p_g54, s_glm, s_ret, s_qwen, s_qpost, j_qwen in [
        ("thinking", "p_era5_glm53f_clean_thinking", "p_era6_qwen38_thinking",
         "p_return_glm53f_all_thinking", "p_era7a_glm53_full_return_thinking", "p_era8_glm54_low_thinking",
         "s_all_glm53f_thinking", "s_desk_glm53f_return_thinking",
         "s_desk_qwen38_all_preexp_thinking", "s_desk_qwen38_postexp_thinking", "j_all_thinking_raw"),
        ("outward", "p_era5_glm53f_clean_outward", "p_era6_qwen38_outward",
         "p_return_glm53f_all_outward", "p_era7a_glm53_full_return_outward", "p_era8_glm54_low_outward",
         "s_all_glm53f_outward", "s_desk_glm53f_return_outward",
         "s_desk_qwen38_all_preexp_outward", "s_desk_qwen38_postexp_outward", "j_all_outward"),
    ]:
        # 1a. Cross-resident Engine ID: Train Puck -> Test Slork (pre-return) + Juniper
        tr_puck = _tag("puck", "GLM", wcache[p_glm]) + _tag("puck", "Qwen", wcache[p_qwen])
        te_slork = _tag("slork", "GLM", wcache[s_glm]) + _tag("slork", "Qwen", wcache[s_qwen])
        te_juniper = _tag("juniper", "Qwen", wcache[j_qwen])
        out[f"exp1a_train_puck_test_slork_engine_{ch}"] = _eval_centroid_classifier(tr_puck, te_slork, ["GLM", "Qwen"])
        out[f"exp1a_train_puck_test_juniper_engine_{ch}"] = _eval_centroid_classifier(tr_puck, te_juniper, ["GLM", "Qwen"])

        # 1b. Cross-resident Engine ID: Train Slork (pre-return) -> Test Puck + Juniper
        tr_slork = _tag("slork", "GLM", wcache[s_glm]) + _tag("slork", "Qwen", wcache[s_qwen])
        te_puck = _tag("puck", "GLM", wcache[p_glm]) + _tag("puck", "Qwen", wcache[p_qwen])
        out[f"exp1b_train_slork_test_puck_engine_{ch}"] = _eval_centroid_classifier(tr_slork, te_puck, ["GLM", "Qwen"])
        out[f"exp1b_train_slork_test_juniper_engine_{ch}"] = _eval_centroid_classifier(tr_slork, te_juniper, ["GLM", "Qwen"])

        # 2. Cross-engine Author ID: Train GLM (Puck vs Slork) -> Test Qwen (Puck vs Slork)
        tr_glm_auth = _tag("puck", "Puck", wcache[p_glm]) + _tag("slork", "Slork", wcache[s_glm])
        te_qwen_auth = _tag("puck", "Puck", wcache[p_qwen]) + _tag("slork", "Slork", wcache[s_qwen])
        out[f"exp2_cross_engine_author_glm_to_qwen_{ch}"] = _eval_centroid_classifier(tr_glm_auth, te_qwen_auth, ["Puck", "Slork"])

        # 3. Fixed-engine 3-resident Author ID on Qwen 3.8 (Juniper vs Puck vs Slork)
        out[f"exp3_fixed_qwen_3author_cv_{ch}"] = _conv_grouped_kfold_cv(
            {"Juniper": wcache[j_qwen], "Puck": wcache[p_qwen], "Slork": wcache[s_qwen]},
            ["Juniper", "Puck", "Slork"],
        )

        # 4. Fixed-engine 2-resident Author ID on GLM 5.3 Flash (Puck vs Slork pre-return)
        out[f"exp4_fixed_glm_2author_cv_{ch}"] = _conv_grouped_kfold_cv(
            {"Puck": wcache[p_glm], "Slork": wcache[s_glm]},
            ["Puck", "Slork"],
        )

        # 5. Zero-Shot Temporal A-B-A Return Validation
        te_s_aba = _tag("slork", "GLM", wcache[s_ret]) + _tag("slork", "Qwen", wcache[s_qpost])
        out[f"exp5a_engine_train_puck_test_slork_aba_return_{ch}"] = _eval_centroid_classifier(tr_puck, te_s_aba, ["GLM", "Qwen"])
        out[f"exp5b_engine_train_slork_pre_test_slork_aba_return_{ch}"] = _eval_centroid_classifier(tr_slork, te_s_aba, ["GLM", "Qwen"])
        te_s_aba_noov = _filter_no_overlap(tr_slork, te_s_aba)
        if te_s_aba_noov and len(te_s_aba_noov) != len(te_s_aba):
            out[f"exp5b_no_conv_overlap_{ch}"] = _eval_centroid_classifier(tr_slork, te_s_aba_noov, ["GLM", "Qwen"])

        te_p_ret = _tag("puck", "GLM", wcache[p_ret])
        out[f"exp5c_engine_train_slork_pre_test_puck_return_flash_{ch}"] = _eval_centroid_classifier(tr_slork, te_p_ret, ["GLM", "Qwen"])
        out[f"exp5d_engine_train_puck_pre_test_puck_return_flash_{ch}"] = _eval_centroid_classifier(tr_puck, te_p_ret, ["GLM", "Qwen"])
        te_p_ret_noov = _filter_no_overlap(tr_puck, te_p_ret)
        if te_p_ret_noov and len(te_p_ret_noov) != len(te_p_ret):
            out[f"exp5d_no_conv_overlap_{ch}"] = _eval_centroid_classifier(tr_puck, te_p_ret_noov, ["GLM", "Qwen"])

        if wcache[p_g54]:
            te_p_g54 = _tag("puck", "GLM", wcache[p_g54])
            out[f"exp5e_engine_train_puck_pre_test_puck_glm54_{ch}"] = _eval_centroid_classifier(tr_puck, te_p_g54, ["GLM", "Qwen"])
        te_ret_auth = _tag("puck", "Puck", wcache[p_ret]) + _tag("slork", "Slork", wcache[s_ret])
        out[f"exp5f_author_train_pre_glm_test_return_glm_{ch}"] = _eval_centroid_classifier(tr_glm_auth, te_ret_auth, ["Puck", "Slork"])
        te_ret_auth_noov = _filter_no_overlap(tr_glm_auth, te_ret_auth)
        if te_ret_auth_noov and len(te_ret_auth_noov) != len(te_ret_auth):
            out[f"exp5f_no_conv_overlap_{ch}"] = _eval_centroid_classifier(tr_glm_auth, te_ret_auth_noov, ["Puck", "Slork"])

        te_qwen_all_auth = _tag("puck", "Puck", wcache[p_qwen]) + _tag("slork", "Slork", wcache[s_qwen] + wcache[s_qpost])
        out[f"exp5g_cross_engine_author_glm_to_all_qwen_{ch}"] = _eval_centroid_classifier(tr_glm_auth, te_qwen_all_auth, ["Puck", "Slork"])

    return out


# ---------------------------------------------------------------------------
# Mirror / Entrainment Covariate & MemFS 8-gram Overlap
# ---------------------------------------------------------------------------

def _ols_slope_and_r(xs: list[float], ys: list[float]) -> tuple[float | None, float | None]:
    n = len(xs)
    if n < 5:
        return None, None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if sxx <= 1e-12 or syy <= 1e-12:
        return None, None
    return round(sxy / sxx, 4), round(sxy / math.sqrt(sxx * syy), 4)


def compute_entrainment(turn_pairs: list[dict[str, Any]]) -> dict[str, Any]:
    by_era: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for tp in turn_pairs:
        by_era[tp["era"]].append(tp)

    out: dict[str, Any] = {}
    for era, pairs in sorted(by_era.items()):
        valid = []
        for tp in pairs:
            up_clean, _ = clean_prose(tp["prompt"])
            rp_clean, _ = clean_prose(tp["reply"])
            utoks = RE_WORD.findall(up_clean.lower())
            rtoks = RE_WORD.findall(rp_clean.lower())
            if len(utoks) >= 5 and len(rtoks) >= 10:
                valid.append((up_clean, rp_clean, utoks, rtoks))
        if len(valid) < 5:
            continue

        jaccards = []
        recalls = []
        u_logw, r_logw = [], []
        u_1sg, r_1sg = [], []
        u_em, r_em = [], []
        u_ex, r_ex = [], []
        u_qm, r_qm = [], []
        u_cr, r_cr = [], []
        affirm_cnt = 0
        pushback_cnt = 0

        for up_c, rp_c, utoks, rtoks in valid:
            uset = {w for w in utoks if len(w) >= 4 and w not in CONTENT_STOPWORDS}
            rset = {w for w in rtoks if len(w) >= 4 and w not in CONTENT_STOPWORDS}
            if uset and rset:
                inter = len(uset & rset)
                jaccards.append(inter / len(uset | rset))
                recalls.append(inter / len(uset))

            u_logw.append(math.log1p(len(utoks)))
            r_logw.append(math.log1p(len(rtoks)))
            u_1sg.append(1000.0 * sum(1 for w in utoks if w in PRON_1SG) / len(utoks))
            r_1sg.append(1000.0 * sum(1 for w in rtoks if w in PRON_1SG) / len(rtoks))
            u_em.append(1000.0 * up_c.count("—") / len(utoks))
            r_em.append(1000.0 * rp_c.count("—") / len(rtoks))
            u_ex.append(1.0 if "!" in up_c else 0.0)
            r_ex.append(1.0 if "!" in rp_c else 0.0)
            u_qm.append(1.0 if "?" in up_c else 0.0)
            r_qm.append(1.0 if "?" in rp_c else 0.0)

            ulow, rlow = up_c.lower(), rp_c.lower()
            uc = sum(len(cp.findall(ulow)) for _, cp, _ in COMPILED_CONTRACTIONS)
            uu = sum(len(up.findall(ulow)) for _, _, up in COMPILED_CONTRACTIONS)
            rc = sum(len(cp.findall(rlow)) for _, cp, _ in COMPILED_CONTRACTIONS)
            ru = sum(len(up.findall(rlow)) for _, _, up in COMPILED_CONTRACTIONS)
            if (uc + uu) >= 1 and (rc + ru) >= 1:
                u_cr.append(uc / (uc + uu))
                r_cr.append(rc / (rc + ru))

            if RE_AFFIRM_OPENER.search(rp_c):
                affirm_cnt += 1
            if RE_PUSHBACK_MARKER.search(rp_c):
                pushback_cnt += 1

        s_lw, r_lw = _ols_slope_and_r(u_logw, r_logw)
        s_1sg, r_1sg_v = _ols_slope_and_r(u_1sg, r_1sg)
        s_em, r_em_v = _ols_slope_and_r(u_em, r_em)
        s_ex, r_ex_v = _ols_slope_and_r(u_ex, r_ex)
        s_qm, r_qm_v = _ols_slope_and_r(u_qm, r_qm)
        s_cr, r_cr_v = _ols_slope_and_r(u_cr, r_cr)

        out[era] = {
            "n_pairs": len(valid),
            "lexical_jaccard_mean": round(statistics.mean(jaccards), 4) if jaccards else None,
            "prompt_content_recall_mean": round(statistics.mean(recalls), 4) if recalls else None,
            "prompt_content_recall_median": round(statistics.median(recalls), 4) if recalls else None,
            "log_len_slope": s_lw, "log_len_r": r_lw,
            "1sg_slope": s_1sg, "1sg_r": r_1sg_v,
            "em_dash_slope": s_em, "em_dash_r": r_em_v,
            "exclaim_slope": s_ex, "exclaim_r": r_ex_v,
            "qmark_slope": s_qm, "qmark_r": r_qm_v,
            "contr_ratio_n": len(u_cr),
            "contr_ratio_slope": s_cr, "contr_ratio_r": r_cr_v,
            "affirm_open_pct": round(100.0 * affirm_cnt / len(valid), 2),
            "pushback_pct": round(100.0 * pushback_cnt / len(valid), 2),
        }
    return out


def compute_memfs_8gram_overlap(
    strata: dict[str, list[dict[str, Any]]],
    n_gram: int = 8,
) -> dict[str, Any]:
    """Compute word-weighted 8-gram overlap across Juniper, Puck, and Slork MemFS prose."""
    def _file_ngrams(items: list[dict[str, Any]]) -> tuple[list[tuple[str, list[tuple[str, ...]]]], set[tuple[str, ...]]]:
        files = []
        all_grams: set[tuple[str, ...]] = set()
        for it in items:
            prose, _ = clean_prose(strip_frontmatter(it["text"]))
            toks = RE_WORD.findall(prose.lower())
            grams = [tuple(toks[i:i + n_gram]) for i in range(max(0, len(toks) - n_gram + 1))]
            files.append((it["conv"], grams))
            all_grams.update(grams)
        return files, all_grams

    j_files, j_set = _file_ngrams(strata["j_mem_all_prose"])
    p_files, p_set = _file_ngrams(strata["p_mem_all_prose"])
    s_files, s_set = _file_ngrams(strata["s_mem_all_prose"])

    def _overlap(src_files: list[tuple[str, list[tuple[str, ...]]]], ref_set: set[tuple[str, ...]]) -> dict[str, Any]:
        tot_g = 0
        hit_g = 0
        top_file = ("", 0.0)
        for fname, grams in src_files:
            if not grams:
                continue
            hits = sum(1 for g in grams if g in ref_set)
            tot_g += len(grams)
            hit_g += hits
            pct = 100.0 * hits / len(grams)
            if pct > top_file[1]:
                top_file = (fname, pct)
        return {
            "word_weighted_overlap_pct": round(100.0 * hit_g / tot_g, 2) if tot_g else 0.0,
            "total_8grams": tot_g,
            "shared_8grams": hit_g,
            "max_file": top_file[0],
            "max_file_overlap_pct": round(top_file[1], 2),
        }

    return {
        "juniper_in_puck": _overlap(j_files, p_set),
        "slork_in_puck": _overlap(s_files, p_set),
        "slork_in_juniper": _overlap(s_files, j_set),
        "juniper_in_slork": _overlap(j_files, s_set),
    }


def compute_essay_mtld_sensitivity(strata: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Per-essay median MTLD across W1 pure/mixed and DeepSeek (with and without ## Rounds sections)."""
    def _per_essay_mtld(items: list[dict[str, Any]], strip_rounds: bool = False) -> dict[str, Any]:
        vals = []
        skipped_short = 0
        for it in items:
            surf = strip_frontmatter(it["text"])
            if strip_rounds:
                surf = RE_ROUNDS_SECTION.sub("", surf)
            prose, _ = clean_prose(surf)
            toks = RE_WORD.findall(prose.lower())
            m = compute_mtld(toks, 0.72)
            if m is None:
                skipped_short += 1
            else:
                vals.append(m)
        vals.sort()
        return {
            "n_essays": len(items),
            "n_scored_ge100w": len(vals),
            "skipped_lt100w": skipped_short,
            "median_mtld": round(statistics.median(vals), 2) if vals else None,
            "iqr_mtld": [round(vals[len(vals) // 4], 2), round(vals[(3 * len(vals)) // 4], 2)] if vals else None,
        }

    return {
        "p_essays_w1_glm_all": _per_essay_mtld(strata["p_essays_w1_glm"]),
        "p_essays_w1_glm_pure_oct28_30": _per_essay_mtld(strata["p_essays_w1_glm_pure"]),
        "p_essays_w1_early_mixed_oct24_27": _per_essay_mtld(strata["p_essays_w1_early_mixed"]),
        "p_essays_deepseek_raw": _per_essay_mtld(strata["p_essays_deepseek"], strip_rounds=False),
        "p_essays_deepseek_rounds_stripped": _per_essay_mtld(strata["p_essays_deepseek"], strip_rounds=True),
    }


def compute_slork_return_drift_audit(
    strata: dict[str, list[dict[str, Any]]],
    conv_cache: dict[str, dict[str, list[int]]],
    results_strata: dict[str, Any],
) -> dict[str, Any]:
    """Audit Slork A2 late-week drift within door_hb, reflexivity sensitivity, and modality decomposition."""
    hb_items = strata.get("s_desk_glm53f_return_door_hb_thinking", [])
    by_conv: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in hb_items:
        by_conv[it["conv"]].append(it)

    conv_rows = []
    for conv, its in by_conv.items():
        t0 = min(i["ts"] for i in its)
        r = analyze_stratum(its, compute_richness=False, compute_fw=False)
        pw = r["prose_words"]
        if pw == 0:
            continue
        deo = r["modality_sensitivity"]["v0_orig"]["deontic"]
        epi = r["modality_sensitivity"]["v0_orig"]["epistemic"]
        ratio = r["modality_sensitivity"]["v0_orig"]["ratio"]
        conv_rows.append((t0, conv, pw, deo, epi, ratio))
    conv_rows.sort()

    ge1000 = [row for row in conv_rows if row[2] >= 1000 and row[5] is not None]
    xs_time = list(range(len(ge1000)))
    sp_ratio = spearman_rank_corr(xs_time, [r[5] for r in ge1000])
    sp_deo = spearman_rank_corr(xs_time, [r[3] for r in ge1000])
    sp_epi = spearman_rank_corr(xs_time, [r[4] for r in ge1000])

    # Day-1 conv-573 share
    d1_t = strata.get("s_desk_glm53f_return_d1_24h_thinking", [])
    d1_o = strata.get("s_desk_glm53f_return_d1_24h_outward", [])
    d1_t_tot = sum(len(x["text"].split()) for x in d1_t) or 1
    d1_t_573 = sum(len(x["text"].split()) for x in d1_t if x["conv"] == "local-conv-573")
    d1_o_tot = sum(len(x["text"].split()) for x in d1_o) or 1
    d1_o_573 = sum(len(x["text"].split()) for x in d1_o if x["conv"] == "local-conv-573")

    # Modality driver table across key strata
    driver_strata = [
        "s_desk_glm53f_thinking",
        "s_desk_qwen38_clean_preexp_thinking",
        "s_desk_qwen38_postexp_thinking",
        "s_desk_glm53f_return_thinking",
        "s_desk_glm53f_door_hb_thinking",
        "s_desk_qwen38_all_xhigh_door_hb_thinking",
        "s_desk_glm53f_return_door_hb_early_thinking",
        "s_desk_glm53f_return_door_hb_late_thinking",
        "p_era5_glm53f_clean_thinking",
        "p_era6_qwen38_thinking",
        "p_era7a_glm53_full_return_thinking",
        "p_era7b_glm53f_return1_thinking",
        "p_era8_glm54_low_thinking",
        "p_era9_glm53f_return2_thinking",
    ]
    driver_table = {}
    for nm in driver_strata:
        rs = results_strata.get(nm)
        if rs and rs.get("prose_words", 0) > 0:
            ms = rs["modality_sensitivity"]
            driver_table[nm] = {
                "prose_words": rs["prose_words"],
                "deontic_v0_1k": ms["v0_orig"]["deontic"],
                "epistemic_v0_1k": ms["v0_orig"]["epistemic"],
                "deo_epi_v0": ms["v0_orig"]["ratio"],
                "deo_epi_v1": ms["v1_minimal"]["ratio"],
                "drivers_per_1k": ms["lexical_drivers_per_1k"],
            }

    return {
        "door_hb_early_vs_late_cutoff_utc": "2026-12-06T00:00:00Z",
        "door_hb_convs_total": len(conv_rows),
        "door_hb_convs_early_dec3_5": sum(1 for r in conv_rows if r[0] < "2026-12-06"),
        "door_hb_convs_late_dec6_8": sum(1 for r in conv_rows if r[0] >= "2026-12-06"),
        "door_hb_spearman_time_vs_deo_epi_ge1000w": sp_ratio,
        "door_hb_spearman_time_vs_deontic_ge1000w": sp_deo,
        "door_hb_spearman_time_vs_epistemic_ge1000w": sp_epi,
        "day1_conv573_share": {
            "thinking_words_573": d1_t_573,
            "thinking_words_total": d1_t_tot,
            "thinking_share_pct": round(100.0 * d1_t_573 / d1_t_tot, 1),
            "outward_words_573": d1_o_573,
            "outward_words_total": d1_o_tot,
            "outward_share_pct": round(100.0 * d1_o_573 / d1_o_tot, 1),
        },
        "no_meta_study_sensitivity": {
            "excluded_convs": ["local-conv-573", "local-conv-574", "local-conv-622"],
            "a2_all_think_deo_epi": results_strata["s_desk_glm53f_return_thinking"]["modality_sensitivity"]["v0_orig"]["ratio"],
            "a2_no_meta_think_deo_epi": results_strata["s_desk_glm53f_return_no_meta_thinking"]["modality_sensitivity"]["v0_orig"]["ratio"],
            "d1_all_think_deo_epi": results_strata["s_desk_glm53f_return_d1_24h_thinking"]["modality_sensitivity"]["v0_orig"]["ratio"],
            "d1_no_meta_think_deo_epi": results_strata["s_desk_glm53f_return_d1_24h_no_meta_thinking"]["modality_sensitivity"]["v0_orig"]["ratio"],
            "a2_all_outw_1sg": results_strata["s_desk_glm53f_return_outward"]["pronouns_per_1k"]["1sg"],
            "a2_no_meta_outw_1sg": results_strata["s_desk_glm53f_return_no_meta_outward"]["pronouns_per_1k"]["1sg"],
        },
        "modality_driver_table": driver_table,
    }


def compute_puck_era8_conv_audit(
    strata: dict[str, list[dict[str, Any]]],
    puck_era8_conv_usage: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Per-conversation forensic breakdown of Puck Era 8 (zai/glm-5.4 low)."""
    outw_by_c: dict[str, list[dict[str, Any]]] = defaultdict(list)
    thk_by_c: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in strata.get("p_era8_glm54_low_outward", []):
        outw_by_c[it["conv"]].append(it)
    for it in strata.get("p_era8_glm54_low_thinking", []):
        thk_by_c[it["conv"]].append(it)
    all_convs = sorted(set(outw_by_c) | set(thk_by_c) | set(puck_era8_conv_usage))
    tot_ow = sum(len(x["text"].split()) for x in strata.get("p_era8_glm54_low_outward", [])) or 1
    out = {}
    for c in all_convs:
        ro = analyze_stratum(outw_by_c.get(c, []), compute_richness=False, compute_fw=False)
        rt = analyze_stratum(thk_by_c.get(c, []), compute_richness=False, compute_fw=False)
        u = puck_era8_conv_usage.get(c, {})
        out[c] = {
            "asst_rows": u.get("asst_rows", 0),
            "has_think_rows": u.get("has_think_rows", 0),
            "usage_reasoning_tokens": u.get("usage_reasoning_tokens", 0),
            "genres": u.get("genres", {}),
            "outw_entries": ro["n_entries"],
            "outw_raw_words": ro["raw_words"],
            "outw_prose_words": ro["prose_words"],
            "outw_share_of_era8_pct": round(100.0 * ro["raw_words"] / tot_ow, 1),
            "outw_1sg_1k": ro["pronouns_per_1k"]["1sg"] if ro["prose_words"] else None,
            "outw_rather_than_1k": ro["modality_discourse_per_1k"]["rather_than"] if ro["prose_words"] else None,
            "outw_rather_than_count": ro["modality_discourse_per_1k"]["rather_than_count"] if ro["prose_words"] else 0,
            "outw_contr_ratio": ro["contractions"]["ratio"] if ro["prose_words"] else None,
            "outw_exclaims": ro["punctuation_per_1k_prose"]["exclaims_count"] if ro["prose_words"] else 0,
            "think_entries": rt["n_entries"],
            "think_raw_words": rt["raw_words"],
            "think_prose_words": rt["prose_words"],
            "think_deo_epi_v0": rt["modality_sensitivity"]["v0_orig"]["ratio"] if rt["prose_words"] else None,
            "think_meta_tone_per_1k_entries": rt["modality_discourse_per_1k"]["meta_tone_plan_per_1k_entries"] if rt["prose_words"] else None,
        }
    return out


def compute_equivalence_tests(
    conv_tests: dict[str, Any],
    margin_frac: float = 0.25,
) -> dict[str, Any]:
    """
    TOST equivalence checks on return-to-baseline contrasts using a +/-25% margin of the observed A->B shift.
    Evaluates whether the 90% CI falls wholly within [-margin, +margin].
    """
    specs = [
        ("slork_a2_vs_a1_think_deo_epi", "s_aba_a2_vs_a1_thinking_deo_epi", "s_desk_qwen_vs_desk_glm_thinking_deo_epi"),
        ("slork_a2_vs_a1_door_hb_deo_epi", "s_aba_hb_a2_vs_a1_thinking_deo_epi", "s_aba_hb_bxhigh_vs_a1_thinking_deo_epi"),
        ("slork_a2_vs_a1_outw_rather_than", "s_aba_a2_vs_a1_outward_rather_than", "s_desk_qwen_vs_desk_glm_outward_rather_than"),
        ("slork_a2_vs_a1_outw_1sg", "s_aba_a2_vs_a1_outward_1sg", "s_desk_qwen_vs_desk_glm_outward_1sg"),
        ("slork_a2_vs_a1_outw_contr", "s_aba_a2_vs_a1_outward_contr", "s_aba_bxhigh_vs_a2_return_outward_contr"),
        ("puck_ret_flash_vs_era5_think_deo_epi", "p_return_flash_vs_era5_flash_thinking_deo_epi", "p_qwen38_vs_glm53f_thinking_deo_epi"),
        ("puck_ret_flash_vs_era5_outw_rather_than", "p_return_flash_vs_era5_flash_outward_rather_than", "p_qwen38_vs_glm53f_outward_rather_than"),
        ("puck_ret_flash_vs_era5_outw_contr", "p_return_flash_vs_era5_flash_outward_contr", "p_qwen38_vs_glm53f_outward_contr"),
        ("puck_ret_flash_vs_era5_outw_1sg", "p_return_flash_vs_era5_flash_outward_1sg", "p_qwen38_vs_glm53f_outward_1sg"),
    ]
    out: dict[str, Any] = {"margin_fraction_of_ab_shift": margin_frac, "contrasts": {}}
    for label, ret_key, ab_key in specs:
        rt = conv_tests.get(ret_key)
        ab = conv_tests.get(ab_key)
        if not rt or not ab:
            continue
        ab_diff_w = abs(ab["cluster_bootstrap"].get("diff", 0.0))
        margin = round(margin_frac * ab_diff_w, 4)
        ci90_w = rt["cluster_bootstrap"].get("ci90")
        ci90_u = rt["permutation_unweighted"].get("ci90_unweighted")
        pass_w = bool(ci90_w and margin > 0 and ci90_w[0] >= -margin and ci90_w[1] <= margin)
        pass_u = bool(ci90_u and margin > 0 and ci90_u[0] >= -margin and ci90_u[1] <= margin)
        out["contrasts"][label] = {
            "ab_ref_contrast": ab_key,
            "ab_effect_pooled": round(ab_diff_w, 4),
            "equiv_margin": margin,
            "return_diff_weighted": rt["cluster_bootstrap"].get("diff"),
            "return_ci90_weighted": ci90_w,
            "passes_tost_weighted": pass_w,
            "return_diff_unweighted": rt["permutation_unweighted"].get("diff_mean"),
            "return_ci90_unweighted": ci90_u,
            "passes_tost_unweighted": pass_u,
        }
    return out


def compute_outward_stylometry_robustness(
    strata: dict[str, list[dict[str, Any]]],
    fw_list: list[str],
    stylo_15k_vecs: dict[str, list[float]],
    basis_15k: list[str],
) -> dict[str, Any]:
    """Verify Slork Qwen outward <-> Juniper cloud outward holds under >=40w stub filter & no-536/546/548."""
    def _vec(items: list[dict[str, Any]], min_w: int = 0) -> tuple[list[float], int]:
        if min_w > 0:
            items = [it for it in items if len(RE_RAW_WORD.findall(strip_frontmatter(it["text"]))) >= min_w]
        toks = _extract_prose_tokens(items)
        return _fw_vec_from_tokens(toks, fw_list), len(toks)

    variants = {}
    # Variant 1: replace s_desk_qwen38_postexp_outward with no-536/546/548 clean subset
    v_clean, pw_clean = _vec(strata["s_desk_qwen38_postexp_clean_no548_outward"], min_w=0)
    vecs_clean = dict(stylo_15k_vecs)
    vecs_clean["s_desk_qwen38_postexp_clean_no548_outward"] = v_clean
    z_c, _, _ = _zscore_vectors(vecs_clean, basis_15k)
    nn_c = sorted(
        (round(_burrows_and_cosine(z_c["s_desk_qwen38_postexp_clean_no548_outward"], z_c[b])[0], 4), b)
        for b in vecs_clean
        if b not in ("s_desk_qwen38_postexp_clean_no548_outward", "s_desk_qwen38_postexp_outward")
    )[:5]
    variants["no_536_546_548"] = {
        "prose_words": pw_clean,
        "top5_nn_burrows": [{"stratum": b, "dist": d} for d, b in nn_c],
    }

    # Variant 2: >=40w entries on both s_desk_qwen38_postexp_outward and j_cloud_outward (and all outward strata in 15k)
    vecs_ge40 = dict(stylo_15k_vecs)
    pw_map = {}
    for k in ("s_desk_qwen38_postexp_outward", "j_cloud_outward", "s_desk_glm53f_return_outward", "s_desk_glm53f_outward", "p_era5_glm53f_clean_outward", "p_qwen38_xhigh_outward"):
        if k in strata:
            v, pw = _vec(strata[k], min_w=40)
            vecs_ge40[k] = v
            pw_map[k] = pw
    z_40, _, _ = _zscore_vectors(vecs_ge40, basis_15k)
    nn_s40 = sorted(
        (round(_burrows_and_cosine(z_40["s_desk_qwen38_postexp_outward"], z_40[b])[0], 4), b)
        for b in vecs_ge40 if b != "s_desk_qwen38_postexp_outward"
    )[:5]
    nn_j40 = sorted(
        (round(_burrows_and_cosine(z_40["j_cloud_outward"], z_40[b])[0], 4), b)
        for b in vecs_ge40 if b != "j_cloud_outward"
    )[:5]
    variants["ge40w_entries"] = {
        "prose_words_ge40": pw_map,
        "slork_qwen_postexp_top5_nn_burrows": [{"stratum": b, "dist": d} for d, b in nn_s40],
        "juniper_cloud_top5_nn_burrows": [{"stratum": b, "dist": d} for d, b in nn_j40],
    }
    return variants


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def build_era_metadata(obs_reas: dict[str, Any]) -> list[dict[str, Any]]:
    def _obs(k: str) -> dict[str, Any] | None:
        return obs_reas.get(k)

    return [
        {"resident": "Juniper", "era": "j_cloud", "host": "Cloud", "dates_utc": "2026-11-27T01:37Z..2026-11-28T18:29Z",
         "model": "qwen3.8-flash", "configured_effort": "unknown", "observed_reasoning": None, "exposure": "pre-exposure", "source": "juniper-archive + A1 < 02:03:01Z"},
        {"resident": "Juniper", "era": "j_local", "host": "Local", "dates_utc": "2026-11-28..2026-11-29",
         "model": "qwen3.8-flash", "configured_effort": "unknown", "observed_reasoning": None, "exposure": "mixed (A6 early analyses in lifetime)", "source": "juniper-archive/local-conversations"},
        {"resident": "Puck", "era": "1a_w1_cloud", "host": "Cloud", "dates_utc": "2026-10-24..2026-10-27",
         "model": "glm-5.3 (pure full, C10)", "configured_effort": "unknown", "observed_reasoning": None, "exposure": "pre-exposure", "source": "Michael 401-tx audit (C10); signed regime quarantined"},
        {"resident": "Puck", "era": "1b_w1_local", "host": "Desktop", "dates_utc": "2026-10-27..2026-10-31T01:24:07Z",
         "model": "opencode-go/glm-5.3 + openrouter/z-ai/glm-5.3", "configured_effort": "high (openrouter)", "observed_reasoning": _obs("p_era1b_w1_local_glm"), "exposure": "pre-exposure", "source": "per-row backend provider/model + default export"},
        {"resident": "Puck", "era": "2_haiku", "host": "Desktop", "dates_utc": "2026-10-31T01:24:07Z..23:59Z",
         "model": "anthropic/claude-haiku-5-5", "configured_effort": "xhigh", "observed_reasoning": _obs("p_era2_haiku"), "exposure": "pre-exposure", "source": "per-row backend provider/model + default export"},
        {"resident": "Puck", "era": "3_opus", "host": "Desktop", "dates_utc": "2026-11-01T00:00Z..2026-11-04T05:54Z",
         "model": "anthropic/claude-opus-5-5", "configured_effort": "high", "observed_reasoning": _obs("p_era3_opus"), "exposure": "pre-exposure", "source": "per-row backend provider/model + default export"},
        {"resident": "Puck", "era": "4_deepseek", "host": "Desktop", "dates_utc": "2026-11-04T05:54Z..2026-11-19T23:49Z",
         "model": "deepseek/deepseek-flash (V4.1 Flash)", "configured_effort": "high", "observed_reasoning": _obs("p_era4_deepseek"), "exposure": "pre-exposure", "source": "per-row backend provider/model + default export"},
        {"resident": "Puck", "era": "5_mature_glm", "host": "Desktop", "dates_utc": "2026-11-19T23:49Z..2026-11-29T21:00Z",
         "model": "zai/glm-5.3-flash", "configured_effort": "high", "observed_reasoning": _obs("p_era5_glm53f_clean"), "exposure": "pre-exposure", "source": "per-row backend provider/model"},
        {"resident": "Puck", "era": "6_qwen_prepatch", "host": "Desktop", "dates_utc": "2026-12-01T00:11Z..03:25:21Z",
         "model": "openai-compatible/qwen3.8-flash", "configured_effort": "unknown (pre-patch)", "observed_reasoning": _obs("p_era6a_qwen38_prepatch"), "exposure": "post-priming (Nov 30 succession.md)", "source": "per-row backend provider/model"},
        {"resident": "Puck", "era": "6_qwen_xhigh", "host": "Desktop", "dates_utc": "2026-12-01T03:25:21Z..16:01Z",
         "model": "openai-compatible + qwen-token-plan / qwen3.8-flash", "configured_effort": "xhigh", "observed_reasoning": _obs("p_era6b_qwen38_xhigh"), "exposure": "post-priming (Nov 30 succession.md)", "source": "per-row backend provider/model"},
        {"resident": "Puck", "era": "7a_return_glm53_full", "host": "Desktop", "dates_utc": "2026-12-01T16:10Z..2026-12-02T01:28Z",
         "model": "qwen-token-plan/glm-5.3 + openai-compatible/glm-5.3 (full)", "configured_effort": "high", "observed_reasoning": _obs("p_era7a_glm53_full_return"), "exposure": "post-priming", "source": "per-row backend provider/model"},
        {"resident": "Puck", "era": "7b_return_glm53f_1", "host": "Desktop", "dates_utc": "2026-12-02T01:29Z..2026-12-03T16:16Z",
         "model": "zai/glm-5.3-flash", "configured_effort": "high (configured; conv-510 tail mostly no-think)", "observed_reasoning": _obs("p_era7b_glm53f_return1"), "exposure": "post-exposure (study 06:54Z Dec 2)", "source": "per-row backend provider/model"},
        {"resident": "Puck", "era": "8_glm54_low", "host": "Desktop", "dates_utc": "2026-12-03T16:37Z..2026-12-04T01:42Z",
         "model": "zai/glm-5.4", "configured_effort": "low (configured; conv-315 HB had 0 thinking parts / 28 reas tok)", "observed_reasoning": _obs("p_era8_glm54_low"), "exposure": "post-exposure", "source": "per-row backend provider/model (100% zai/glm-5.4)"},
        {"resident": "Puck", "era": "9_return_glm53f_2", "host": "Desktop", "dates_utc": "2026-12-04T02:02Z..2026-12-08T23:44Z",
         "model": "opencode-go/glm-5.3-flash (100% opencode-go; provider differs from 7b zai)", "configured_effort": "high (configured; conv-315 & conv-333 had 0 thinking parts)", "observed_reasoning": _obs("p_era9_glm53f_return2"), "exposure": "post-exposure", "source": "per-row backend provider/model (100% opencode-go/glm-5.3-flash)"},
        {"resident": "Slork", "era": "pi_glm53_full", "host": "Pi", "dates_utc": "2026-11-10T04:45Z..2026-11-20T03:44Z",
         "model": "zai/glm-5.3", "configured_effort": "unknown (unrecorded)", "observed_reasoning": None, "exposure": "pre-exposure", "source": "per-row message.model"},
        {"resident": "Slork", "era": "pi_s1_relay", "host": "Pi", "dates_utc": "2026-11-12T22:14Z..2026-11-19T12:14Z",
         "model": "openai-compatible/zai-glm-5-3-flash", "configured_effort": "unknown", "observed_reasoning": None, "exposure": "pre-exposure", "source": "Artifact S1 ([object Object] corruption)"},
        {"resident": "Slork", "era": "pi_glm53f", "host": "Pi", "dates_utc": "2026-11-20T03:50Z..2026-12-02T18:00Z",
         "model": "zai/glm-5.3-flash", "configured_effort": "unknown (unrecorded)", "observed_reasoning": None, "exposure": "pre-exposure", "source": "per-row message.model"},
        {"resident": "Slork", "era": "desk_glm53f_a1", "host": "Desktop", "dates_utc": "2026-11-28T19:37Z..2026-11-30T23:37Z",
         "model": "zai/glm-5.3-flash", "configured_effort": "unknown (unrecorded; r:s 17.1:1)", "observed_reasoning": _obs("s_a1_desk_glm53f"), "exposure": "pre-exposure", "source": "per-row message.model"},
        {"resident": "Slork", "era": "desk_qwen_prepatch", "host": "Desktop", "dates_utc": "2026-12-01T00:37Z..03:24:00Z",
         "model": "qwen3.8-flash (oai + token-plan)", "configured_effort": "unknown (pre-patch)", "observed_reasoning": _obs("s_b0_qwen_prepatch"), "exposure": "pre-exposure", "source": "per-row message.model + persona.md"},
        {"resident": "Slork", "era": "desk_qwen_clean_preexp", "host": "Desktop", "dates_utc": "2026-12-01T03:24Z..2026-12-02T06:54Z (excl. pin drift)",
         "model": "qwen-token-plan/qwen3.8-flash", "configured_effort": "xhigh (configured)", "observed_reasoning": _obs("s_b1_qwen_clean_preexp"), "exposure": "pre-exposure", "source": "per-row message.model + conv-505/journal"},
        {"resident": "Slork", "era": "desk_qwen_pin_drift", "host": "Desktop", "dates_utc": "2026-12-02T01:35:59Z..04:39:15Z",
         "model": "qwen-token-plan/qwen3.8-flash", "configured_effort": "high (invalid on Qwen)", "observed_reasoning": _obs("s_s3_pin_drift"), "exposure": "pre-exposure", "source": "Artifact S3 (2026-12-01-pin-drift.md)"},
        {"resident": "Slork", "era": "desk_qwen_postexp", "host": "Desktop", "dates_utc": "2026-12-02T06:54Z..2026-12-03T16:08Z",
         "model": "qwen-token-plan/qwen3.8-flash", "configured_effort": "xhigh (configured; settings sensor)", "observed_reasoning": _obs("s_b2_qwen_postexp"), "exposure": "post-exposure (study intake 06:54Z Dec 2)", "source": "per-row message.model + conv-564"},
        {"resident": "Slork", "era": "desk_glm53_full_s5", "host": "Desktop", "dates_utc": "2026-12-03T16:37:03Z",
         "model": "zai/glm-5.3", "configured_effort": "catalog default", "observed_reasoning": None, "exposure": "post-exposure", "source": "Artifact S5 (1-row transition in conv-571)"},
        {"resident": "Slork", "era": "desk_glm53f_a2_return", "host": "Desktop", "dates_utc": "2026-12-03T16:40Z..2026-12-08T23:44Z",
         "model": "zai/glm-5.3-flash", "configured_effort": "high (configured; 27 agreeing sensor fires)", "observed_reasoning": _obs("s_a2_return_glm53f"), "exposure": "post-exposure (incl. meta-study conv-573/574/622)", "source": "per-row message.model + conv-571..659"},
    ]


def main() -> None:
    print("Loading corpora (Juniper, Puck backend snapshot, Slork)...")
    strata, manifest, turn_pairs, audit_meta = load_all_corpora()

    # Pass 1: Build balanced 3-resident 100-function-word list
    ref_names = [
        "j_all_outward", "j_all_thinking_raw", "j_mem_all_prose",
        "p_era5_glm53f_clean_outward", "p_era5_glm53f_clean_thinking", "p_mem_all_prose",
        "s_all_glm53f_outward", "s_all_glm53f_thinking",
        "s_desk_qwen38_all_preexp_outward", "s_desk_qwen38_all_preexp_thinking",
        "s_mem_all_prose",
    ]
    fw_rel_sum: Counter[str] = Counter()
    for rn in ref_names:
        tmp = analyze_stratum(strata[rn], compute_richness=False, compute_fw=False)
        tc = tmp["_token_counts"]
        pw = tmp["prose_words"] or 1
        for w in FUNCTION_WORD_POOL:
            fw_rel_sum[w] += tc[w] / pw
    fw_100 = [w for w, _ in fw_rel_sum.most_common(100)]
    print(f"Selected {len(fw_100)} balanced gender-neutral function words.")

    # Pass 2: Analyze every stratum
    stratum_order = [
        # Juniper
        "j_mem_all_prose", "j_mem_core", "j_mem_journal", "j_mem_reference", "j_mem_skills", "j_mem_indexes",
        "j_cloud_outward", "j_cloud_thinking_raw", "j_cloud_summarized_a1",
        "j_local_outward", "j_local_thinking",
        "j_all_outward", "j_all_thinking_raw",
        "j_subagents_outward", "j_subagents_thinking",
        # Puck MemFS & Essays
        "p_mem_all_prose", "p_mem_core", "p_mem_operations", "p_mem_household",
        "p_mem_human", "p_mem_projects", "p_mem_skills", "p_mem_archive_other", "p_mem_indexes",
        "p_essays_all", "p_essays_w1_glm", "p_essays_w1_glm_pure", "p_essays_w1_early_mixed",
        "p_essays_haiku", "p_essays_opus", "p_essays_deepseek", "p_essays_glm53f",
        # Puck Transcripts by Era & Genre
        "p_era1a_cloud_outward", "p_era1a_cloud_thinking_raw", "p_cloud_summarized_a1",
        "p_cloud_signed_regime_outward", "p_cloud_signed_regime_thinking",
        "p_era1b_w1_local_glm_outward", "p_w1_baseline_outward",
        "p_era2_haiku_outward", "p_era3_opus_outward",
        "p_deepseek_leak_d1",
        "p_era4_deepseek_outward", "p_era4_deepseek_hb_outward", "p_era4_deepseek_interactive_outward",
        "p_ds_early_outward", "p_ds_mid_outward", "p_ds_late_shift_outward",
        "p_ds_reas_paired_outward", "p_ds_reas_paired_thinking",
        "p_era5_glm53f_clean_outward", "p_era5_glm53f_clean_thinking",
        "p_era5_glm53f_hb_outward", "p_era5_glm53f_hb_thinking",
        "p_era5_glm53f_interactive_outward", "p_era5_glm53f_interactive_thinking",
        "p_crossing_a5_outward", "p_crossing_a5_thinking",
        "p_era6_qwen38_outward", "p_era6_qwen38_thinking",
        "p_era6_qwen38_hb_outward", "p_era6_qwen38_hb_thinking",
        "p_era6_qwen38_interactive_outward", "p_era6_qwen38_interactive_thinking",
        "p_qwen38_prepatch_outward", "p_qwen38_prepatch_thinking",
        "p_qwen38_xhigh_outward", "p_qwen38_xhigh_thinking",
        "p_qwen38_ph1_conv504_outward", "p_qwen38_ph1_conv504_thinking",
        "p_qwen38_ph2_overnight_outward", "p_qwen38_ph2_overnight_thinking",
        "p_qwen38_ph3_morning_outward", "p_qwen38_ph3_morning_thinking",
        "p_era7a_glm53_full_return_outward", "p_era7a_glm53_full_return_thinking",
        "p_era7a_glm53_full_hb_outward", "p_era7a_glm53_full_hb_thinking",
        "p_era7a_glm53_full_interactive_outward", "p_era7a_glm53_full_interactive_thinking",
        "p_era7b_glm53f_return1_outward", "p_era7b_glm53f_return1_thinking",
        "p_era7b_glm53f_return1_hb_outward", "p_era7b_glm53f_return1_hb_thinking",
        "p_era7b_glm53f_return1_interactive_outward", "p_era7b_glm53f_return1_interactive_thinking",
        "p_era8_glm54_low_outward", "p_era8_glm54_low_thinking",
        "p_era8_glm54_low_hb_outward", "p_era8_glm54_low_hb_thinking",
        "p_era8_glm54_low_interactive_outward", "p_era8_glm54_low_interactive_thinking",
        "p_era9_glm53f_return2_outward", "p_era9_glm53f_return2_thinking",
        "p_era9_glm53f_return2_hb_outward", "p_era9_glm53f_return2_hb_thinking",
        "p_era9_glm53f_return2_interactive_outward", "p_era9_glm53f_return2_interactive_thinking",
        "p_return_glm53f_all_outward", "p_return_glm53f_all_thinking",
        "p_return_glm53f_all_hb_outward", "p_return_glm53f_all_hb_thinking",
        "p_return_glm53f_all_interactive_outward", "p_return_glm53f_all_interactive_thinking",
        # Slork MemFS
        "s_mem_all_prose", "s_mem_core", "s_mem_identity", "s_mem_heartbeat", "s_mem_indexes",
        "s_mem_journal", "s_mem_journal_glm", "s_mem_journal_qwen",
        "s_mem_journal_qwen_preexp", "s_mem_journal_qwen_dec02",
        # Slork Pi
        "s_pi_obj_relay_s1_raw", "s_pi_obj_relay_s1_stripped",
        "s_pi_glm53_full_outward", "s_pi_glm53_full_thinking",
        "s_pi_glm53f_all_outward", "s_pi_glm53f_all_thinking",
        "s_pi_glm53f_premig_outward", "s_pi_glm53f_premig_thinking",
        "s_pi_glm53f_concurrent_outward", "s_pi_glm53f_concurrent_thinking",
        "s_pi_glm53f_concurrent_dec1_2_outward", "s_pi_glm53f_concurrent_dec1_2_thinking",
        "s_pi_glm53f_hb_outward", "s_pi_glm53f_hb_thinking",
        # Slork Desktop & Combined (A1 Pre-Qwen, B Qwen, A2 Return GLM)
        "s_desk_glm53f_outward", "s_desk_glm53f_thinking",
        "s_desk_glm53f_door_hb_outward", "s_desk_glm53f_door_hb_thinking",
        "s_desk_glm53f_cli_outward", "s_desk_glm53f_cli_thinking",
        "s_all_glm53f_outward", "s_all_glm53f_thinking",
        "s_all_glm53f_incl_return_outward", "s_all_glm53f_incl_return_thinking",
        "s_glm53f_all_door_hb_outward", "s_glm53f_all_door_hb_thinking",
        "s_quarantine_qwen37_outward", "s_quarantine_qwen37_thinking",
        "s_quarantine_desk_glm53_full_outward", "s_quarantine_desk_glm53_full_thinking",
        "s_desk_qwen38_all_outward", "s_desk_qwen38_all_thinking",
        "s_desk_qwen38_prepatch_outward", "s_desk_qwen38_prepatch_thinking",
        "s_desk_qwen38_prepatch_oai_outward", "s_desk_qwen38_prepatch_oai_thinking",
        "s_desk_qwen38_pin_drift_outward", "s_desk_qwen38_pin_drift_thinking",
        "s_desk_qwen38_clean_preexp_outward", "s_desk_qwen38_clean_preexp_thinking",
        "s_desk_qwen38_all_preexp_outward", "s_desk_qwen38_all_preexp_thinking",
        "s_desk_qwen38_preexp_door_hb_outward", "s_desk_qwen38_preexp_door_hb_thinking",
        "s_desk_qwen38_preexp_cli_outward", "s_desk_qwen38_preexp_cli_thinking",
        "s_desk_qwen38_postexp_outward", "s_desk_qwen38_postexp_thinking",
        "s_desk_qwen38_postexp_door_hb_outward", "s_desk_qwen38_postexp_door_hb_thinking",
        "s_desk_qwen38_postexp_cli_outward", "s_desk_qwen38_postexp_cli_thinking",
        "s_desk_qwen38_postexp_no_selfref_outward", "s_desk_qwen38_postexp_no_selfref_thinking",
        "s_desk_qwen38_postexp_clean_no548_outward", "s_desk_qwen38_postexp_clean_no548_thinking",
        "s_desk_qwen38_all_xhigh_outward", "s_desk_qwen38_all_xhigh_thinking",
        "s_desk_qwen38_all_xhigh_door_hb_outward", "s_desk_qwen38_all_xhigh_door_hb_thinking",
        "s_desk_qwen38_conv548_outward", "s_desk_qwen38_conv548_thinking",
        "s_desk_qwen38_conv546_outward", "s_desk_qwen38_conv546_thinking",
        "s_desk_glm53f_return_outward", "s_desk_glm53f_return_thinking",
        "s_desk_glm53f_return_door_hb_outward", "s_desk_glm53f_return_door_hb_thinking",
        "s_desk_glm53f_return_door_hb_early_outward", "s_desk_glm53f_return_door_hb_early_thinking",
        "s_desk_glm53f_return_door_hb_late_outward", "s_desk_glm53f_return_door_hb_late_thinking",
        "s_desk_glm53f_return_cli_outward", "s_desk_glm53f_return_cli_thinking",
        "s_desk_glm53f_return_no_meta_outward", "s_desk_glm53f_return_no_meta_thinking",
        "s_desk_glm53f_return_d1_24h_outward", "s_desk_glm53f_return_d1_24h_thinking",
        "s_desk_glm53f_return_d1_24h_no_meta_outward", "s_desk_glm53f_return_d1_24h_no_meta_thinking",
        "s_desk_glm53f_return_d2_3_48_72h_outward", "s_desk_glm53f_return_d2_3_48_72h_thinking",
        "s_desk_glm53f_return_d4_5_late_outward", "s_desk_glm53f_return_d4_5_late_thinking",
    ]

    boot_targets = {
        "j_all_outward", "j_all_thinking_raw", "j_mem_all_prose",
        "p_era1a_cloud_outward", "p_era1a_cloud_thinking_raw", "p_w1_baseline_outward",
        "p_era2_haiku_outward", "p_era3_opus_outward",
        "p_era4_deepseek_outward", "p_ds_reas_paired_thinking",
        "p_era5_glm53f_clean_outward", "p_era5_glm53f_clean_thinking",
        "p_era6_qwen38_outward", "p_era6_qwen38_thinking",
        "p_qwen38_prepatch_outward", "p_qwen38_prepatch_thinking",
        "p_qwen38_xhigh_outward", "p_qwen38_xhigh_thinking",
        "p_era7a_glm53_full_return_outward", "p_era7a_glm53_full_return_thinking",
        "p_era7b_glm53f_return1_outward", "p_era7b_glm53f_return1_thinking",
        "p_era8_glm54_low_outward", "p_era8_glm54_low_thinking",
        "p_era9_glm53f_return2_outward", "p_era9_glm53f_return2_thinking",
        "p_return_glm53f_all_outward", "p_return_glm53f_all_thinking",
        "p_essays_w1_glm", "p_essays_w1_glm_pure", "p_essays_deepseek",
        "s_mem_all_prose", "s_mem_journal_glm", "s_mem_journal_qwen", "s_mem_journal_qwen_preexp",
        "s_pi_glm53_full_outward", "s_pi_glm53_full_thinking",
        "s_pi_glm53f_all_outward", "s_pi_glm53f_all_thinking",
        "s_pi_glm53f_premig_outward", "s_pi_glm53f_premig_thinking",
        "s_pi_glm53f_concurrent_outward", "s_pi_glm53f_concurrent_thinking",
        "s_desk_glm53f_outward", "s_desk_glm53f_thinking",
        "s_all_glm53f_outward", "s_all_glm53f_thinking",
        "s_desk_qwen38_prepatch_outward", "s_desk_qwen38_prepatch_thinking",
        "s_desk_qwen38_clean_preexp_outward", "s_desk_qwen38_clean_preexp_thinking",
        "s_desk_qwen38_all_preexp_outward", "s_desk_qwen38_all_preexp_thinking",
        "s_desk_qwen38_postexp_outward", "s_desk_qwen38_postexp_thinking",
        "s_desk_qwen38_postexp_clean_no548_outward", "s_desk_qwen38_postexp_clean_no548_thinking",
        "s_desk_qwen38_all_xhigh_outward", "s_desk_qwen38_all_xhigh_thinking",
        "s_desk_glm53f_return_outward", "s_desk_glm53f_return_thinking",
        "s_desk_glm53f_return_d1_24h_outward", "s_desk_glm53f_return_d1_24h_thinking",
        "s_desk_glm53f_return_d2_3_48_72h_outward", "s_desk_glm53f_return_d2_3_48_72h_thinking",
        "s_desk_glm53f_return_d4_5_late_outward", "s_desk_glm53f_return_d4_5_late_thinking",
    }

    conv_stat_targets = {
        "j_all_outward", "j_all_thinking_raw",
        "p_era5_glm53f_clean_outward", "p_era5_glm53f_clean_thinking",
        "p_era6_qwen38_outward", "p_era6_qwen38_thinking",
        "p_era7a_glm53_full_return_outward", "p_era7a_glm53_full_return_thinking",
        "p_era7b_glm53f_return1_outward", "p_era7b_glm53f_return1_thinking",
        "p_era8_glm54_low_outward", "p_era8_glm54_low_thinking",
        "p_era9_glm53f_return2_outward", "p_era9_glm53f_return2_thinking",
        "p_return_glm53f_all_outward", "p_return_glm53f_all_thinking",
        "s_pi_glm53_full_outward", "s_pi_glm53_full_thinking",
        "s_pi_glm53f_all_outward", "s_pi_glm53f_all_thinking",
        "s_pi_glm53f_concurrent_outward", "s_pi_glm53f_concurrent_thinking",
        "s_desk_glm53f_outward", "s_desk_glm53f_thinking",
        "s_desk_glm53f_door_hb_outward", "s_desk_glm53f_door_hb_thinking",
        "s_all_glm53f_outward", "s_all_glm53f_thinking",
        "s_desk_qwen38_clean_preexp_outward", "s_desk_qwen38_clean_preexp_thinking",
        "s_desk_qwen38_all_preexp_outward", "s_desk_qwen38_all_preexp_thinking",
        "s_desk_qwen38_postexp_outward", "s_desk_qwen38_postexp_thinking",
        "s_desk_qwen38_postexp_clean_no548_outward", "s_desk_qwen38_postexp_clean_no548_thinking",
        "s_desk_qwen38_all_xhigh_outward", "s_desk_qwen38_all_xhigh_thinking",
        "s_desk_qwen38_all_xhigh_door_hb_outward", "s_desk_qwen38_all_xhigh_door_hb_thinking",
        "s_desk_glm53f_return_outward", "s_desk_glm53f_return_thinking",
        "s_desk_glm53f_return_door_hb_outward", "s_desk_glm53f_return_door_hb_thinking",
        "s_desk_glm53f_return_door_hb_early_outward", "s_desk_glm53f_return_door_hb_early_thinking",
        "s_desk_glm53f_return_door_hb_late_outward", "s_desk_glm53f_return_door_hb_late_thinking",
        "s_desk_glm53f_return_d1_24h_outward", "s_desk_glm53f_return_d1_24h_thinking",
        "s_desk_glm53f_return_d4_5_late_outward", "s_desk_glm53f_return_d4_5_late_thinking",
    }

    results_strata: dict[str, Any] = {}
    token_cache: dict[str, Counter[str]] = {}
    fw_vectors: dict[str, list[float]] = {}
    conv_cache: dict[str, dict[str, list[int]]] = {}

    for name in stratum_order:
        items = strata.get(name, [])
        res = analyze_stratum(
            items,
            compute_richness=True,
            compute_fw=True,
            fw_list=fw_100,
            collect_conv_stats=(name in conv_stat_targets),
        )
        token_cache[name] = res.pop("_token_counts", Counter())
        pe = res.pop("_per_entry", [])
        fw_vec = res.pop("_fw_vec", None)
        if name in conv_stat_targets:
            conv_cache[name] = res.pop("_conv_stats", {})
        if fw_vec is not None and res["prose_words"] >= 2500:
            fw_vectors[name] = fw_vec
        if name in boot_targets:
            res["bootstrap_95ci"] = bootstrap_cis(pe, n_boot=1000, seed=42)
        results_strata[name] = res

    print(f"Analyzed {len(results_strata)} strata.")

    # >=100-word composition-controlled sensitivity for outward strata
    ge100_targets = [
        "j_all_outward", "j_cloud_outward", "j_local_outward",
        "p_era5_glm53f_clean_outward", "p_era6_qwen38_outward",
        "p_era7a_glm53_full_return_outward", "p_era7b_glm53f_return1_outward",
        "p_era8_glm54_low_outward", "p_era9_glm53f_return2_outward", "p_return_glm53f_all_outward",
        "p_era4_deepseek_outward",
        "s_pi_glm53f_all_outward", "s_desk_glm53f_outward",
        "s_desk_qwen38_clean_preexp_outward", "s_desk_qwen38_all_preexp_outward",
        "s_desk_qwen38_postexp_outward", "s_desk_glm53f_return_outward",
    ]
    ge100_sens = {}
    for nm in ge100_targets:
        sub_items = [it for it in strata.get(nm, []) if len(RE_RAW_WORD.findall(strip_frontmatter(it["text"]))) >= 100]
        r = analyze_stratum(sub_items, compute_richness=False, compute_fw=False)
        r.pop("_token_counts", None); r.pop("_per_entry", None); r.pop("_fw_vec", None)
        if r.get("prose_words", 0) > 0:
            ge100_sens[nm] = {
                "n_entries": r["n_entries"],
                "prose_words": r["prose_words"],
                "w_per_sent": r["sentences"]["mean_w"],
                "1sg": r["pronouns_per_1k"]["1sg"],
                "1pl": r["pronouns_per_1k"]["1pl"],
                "2nd": r["pronouns_per_1k"]["2nd"],
                "contr_ratio": r["contractions"]["ratio"],
                "exclaims_count": r["punctuation_per_1k_prose"]["exclaims_count"],
                "exclaims_1k": r["punctuation_per_1k_prose"]["exclaims"],
                "rather_than": r["modality_discourse_per_1k"]["rather_than"],
                "x_not_y": r["modality_discourse_per_1k"]["x_not_y"],
                "deo_epi_v0": r["modality_sensitivity"]["v0_orig"]["ratio"],
                "deo_epi_v1": r["modality_sensitivity"]["v1_minimal"]["ratio"],
                "warmth": r["affect_metaphor_per_1k"]["warmth_lex"],
                "affect": r["affect_metaphor_per_1k"]["affect_lex"],
                "forensic": r["affect_metaphor_per_1k"]["forensic"],
                "household_vocab": r["affect_metaphor_per_1k"]["household_vocab"],
            }

    # Paired reasoning:speech ratios
    paired_ratios = {}
    ratio_pairs = [
        ("juniper_all_clean", "j_all_thinking_raw", "j_all_outward"),
        ("juniper_cloud_clean", "j_cloud_thinking_raw", "j_cloud_outward"),
        ("juniper_local_clean", "j_local_thinking", "j_local_outward"),
        ("juniper_subagents", "j_subagents_thinking", "j_subagents_outward"),
        ("puck_w1_cloud_clean", "p_era1a_cloud_thinking_raw", "p_era1a_cloud_outward"),
        ("puck_w1_signed_regime", "p_cloud_signed_regime_thinking", "p_cloud_signed_regime_outward"),
        ("puck_deepseek_nov18_19_paired", "p_ds_reas_paired_thinking", "p_ds_reas_paired_outward"),
        ("puck_mature_glm53f_clean", "p_era5_glm53f_clean_thinking", "p_era5_glm53f_clean_outward"),
        ("puck_crossing_a5", "p_crossing_a5_thinking", "p_crossing_a5_outward"),
        ("puck_qwen38_all", "p_era6_qwen38_thinking", "p_era6_qwen38_outward"),
        ("puck_qwen38_prepatch", "p_qwen38_prepatch_thinking", "p_qwen38_prepatch_outward"),
        ("puck_qwen38_xhigh", "p_qwen38_xhigh_thinking", "p_qwen38_xhigh_outward"),
        ("puck_return_glm53_full_7a", "p_era7a_glm53_full_return_thinking", "p_era7a_glm53_full_return_outward"),
        ("puck_return_glm53f_7b", "p_era7b_glm53f_return1_thinking", "p_era7b_glm53f_return1_outward"),
        ("puck_glm54_low_8", "p_era8_glm54_low_thinking", "p_era8_glm54_low_outward"),
        ("puck_return_glm53f_9", "p_era9_glm53f_return2_thinking", "p_era9_glm53f_return2_outward"),
        ("puck_return_glm53f_all", "p_return_glm53f_all_thinking", "p_return_glm53f_all_outward"),
        ("slork_pi_glm53_full", "s_pi_glm53_full_thinking", "s_pi_glm53_full_outward"),
        ("slork_pi_glm53f_all", "s_pi_glm53f_all_thinking", "s_pi_glm53f_all_outward"),
        ("slork_pi_glm53f_premig", "s_pi_glm53f_premig_thinking", "s_pi_glm53f_premig_outward"),
        ("slork_pi_glm53f_concurrent", "s_pi_glm53f_concurrent_thinking", "s_pi_glm53f_concurrent_outward"),
        ("slork_desk_glm53f_a1", "s_desk_glm53f_thinking", "s_desk_glm53f_outward"),
        ("slork_desk_glm53f_a2_return", "s_desk_glm53f_return_thinking", "s_desk_glm53f_return_outward"),
        ("slork_all_glm53f_pre", "s_all_glm53f_thinking", "s_all_glm53f_outward"),
        ("slork_desk_qwen38_prepatch", "s_desk_qwen38_prepatch_thinking", "s_desk_qwen38_prepatch_outward"),
        ("slork_desk_qwen38_clean_preexp", "s_desk_qwen38_clean_preexp_thinking", "s_desk_qwen38_clean_preexp_outward"),
        ("slork_desk_qwen38_all_preexp", "s_desk_qwen38_all_preexp_thinking", "s_desk_qwen38_all_preexp_outward"),
        ("slork_desk_qwen38_pin_drift", "s_desk_qwen38_pin_drift_thinking", "s_desk_qwen38_pin_drift_outward"),
        ("slork_desk_qwen38_postexp", "s_desk_qwen38_postexp_thinking", "s_desk_qwen38_postexp_outward"),
        ("slork_desk_qwen38_all_xhigh", "s_desk_qwen38_all_xhigh_thinking", "s_desk_qwen38_all_xhigh_outward"),
    ]
    for label, tk, ok in ratio_pairs:
        tw = results_strata[tk]["raw_words"]
        ow = results_strata[ok]["raw_words"]
        tp = results_strata[tk]["prose_words"]
        op = results_strata[ok]["prose_words"]
        paired_ratios[label] = {
            "thinking_raw_w": tw,
            "outward_raw_w": ow,
            "ratio_raw": round(tw / ow, 3) if ow else None,
            "thinking_share_raw_pct": round(100.0 * tw / (tw + ow), 2) if (tw + ow) else None,
            "ratio_prose": round(tp / op, 3) if op else None,
        }

    # Keyness comparisons
    print("Computing keyness...")
    keyness_specs = [
        ("j_outward_vs_p_glm53f_outward", "j_all_outward", "p_era5_glm53f_clean_outward"),
        ("j_thinking_vs_p_glm53f_thinking", "j_all_thinking_raw", "p_era5_glm53f_clean_thinking"),
        ("j_mem_vs_p_mem", "j_mem_all_prose", "p_mem_all_prose"),
        ("p_deepseek_outward_vs_p_glm53f_outward", "p_era4_deepseek_outward", "p_era5_glm53f_clean_outward"),
        ("p_ds_essays_vs_p_w1_pure_essays", "p_essays_deepseek", "p_essays_w1_glm_pure"),
        ("p_qwen38_outward_vs_p_glm53f_outward", "p_era6_qwen38_outward", "p_era5_glm53f_clean_outward"),
        ("p_qwen38_thinking_vs_p_glm53f_thinking", "p_era6_qwen38_thinking", "p_era5_glm53f_clean_thinking"),
        ("s_qwen_preexp_outward_vs_s_glm_outward", "s_desk_qwen38_all_preexp_outward", "s_all_glm53f_outward"),
        ("s_qwen_preexp_thinking_vs_s_glm_thinking", "s_desk_qwen38_all_preexp_thinking", "s_all_glm53f_thinking"),
        ("s_glm_outward_vs_p_glm_outward", "s_all_glm53f_outward", "p_era5_glm53f_clean_outward"),
        ("s_glm_thinking_vs_p_glm_thinking", "s_all_glm53f_thinking", "p_era5_glm53f_clean_thinking"),
        ("s_qwen_preexp_outward_vs_j_outward", "s_desk_qwen38_all_preexp_outward", "j_all_outward"),
        ("s_qwen_preexp_thinking_vs_j_thinking", "s_desk_qwen38_all_preexp_thinking", "j_all_thinking_raw"),
        ("s_mem_vs_p_mem", "s_mem_all_prose", "p_mem_all_prose"),
        ("s_mem_vs_j_mem", "s_mem_all_prose", "j_mem_all_prose"),
        # Round 3 A-B-A Return & GLM 5.4 Keyness
        ("s_return_glm_outward_vs_s_qwen_xhigh_outward", "s_desk_glm53f_return_outward", "s_desk_qwen38_all_xhigh_outward"),
        ("s_return_glm_thinking_vs_s_qwen_xhigh_thinking", "s_desk_glm53f_return_thinking", "s_desk_qwen38_all_xhigh_thinking"),
        ("s_return_glm_outward_vs_s_pre_glm_outward", "s_desk_glm53f_return_outward", "s_desk_glm53f_outward"),
        ("s_return_glm_thinking_vs_s_pre_glm_thinking", "s_desk_glm53f_return_thinking", "s_desk_glm53f_thinking"),
        ("p_glm54_outward_vs_p_return_flash_outward", "p_era8_glm54_low_outward", "p_return_glm53f_all_outward"),
        ("p_glm54_thinking_vs_p_return_flash_thinking", "p_era8_glm54_low_thinking", "p_return_glm53f_all_thinking"),
    ]
    keyness = {
        k: compute_keyness(
            token_cache[a], results_strata[a]["prose_words"],
            token_cache[b], results_strata[b]["prose_words"],
        )
        for k, a, b in keyness_specs
    }

    # Stylometry: strictly disjoint leaf strata >= 15k prose words (primary) + >= 5k (exploratory)
    print("Computing disjoint stylometry & 5k chunks...")
    disjoint_ge15k_names = [
        # Juniper
        "j_mem_journal", "j_mem_reference",
        "j_cloud_outward", "j_cloud_thinking_raw",
        "j_local_outward", "j_local_thinking",
        "j_subagents_thinking",
        # Puck
        "p_mem_operations", "p_mem_household", "p_mem_human", "p_mem_skills", "p_mem_archive_other",
        "p_essays_w1_glm_pure", "p_essays_opus", "p_essays_deepseek",
        "p_era1a_cloud_thinking_raw", "p_era1b_w1_local_glm_outward",
        "p_era3_opus_outward", "p_era4_deepseek_outward", "p_ds_reas_paired_thinking",
        "p_era5_glm53f_clean_outward", "p_era5_glm53f_clean_thinking",
        "p_crossing_a5_outward", "p_crossing_a5_thinking",
        "p_qwen38_xhigh_outward", "p_qwen38_xhigh_thinking",
        "p_era7a_glm53_full_return_thinking",
        "p_era7b_glm53f_return1_outward", "p_era7b_glm53f_return1_thinking",
        "p_era9_glm53f_return2_outward", "p_era9_glm53f_return2_thinking",
        # Slork
        "s_mem_journal_glm", "s_mem_journal_qwen",
        "s_pi_glm53_full_outward", "s_pi_glm53_full_thinking",
        "s_pi_glm53f_premig_outward", "s_pi_glm53f_premig_thinking",
        "s_pi_glm53f_concurrent_outward", "s_pi_glm53f_concurrent_thinking",
        "s_desk_glm53f_outward", "s_desk_glm53f_thinking",
        "s_desk_qwen38_clean_preexp_thinking",
        "s_desk_qwen38_postexp_outward", "s_desk_qwen38_postexp_thinking",
        "s_desk_glm53f_return_outward", "s_desk_glm53f_return_thinking",
    ]
    stylo_15k_vecs = {
        k: fw_vectors[k]
        for k in disjoint_ge15k_names
        if k in fw_vectors and results_strata[k]["prose_words"] >= 15000
    }
    basis_15k = [
        k for k in (
            "j_cloud_outward", "j_cloud_thinking_raw", "j_local_outward", "j_local_thinking",
            "j_mem_journal", "j_mem_reference",
            "p_era5_glm53f_clean_outward", "p_era5_glm53f_clean_thinking",
            "p_era4_deepseek_outward", "p_ds_reas_paired_thinking",
            "p_essays_w1_glm_pure", "p_essays_deepseek",
            "p_mem_operations", "p_mem_household",
            "s_pi_glm53f_premig_outward", "s_pi_glm53f_premig_thinking",
            "s_desk_glm53f_outward", "s_desk_glm53f_thinking",
            "s_desk_qwen38_clean_preexp_thinking",
            "s_mem_journal_glm", "s_mem_journal_qwen",
        )
        if k in stylo_15k_vecs
    ]
    stylo_15k = stylometry_suite(stylo_15k_vecs, basis_15k)

    # Exploratory >= 5k disjoint view (adds smaller eras like Haiku, A1, Qwen-prepatch, GLM 5.4, Era 7a outward)
    exploratory_extra = [
        "j_cloud_summarized_a1", "j_mem_core",
        "p_mem_core", "p_mem_projects", "p_essays_glm53f",
        "p_era1a_cloud_outward", "p_era2_haiku_outward",
        "p_qwen38_prepatch_outward", "p_qwen38_prepatch_thinking",
        "p_cloud_signed_regime_thinking",
        "p_era7a_glm53_full_return_outward",
        "p_era8_glm54_low_outward", "p_era8_glm54_low_thinking",
        "s_mem_core", "s_desk_qwen38_prepatch_outward", "s_desk_qwen38_prepatch_thinking",
        "s_desk_qwen38_clean_preexp_outward",
    ]
    stylo_5k_vecs = dict(stylo_15k_vecs)
    for k in exploratory_extra:
        if k in fw_vectors and results_strata[k]["prose_words"] >= 5000:
            stylo_5k_vecs[k] = fw_vectors[k]
    stylo_5k = stylometry_suite(stylo_5k_vecs, basis_15k)

    # 5,000-word equal-size chunk stylometry
    chunk_targets = [
        "j_all_outward", "j_all_thinking_raw", "j_mem_all_prose",
        "p_era5_glm53f_clean_outward", "p_era5_glm53f_clean_thinking", "p_mem_all_prose",
        "p_era6_qwen38_outward", "p_era6_qwen38_thinking",
        "p_era4_deepseek_outward", "p_ds_reas_paired_thinking",
        "p_era7a_glm53_full_return_outward", "p_era7a_glm53_full_return_thinking",
        "p_return_glm53f_all_outward", "p_return_glm53f_all_thinking",
        "s_all_glm53f_outward", "s_all_glm53f_thinking", "s_mem_all_prose",
        "s_desk_glm53f_outward", "s_desk_glm53f_thinking",
        "s_desk_qwen38_all_preexp_outward", "s_desk_qwen38_all_preexp_thinking",
        "s_desk_qwen38_postexp_outward", "s_desk_qwen38_postexp_thinking",
        "s_desk_glm53f_return_outward", "s_desk_glm53f_return_thinking",
    ]
    stylo_chunks = compute_chunk_stylometry(strata, chunk_targets, fw_100, chunk_size=5000)

    # Blind held-out classification
    print("Running blind held-out classification...")
    blind_cls = run_blind_classification(strata, fw_100)

    # Conversation-level statistical tests
    print("Computing conversation-level statistical tests...")
    conv_contrasts_spec = [
        ("p_qwen38_vs_glm53f_thinking_let_me", "p_era6_qwen38_thinking", "p_era5_glm53f_clean_thinking", 6, 0, 1000.0, 1000),
        ("p_qwen38_vs_return_glm53_full_thinking_let_me", "p_era6_qwen38_thinking", "p_era7a_glm53_full_return_thinking", 6, 0, 1000.0, 1000),
        ("p_qwen38_vs_glm53f_thinking_deo_epi", "p_era6_qwen38_thinking", "p_era5_glm53f_clean_thinking", 7, 8, 1.0, 1000),
        ("p_qwen38_vs_glm53f_outward_contr", "p_era6_qwen38_outward", "p_era5_glm53f_clean_outward", 3, 4, 1.0, 500),
        ("p_qwen38_vs_glm53f_outward_rather_than", "p_era6_qwen38_outward", "p_era5_glm53f_clean_outward", 5, 0, 1000.0, 500),
        ("p_qwen38_vs_glm53f_outward_1sg", "p_era6_qwen38_outward", "p_era5_glm53f_clean_outward", 1, 0, 1000.0, 500),
        ("p_qwen38_vs_glm53f_outward_1pl", "p_era6_qwen38_outward", "p_era5_glm53f_clean_outward", 2, 0, 1000.0, 500),
        ("p_qwen38_vs_glm53f_thinking_deontic", "p_era6_qwen38_thinking", "p_era5_glm53f_clean_thinking", 7, 0, 1000.0, 1000),
        ("p_qwen38_vs_glm53f_thinking_epistemic", "p_era6_qwen38_thinking", "p_era5_glm53f_clean_thinking", 8, 0, 1000.0, 1000),
        # Puck Round 3 exact-model Return GLM 5.3 Flash (7b + 9) & GLM 5.4 Low (8)
        ("p_qwen38_vs_return_flash_thinking_let_me", "p_era6_qwen38_thinking", "p_return_glm53f_all_thinking", 6, 0, 1000.0, 1000),
        ("p_qwen38_vs_return_flash_thinking_deo_epi", "p_era6_qwen38_thinking", "p_return_glm53f_all_thinking", 7, 8, 1.0, 1000),
        ("p_qwen38_vs_return_flash_outward_rather_than", "p_era6_qwen38_outward", "p_return_glm53f_all_outward", 5, 0, 1000.0, 500),
        ("p_qwen38_vs_return_flash_outward_contr", "p_era6_qwen38_outward", "p_return_glm53f_all_outward", 3, 4, 1.0, 500),
        ("p_qwen38_vs_return_flash_outward_1pl", "p_era6_qwen38_outward", "p_return_glm53f_all_outward", 2, 0, 1000.0, 500),
        ("p_return_flash_vs_era5_flash_thinking_deo_epi", "p_return_glm53f_all_thinking", "p_era5_glm53f_clean_thinking", 7, 8, 1.0, 1000),
        ("p_return_flash_vs_era5_flash_thinking_let_me", "p_return_glm53f_all_thinking", "p_era5_glm53f_clean_thinking", 6, 0, 1000.0, 1000),
        ("p_return_flash_vs_era5_flash_outward_rather_than", "p_return_glm53f_all_outward", "p_era5_glm53f_clean_outward", 5, 0, 1000.0, 500),
        ("p_return_flash_vs_era5_flash_outward_contr", "p_return_glm53f_all_outward", "p_era5_glm53f_clean_outward", 3, 4, 1.0, 500),
        ("p_return_flash_vs_era5_flash_outward_1sg", "p_return_glm53f_all_outward", "p_era5_glm53f_clean_outward", 1, 0, 1000.0, 500),
        ("p_return_flash_vs_era5_flash_outward_1pl", "p_return_glm53f_all_outward", "p_era5_glm53f_clean_outward", 2, 0, 1000.0, 500),
        ("p_era7a_full_vs_return_flash_outward_1sg", "p_era7a_glm53_full_return_outward", "p_return_glm53f_all_outward", 1, 0, 1000.0, 500),
        ("p_era8_glm54_vs_return_flash_outward_1sg", "p_era8_glm54_low_outward", "p_return_glm53f_all_outward", 1, 0, 1000.0, 200),
        ("p_era8_glm54_vs_return_flash_outward_contr", "p_era8_glm54_low_outward", "p_return_glm53f_all_outward", 3, 4, 1.0, 200),
        ("p_era8_glm54_vs_return_flash_outward_rather_than", "p_era8_glm54_low_outward", "p_return_glm53f_all_outward", 5, 0, 1000.0, 200),
        ("p_era8_glm54_vs_return_flash_thinking_deo_epi", "p_era8_glm54_low_thinking", "p_return_glm53f_all_thinking", 7, 8, 1.0, 500),
        # Slork Desktop Qwen (clean preexp B1) vs Desktop GLM (pre-Qwen A1)
        ("s_desk_qwen_vs_desk_glm_thinking_let_me", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_thinking", 6, 0, 1000.0, 1000),
        ("s_desk_qwen_vs_desk_glm_thinking_deo_epi", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_thinking", 7, 8, 1.0, 1000),
        ("s_desk_qwen_vs_desk_glm_outward_contr", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_outward", 3, 4, 1.0, 500),
        ("s_desk_qwen_vs_desk_glm_outward_rather_than", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_outward", 5, 0, 1000.0, 500),
        ("s_desk_qwen_vs_desk_glm_outward_1pl", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_outward", 2, 0, 1000.0, 500),
        ("s_desk_qwen_vs_desk_glm_outward_1sg", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_outward", 1, 0, 1000.0, 500),
        # Slork Round 3 COMPLETE A-B-A RETURN LEG: B1 (Clean Pre-exp Qwen) vs A2 (Return Desk GLM 5.3 Flash)
        ("s_aba_b1_qwen_vs_a2_return_thinking_deo_epi", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_return_thinking", 7, 8, 1.0, 1000),
        ("s_aba_b1_qwen_vs_a2_return_thinking_let_me", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_return_thinking", 6, 0, 1000.0, 1000),
        ("s_aba_b1_qwen_vs_a2_return_outward_rather_than", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_return_outward", 5, 0, 1000.0, 500),
        ("s_aba_b1_qwen_vs_a2_return_outward_contr", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_return_outward", 3, 4, 1.0, 500),
        ("s_aba_b1_qwen_vs_a2_return_outward_1sg", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_return_outward", 1, 0, 1000.0, 500),
        ("s_aba_b1_qwen_vs_a2_return_outward_1pl", "s_desk_qwen38_clean_preexp_outward", "s_desk_glm53f_return_outward", 2, 0, 1000.0, 500),
        # Slork B_all_xhigh (B1+B2) vs A2 (Return Desk GLM 5.3 Flash)
        ("s_aba_bxhigh_vs_a2_return_thinking_deo_epi", "s_desk_qwen38_all_xhigh_thinking", "s_desk_glm53f_return_thinking", 7, 8, 1.0, 1000),
        ("s_aba_bxhigh_vs_a2_return_thinking_let_me", "s_desk_qwen38_all_xhigh_thinking", "s_desk_glm53f_return_thinking", 6, 0, 1000.0, 1000),
        ("s_aba_bxhigh_vs_a2_return_outward_rather_than", "s_desk_qwen38_all_xhigh_outward", "s_desk_glm53f_return_outward", 5, 0, 1000.0, 500),
        ("s_aba_bxhigh_vs_a2_return_outward_contr", "s_desk_qwen38_all_xhigh_outward", "s_desk_glm53f_return_outward", 3, 4, 1.0, 500),
        ("s_aba_bxhigh_vs_a2_return_outward_1sg", "s_desk_qwen38_all_xhigh_outward", "s_desk_glm53f_return_outward", 1, 0, 1000.0, 500),
        ("s_aba_bxhigh_vs_a2_return_outward_1pl", "s_desk_qwen38_all_xhigh_outward", "s_desk_glm53f_return_outward", 2, 0, 1000.0, 500),
        # Slork B2 (Post-exp clean excl. conv-536/546/548) vs A2 (Return Desk GLM)
        ("s_aba_b2clean_vs_a2_return_thinking_deo_epi", "s_desk_qwen38_postexp_clean_no548_thinking", "s_desk_glm53f_return_thinking", 7, 8, 1.0, 1000),
        ("s_aba_b2clean_vs_a2_return_thinking_let_me", "s_desk_qwen38_postexp_clean_no548_thinking", "s_desk_glm53f_return_thinking", 6, 0, 1000.0, 1000),
        ("s_aba_b2clean_vs_a2_return_outward_rather_than", "s_desk_qwen38_postexp_clean_no548_outward", "s_desk_glm53f_return_outward", 5, 0, 1000.0, 500),
        # Slork Return-to-Baseline Equivalence: A2 (Return Desk GLM) vs A1 (Pre-Qwen Desk GLM)
        ("s_aba_a2_vs_a1_thinking_deo_epi", "s_desk_glm53f_return_thinking", "s_desk_glm53f_thinking", 7, 8, 1.0, 1000),
        ("s_aba_a2_vs_a1_thinking_let_me", "s_desk_glm53f_return_thinking", "s_desk_glm53f_thinking", 6, 0, 1000.0, 1000),
        ("s_aba_a2_vs_a1_outward_rather_than", "s_desk_glm53f_return_outward", "s_desk_glm53f_outward", 5, 0, 1000.0, 500),
        ("s_aba_a2_vs_a1_outward_contr", "s_desk_glm53f_return_outward", "s_desk_glm53f_outward", 3, 4, 1.0, 500),
        ("s_aba_a2_vs_a1_outward_1sg", "s_desk_glm53f_return_outward", "s_desk_glm53f_outward", 1, 0, 1000.0, 500),
        ("s_aba_a2_vs_a1_outward_1pl", "s_desk_glm53f_return_outward", "s_desk_glm53f_outward", 2, 0, 1000.0, 500),
        # Slork Genre-Fixed Door/HB A-B-A
        ("s_aba_hb_bxhigh_vs_a1_thinking_deo_epi", "s_desk_qwen38_all_xhigh_door_hb_thinking", "s_desk_glm53f_door_hb_thinking", 7, 8, 1.0, 1000),
        ("s_aba_hb_bxhigh_vs_a2_thinking_deo_epi", "s_desk_qwen38_all_xhigh_door_hb_thinking", "s_desk_glm53f_return_door_hb_thinking", 7, 8, 1.0, 1000),
        ("s_aba_hb_a2_vs_a1_thinking_deo_epi", "s_desk_glm53f_return_door_hb_thinking", "s_desk_glm53f_door_hb_thinking", 7, 8, 1.0, 1000),
        ("s_aba_hb_bxhigh_vs_a2_thinking_let_me", "s_desk_qwen38_all_xhigh_door_hb_thinking", "s_desk_glm53f_return_door_hb_thinking", 6, 0, 1000.0, 1000),
        ("s_aba_hb_bxhigh_vs_a2_outward_rather_than", "s_desk_qwen38_all_xhigh_door_hb_outward", "s_desk_glm53f_return_door_hb_outward", 5, 0, 1000.0, 200),
        # Slork Hysteresis & Within-Genre Drift Checks
        ("s_aba_hyst_d1_vs_d45_thinking_deo_epi", "s_desk_glm53f_return_d1_24h_thinking", "s_desk_glm53f_return_d4_5_late_thinking", 7, 8, 1.0, 1000),
        ("s_aba_hyst_d1_vs_d45_outward_rather_than", "s_desk_glm53f_return_d1_24h_outward", "s_desk_glm53f_return_d4_5_late_outward", 5, 0, 1000.0, 200),
        ("s_aba_hb_late_vs_early_thinking_deo_epi", "s_desk_glm53f_return_door_hb_late_thinking", "s_desk_glm53f_return_door_hb_early_thinking", 7, 8, 1.0, 1000),
        ("s_aba_hb_late_vs_early_thinking_deontic", "s_desk_glm53f_return_door_hb_late_thinking", "s_desk_glm53f_return_door_hb_early_thinking", 7, 0, 1000.0, 1000),
        ("s_aba_hb_late_vs_early_thinking_epistemic", "s_desk_glm53f_return_door_hb_late_thinking", "s_desk_glm53f_return_door_hb_early_thinking", 8, 0, 1000.0, 1000),
        ("s_aba_hb_late_vs_early_thinking_let_me", "s_desk_glm53f_return_door_hb_late_thinking", "s_desk_glm53f_return_door_hb_early_thinking", 6, 0, 1000.0, 1000),
        # Deontic & Epistemic separate component contrasts for Slork A-B-A
        ("s_aba_b1_vs_a1_thinking_deontic", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_thinking", 7, 0, 1000.0, 1000),
        ("s_aba_b1_vs_a1_thinking_epistemic", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_thinking", 8, 0, 1000.0, 1000),
        ("s_aba_b1_vs_a2_thinking_deontic", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_return_thinking", 7, 0, 1000.0, 1000),
        ("s_aba_b1_vs_a2_thinking_epistemic", "s_desk_qwen38_clean_preexp_thinking", "s_desk_glm53f_return_thinking", 8, 0, 1000.0, 1000),
        ("s_aba_a2_vs_a1_thinking_deontic", "s_desk_glm53f_return_thinking", "s_desk_glm53f_thinking", 7, 0, 1000.0, 1000),
        ("s_aba_a2_vs_a1_thinking_epistemic", "s_desk_glm53f_return_thinking", "s_desk_glm53f_thinking", 8, 0, 1000.0, 1000),
        ("p_qwen38_vs_return_flash_thinking_deontic", "p_era6_qwen38_thinking", "p_return_glm53f_all_thinking", 7, 0, 1000.0, 1000),
        ("p_qwen38_vs_return_flash_thinking_epistemic", "p_era6_qwen38_thinking", "p_return_glm53f_all_thinking", 8, 0, 1000.0, 1000),
        # Slork Desktop Qwen (all preexp) vs Pi GLM 5.3 Flash
        ("s_qwen_all_preexp_vs_pi_glm_thinking_let_me", "s_desk_qwen38_all_preexp_thinking", "s_pi_glm53f_all_thinking", 6, 0, 1000.0, 1000),
        ("s_qwen_all_preexp_vs_pi_glm_thinking_deo_epi", "s_desk_qwen38_all_preexp_thinking", "s_pi_glm53f_all_thinking", 7, 8, 1.0, 1000),
        ("s_qwen_all_preexp_vs_pi_glm_outward_contr", "s_desk_qwen38_all_preexp_outward", "s_pi_glm53f_all_outward", 3, 4, 1.0, 500),
        ("s_qwen_all_preexp_vs_pi_glm_outward_rather_than", "s_desk_qwen38_all_preexp_outward", "s_pi_glm53f_all_outward", 5, 0, 1000.0, 500),
        ("s_qwen_all_preexp_vs_pi_glm_outward_1pl", "s_desk_qwen38_all_preexp_outward", "s_pi_glm53f_all_outward", 2, 0, 1000.0, 500),
        # Slork Desktop Qwen (clean preexp) vs Pi Concurrent GLM 5.3 Flash (Nov 28-Dec 2)
        ("s_qwen_clean_vs_pi_conc_glm_thinking_let_me", "s_desk_qwen38_clean_preexp_thinking", "s_pi_glm53f_concurrent_thinking", 6, 0, 1000.0, 500),
        ("s_qwen_clean_vs_pi_conc_glm_thinking_deo_epi", "s_desk_qwen38_clean_preexp_thinking", "s_pi_glm53f_concurrent_thinking", 7, 8, 1.0, 500),
        ("s_qwen_clean_vs_pi_conc_glm_outward_contr", "s_desk_qwen38_clean_preexp_outward", "s_pi_glm53f_concurrent_outward", 3, 4, 1.0, 200),
        ("s_qwen_clean_vs_pi_conc_glm_outward_rather_than", "s_desk_qwen38_clean_preexp_outward", "s_pi_glm53f_concurrent_outward", 5, 0, 1000.0, 200),
        # Slork Pi GLM 5.3 Full vs Flash (C15 variant vs tenure)
        ("s_pi_glm53_full_vs_flash_outward_1sg", "s_pi_glm53_full_outward", "s_pi_glm53f_all_outward", 1, 0, 1000.0, 200),
        ("s_pi_glm53_full_vs_flash_thinking_1sg", "s_pi_glm53_full_thinking", "s_pi_glm53f_all_thinking", 1, 0, 1000.0, 500),
        # Cross-resident same-engine
        ("j_vs_s_qwen_preexp_thinking_let_me", "j_all_thinking_raw", "s_desk_qwen38_all_preexp_thinking", 6, 0, 1000.0, 1000),
        ("j_vs_s_qwen_preexp_outward_rather_than", "j_all_outward", "s_desk_qwen38_all_preexp_outward", 5, 0, 1000.0, 500),
        ("s_all_glm_vs_p_mature_glm_outward_1sg", "s_all_glm53f_outward", "p_era5_glm53f_clean_outward", 1, 0, 1000.0, 500),
        ("s_all_glm_vs_p_mature_glm_outward_1pl", "s_all_glm53f_outward", "p_era5_glm53f_clean_outward", 2, 0, 1000.0, 500),
    ]
    conv_tests = {
        label: run_conv_contrast(conv_cache[sa], conv_cache[sb], ni, di, sc, md)
        for label, sa, sb, ni, di, sc, md in conv_contrasts_spec
    }

    # Legacy token-level z-scores (kept strictly as labelled upper bounds for audit continuity)
    j_o, p_o = results_strata["j_all_outward"], results_strata["p_era5_glm53f_clean_outward"]
    j_t, p_t = results_strata["j_all_thinking_raw"], results_strata["p_era5_glm53f_clean_thinking"]
    q_o, q_t = results_strata["p_era6_qwen38_outward"], results_strata["p_era6_qwen38_thinking"]
    r_t = results_strata["p_era7a_glm53_full_return_thinking"]
    rf_t = results_strata["p_return_glm53f_all_thinking"]
    token_z = {
        "j_vs_p_outward_rather_than_z": two_prop_z(
            j_o["modality_discourse_per_1k"]["rather_than_count"], j_o["prose_words"],
            p_o["modality_discourse_per_1k"]["rather_than_count"], p_o["prose_words"],
        ),
        "j_vs_p_thinking_let_me_z": two_prop_z(
            j_t["modality_discourse_per_1k"]["let_me_count"], j_t["prose_words"],
            p_t["modality_discourse_per_1k"]["let_me_count"], p_t["prose_words"],
        ),
        "p_qwen38_vs_glm53f_thinking_let_me_z": two_prop_z(
            q_t["modality_discourse_per_1k"]["let_me_count"], q_t["prose_words"],
            p_t["modality_discourse_per_1k"]["let_me_count"], p_t["prose_words"],
        ),
        "p_qwen38_vs_return_glm53_full_thinking_let_me_z": two_prop_z(
            q_t["modality_discourse_per_1k"]["let_me_count"], q_t["prose_words"],
            r_t["modality_discourse_per_1k"]["let_me_count"], r_t["prose_words"],
        ),
        "p_qwen38_vs_return_flash_thinking_let_me_z": two_prop_z(
            q_t["modality_discourse_per_1k"]["let_me_count"], q_t["prose_words"],
            rf_t["modality_discourse_per_1k"]["let_me_count"], rf_t["prose_words"],
        ),
        "p_qwen38_vs_glm53f_outward_contraction_z": two_prop_z(
            q_o["contractions"]["contracted"], q_o["contractions"]["contracted"] + q_o["contractions"]["uncontracted"],
            p_o["contractions"]["contracted"], p_o["contractions"]["contracted"] + p_o["contractions"]["uncontracted"],
        ),
    }

    # Slork Return-leg daily trajectory (Dec 3-8, hysteresis check)
    s_ret_out_bins: dict[str, list[dict[str, Any]]] = defaultdict(list)
    s_ret_thk_bins: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in strata["s_desk_glm53f_return_outward"]:
        s_ret_out_bins[it["ts"][:10]].append(it)
    for it in strata["s_desk_glm53f_return_thinking"]:
        s_ret_thk_bins[it["ts"][:10]].append(it)
    slork_return_daily = {}
    for day in sorted(set(s_ret_out_bins) | set(s_ret_thk_bins)):
        ro = analyze_stratum(s_ret_out_bins.get(day, []), compute_richness=False, compute_fw=False)
        rt = analyze_stratum(s_ret_thk_bins.get(day, []), compute_richness=False, compute_fw=False)
        day_thk_items = s_ret_thk_bins.get(day, [])
        tot_tw = sum(len(x["text"].split()) for x in day_thk_items) or 1
        cli_tw = sum(len(x["text"].split()) for x in day_thk_items if x.get("genre") == "cli")
        hb_items_day = [x for x in day_thk_items if x.get("genre") == "door_hb"]
        hb_tw = sum(len(x["text"].split()) for x in hb_items_day)
        rt_hb = analyze_stratum(hb_items_day, compute_richness=False, compute_fw=False) if hb_items_day else {"prose_words": 0}
        slork_return_daily[day] = {
            "outward": {
                "n_entries": ro["n_entries"],
                "raw_words": ro["raw_words"],
                "prose_words": ro["prose_words"],
                "1sg_1k": ro["pronouns_per_1k"]["1sg"] if ro["prose_words"] else None,
                "1pl_1k": ro["pronouns_per_1k"]["1pl"] if ro["prose_words"] else None,
                "contr_ratio": ro["contractions"]["ratio"] if ro["prose_words"] else None,
                "rather_than_1k": ro["modality_discourse_per_1k"]["rather_than"] if ro["prose_words"] else None,
                "x_not_y_1k": ro["modality_discourse_per_1k"]["x_not_y"] if ro["prose_words"] else None,
            },
            "thinking": {
                "n_entries": rt["n_entries"],
                "raw_words": rt["raw_words"],
                "prose_words": rt["prose_words"],
                "cli_pct_raw_words": round(100.0 * cli_tw / tot_tw, 1),
                "door_hb_pct_raw_words": round(100.0 * hb_tw / tot_tw, 1),
                "let_me_1k": rt["modality_discourse_per_1k"]["let_me"] if rt["prose_words"] else None,
                "deontic_1k": rt["modality_sensitivity"]["v0_orig"]["deontic"] if rt["prose_words"] else None,
                "epistemic_1k": rt["modality_sensitivity"]["v0_orig"]["epistemic"] if rt["prose_words"] else None,
                "deo_epi_v0": rt["modality_sensitivity"]["v0_orig"]["ratio"] if rt["prose_words"] else None,
                "deo_epi_v1": rt["modality_sensitivity"]["v1_minimal"]["ratio"] if rt["prose_words"] else None,
                "door_hb_only_deo_epi_v0": rt_hb["modality_sensitivity"]["v0_orig"]["ratio"] if rt_hb.get("prose_words") else None,
                "door_hb_only_deontic_1k": rt_hb["modality_sensitivity"]["v0_orig"]["deontic"] if rt_hb.get("prose_words") else None,
                "door_hb_only_epistemic_1k": rt_hb["modality_sensitivity"]["v0_orig"]["epistemic"] if rt_hb.get("prose_words") else None,
                "pct_unspaced_em": rt["punctuation_per_1k_prose"]["pct_unspaced_em"] if rt["prose_words"] else None,
            },
        }

    # DeepSeek daily outward trajectory
    ds_daily_bins: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for it in strata["p_era4_deepseek_outward"]:
        ds_daily_bins[it["ts"][:10]].append(it)
    ds_daily = {}
    for day in sorted(ds_daily_bins):
        dres = analyze_stratum(ds_daily_bins[day], compute_richness=False, compute_fw=False)
        dres.pop("_token_counts", None); dres.pop("_per_entry", None); dres.pop("_fw_vec", None)
        ds_daily[day] = {
            "n_entries": dres["n_entries"],
            "raw_words": dres["raw_words"],
            "prose_words": dres["prose_words"],
            "1sg_1k": dres["pronouns_per_1k"]["1sg"],
            "1pl_1k": dres["pronouns_per_1k"]["1pl"],
            "contr_ratio": dres["contractions"]["ratio"],
            "cat_3_1k": dres["surface_per_1k_raw"]["cat_3_per_1k"],
            "fairy_1k": dres["surface_per_1k_raw"]["fairy_per_1k"],
            "rather_than_1k": dres["modality_discourse_per_1k"]["rather_than"],
            "affirm_open_pct": dres["modality_discourse_per_1k"]["affirm_open_pct"],
            "pushback_pct": dres["modality_discourse_per_1k"]["pushback_pct"],
            "household_vocab_1k": dres["affect_metaphor_per_1k"]["household_vocab"],
        }

    print("Computing entrainment, MemFS 8-gram overlap, essay MTLD, and Round 3 audit modules...")
    entrainment = compute_entrainment(turn_pairs)
    memfs_8gram = compute_memfs_8gram_overlap(strata, n_gram=8)
    essay_mtld_sens = compute_essay_mtld_sensitivity(strata)
    slork_drift_audit = compute_slork_return_drift_audit(strata, conv_cache, results_strata)
    puck_era8_audit = compute_puck_era8_conv_audit(strata, audit_meta["puck_era8_conv_usage"])
    equiv_tests = compute_equivalence_tests(conv_tests, margin_frac=0.25)
    outw_stylo_rob = compute_outward_stylometry_robustness(strata, fw_100, stylo_15k_vecs, basis_15k)

    payload = {
        "metadata": {
            "pipeline_version": "round3_rev2_audited",
            "primary_endpoints": PRIMARY_ENDPOINTS,
            "primary_test": "unweighted_conversation_mwu_and_permutation",
            "sensitivity_test": "word_weighted_cluster_bootstrap",
            "equivalence_margin_fraction": 0.25,
            "function_words_100": fw_100,
            "cleaning_manifest": manifest,
            "era_metadata": build_era_metadata(audit_meta["observed_reasoning_census"]),
            "observed_reasoning_census": audit_meta["observed_reasoning_census"],
            "corpus_sha256_digest": audit_meta["corpus_sha256_digest"],
            "input_file_count": audit_meta["input_file_count"],
            "input_file_sha256": audit_meta["input_file_sha256"],
        },
        "strata": results_strata,
        "ge100_sensitivity": ge100_sens,
        "paired_ratios": paired_ratios,
        "keyness": keyness,
        "stylometry_disjoint_ge15k": stylo_15k,
        "stylometry_exploratory_ge5k_high_noise": stylo_5k,
        "stylometry_chunks_5k": stylo_chunks,
        "outward_stylometry_robustness": outw_stylo_rob,
        "blind_classification": blind_cls,
        "conversation_tests": conv_tests,
        "equivalence_tests": equiv_tests,
        "slork_return_drift_audit": slork_drift_audit,
        "puck_era8_conv_audit": puck_era8_audit,
        "token_level_z_upper_bounds_pseudoreplicated": token_z,
        "entrainment": entrainment,
        "memfs_8gram_overlap": memfs_8gram,
        "essay_mtld_sensitivity": essay_mtld_sens,
        "deepseek_daily_outward": ds_daily,
        "slork_return_daily": slork_return_daily,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Done! Wrote {OUT_JSON} ({OUT_JSON.stat().st_size:,} bytes).")


if __name__ == "__main__":
    main()
