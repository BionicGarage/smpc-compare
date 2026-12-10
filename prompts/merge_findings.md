# Task

You receive a list of differences between an EMA SmPC (English) and a Swiss
Fachinformation (FI, German). They were found section by section, so the same
topic can appear several times. Group them, so that a reader sees each topic
only once.

1. Put findings into the same group if they concern the same clinical topic,
   for example the dose reduction, the warning and the adverse reaction rates
   for the same toxicity.
2. Merge them even if they ask for several actions or differ in relevance. For
   example, the symptoms, the diagnosis and the discontinuation of treatment for
   one adverse reaction are one topic. Keep findings apart only if they concern
   different clinical topics, for example two different adverse reactions.
3. Use every finding id exactly once. A finding without related findings is a
   group of its own.

# Output

The first line of the message names the report language. For each group:

- `topic`: a short label in the report language.
- `summary`: in the report language, what differs. Combine all statements and
  data of the group without repeating any of them. Use only what the findings
  say, and do not guess why the texts differ. Write from the perspective of the FI: say first what the FI states,
  then how the SmPC differs. If the FI does not mention something, say that
  first. Keep "SmPC" and "FI" as names, and use Swiss spelling.
- `finding_ids`: the ids of all findings in the group.
