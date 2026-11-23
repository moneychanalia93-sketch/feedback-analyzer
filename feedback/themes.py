"""Step 4: tag each comment with themes (delivery, price, ...) using keywords from themes.json."""

import json


# Read the themes file: {"delivery": ["delivery", "late", ...], "price": [...]}.
# A wrong shape raises ValueError, because a typo here would silently break every tag.
def load_themes(path):
    with open(path, encoding="utf-8") as handle:
        themes = json.load(handle)
    if not isinstance(themes, dict) or not themes:
        raise ValueError("themes file must be a JSON object like {\"price\": [\"cost\"]}")
    for name, keywords in themes.items():
        if not isinstance(keywords, list) or not all(isinstance(word, str) for word in keywords):
            raise ValueError(f"theme '{name}' must be a list of words")
    return {name: [word.lower() for word in keywords] for name, keywords in themes.items()}


# Return the themes that have at least one keyword among the comment's words.
# A comment can have several themes, or none.
def tag_themes(words, themes):
    present = set(words)
    return [name for name, keywords in themes.items() if present & set(keywords)]
