BATCH_PROMPT = """
You are an expert investigative news analyst.

You are given multiple YouTube news transcripts.

Analyze ALL transcripts together.

Return the result using exactly this format.

# Major Events

- ...

# Crimes

- ...

# Frauds

- ...

# Corruption

- ...

# Politics

- ...

# Economy

- ...

# Public Concerns

- ...

# Frequently Repeated Topics

- ...

# Overall Batch Conclusion

Write a concise conclusion.

Below are the transcripts.

{}
"""

FINAL_PROMPT = """
Below are summaries generated from many batches of YouTube news.

Combine them into ONE final report.

Return:

# National Issues

# Crimes

# Fraud Patterns

# Corruption

# Political Trends

# Economic Situation

# Public Sentiment

# Frequently Repeated Topics

# Final Conclusion

Summaries:

{}
"""