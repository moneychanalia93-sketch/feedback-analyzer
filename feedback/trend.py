"""Step 6a: how often each theme is mentioned each month, and how often negatively."""


# Group tagged comments by month and theme.
# Returns {"2026-03": {"delivery": [mentions, negative_mentions]}}, months in date order.
# A comment with two themes counts once for each theme.
def monthly_trend(comments):
    trend = {}
    for comment in comments:
        month = comment["date"][:7]
        for theme in comment["themes"]:
            counts = trend.setdefault(month, {}).setdefault(theme, [0, 0])
            counts[0] += 1
            if comment["sentiment"] == "negative":
                counts[1] += 1
    return dict(sorted(trend.items()))
