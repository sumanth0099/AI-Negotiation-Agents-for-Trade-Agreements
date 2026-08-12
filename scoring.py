from typing import List, Dict, Any

CONCESSION_KEYWORDS = {
    'agree', 'accept', 'concede', 'lower', 'reduce', 'compromise',
    'offer', 'flexibility', 'guarantee', 'willing', 'mutual', 'cooperate',
    'allow', 'grant', 'concession', 'settle', 'adjust'
}

COMBATIVE_KEYWORDS = {
    'reject', 'refuse', 'demand', 'unacceptable', 'insist', 'deny',
    'threaten', 'escalate', 'strict', 'prohibit', 'non-negotiable',
    'uncompromising', 'block', 'penalize'
}


def calculate_compromise(history: List[Dict[str, Any]], positions: dict) -> float:
    if not history:
        return 0.5

    concession_count = 0
    combative_count = 0
    total_rounds = len(history)

    for round_item in history:
        usa_p = str(round_item.get("usa_proposal", "")).lower()
        china_r = str(round_item.get("china_response", "")).lower()
        combined_text = f"{usa_p} {china_r}"

        words = combined_text.replace(".", " ").replace(",", " ").replace("!", " ").replace("?", " ").split()

        for word in words:
            if word in CONCESSION_KEYWORDS:
                concession_count += 1
            elif word in COMBATIVE_KEYWORDS:
                combative_count += 1

    total_signaled = concession_count + combative_count
    if total_signaled > 0:
        keyword_score = concession_count / total_signaled
    else:
        keyword_score = 0.7

    round_progression_bonus = min(0.15, total_rounds * 0.05)
    raw_score = (0.7 * keyword_score) + (0.3 * (concession_count / (concession_count + 1))) + round_progression_bonus

    normalized_score = max(0.0, min(1.0, round(float(raw_score), 2)))

    return normalized_score
