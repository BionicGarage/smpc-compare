# smpc-compare

**Finds the differences between an EU label (EMA SmPC, English) and the Swiss label
(Swissmedic Fachinformation, German) that matter when global product training or promotional materials are adapted
for Switzerland, and rates how much each one matters.**

## Results first: evaluation against an expert gold standard

| Product | Role in development | Precision | Recall | Relevance agreement |
|---|---|---|---|---|
| **Kesimpta** (ofatumumab) | **Held out**: rules were not tuned on it | **96.9 %** (62/64) | **98.4 %** (62/63) | **85.5 %** (53/62) |
| Alecensa (alectinib) | Development product, first run | 92.1 % (35/38) | 100 % (35/35) | 77.1 % (27/35) |

- **Precision:** share of reported differences that are real.
- **Recall:** share of known real differences that the tool found.
- **Relevance agreement:** share of real differences where the tool's rating
  (high / medium / low) matches the expert's.
- **Gold standard:** every finding was checked against both source texts and
  rated by a pharmaceutical expert (Dr. Nikolaus Schaefer). Duplicates count once.
  See [How the gold standard was made](#how-the-gold-standard-was-made): recall
  and relevance agreement are upper bounds, not independent measurements.
- **Cross-check:** before the Kesimpta run, a list of 16 expected differences was
  written down independently by another AI model. The tool found all 16 topics, plus many more.

See [Limits](#limits) for what these numbers do and do not show.

![Demo: running the comparison and reading the report](docs/demo.gif)

## The problem

Pharmaceutical companies build training, medical and promotional materials
once, based on the EU label. Before they can be used in Switzerland, someone has
to check them against the Swiss label. The two documents:

- are in different languages (English and German),
- use different structures (numbered sections vs. named rubrics),
- are updated at different times,
- differ in ways that range from a changed contraindication to a comma.

Today an expert reads both documents side by side. It takes hours per product,
and the important differences hide among dozens of harmless ones.

## The solution

`smpc-compare` reads both PDFs, pairs each SmPC section with its Swiss
counterpart, and asks Claude to list every difference with:

- a **quote from each document**, which the tool checks against the source text,
  so invented quotes are caught;
- a **relevance rating** with a reason: *high* if treatment or advice differs
  (for example a contraindication only in Switzerland), *medium* for additional
  data without a changed recommendation, *low* for differences that do not change
  practice;
- the **perspective of the Swiss label**: what the FI says first, then how the
  SmPC differs.

A second step merges findings about the same clinical topic, so each topic
appears once. The result is an HTML report in German, French, Italian or
English, with high relevance highlighted and all quotes one click away.

On Kesimpta, the whole comparison (20 sections, 78 findings, 38 topics in the
report) took a few minutes and cost about $1.65 in API calls, plus the merge step.

## Architecture

```mermaid
flowchart LR
    A[SmPC PDF<br>EMA, English] --> C[extract.py<br>text, page footers removed]
    B[FI PDF<br>Swissmedic, German] --> C
    C --> D[section_map.json<br>SmPC section ↔ FI rubric]
    D --> E[compare.py<br>Claude, one call per section<br>strict JSON schema]
    E --> F{Quotes found<br>in source text?}
    F --> G[merge.py<br>Claude groups findings<br>by clinical topic]
    G --> H[report.py<br>HTML report<br>de / fr / it / en]
    E --> I[evaluate.py<br>precision, recall,<br>relevance agreement]
    J[Gold standard<br>expert ratings] --> I
```

Design choices:

- **No framework.** Plain Python, the Anthropic SDK, `pypdf` and `pytest`. Every
  step is a small function that can be read and tested on its own (50 tests).
- **Structured output.** Each answer must match a JSON schema, so the code never
  parses free text.
- **Grounded answers.** Every finding carries quotes, and the pipeline checks
  that they appear in the source documents.
- **Expert knowledge as data.** The mapping between SmPC sections and Swiss
  rubrics and the relevance rules live in files a domain expert can edit
  ([data/section_map.json](data/section_map.json), [prompts/](prompts/)).
- **Prompt caching.** Both documents are sent once and read from the cache for
  the other sections.
- **Evals before tuning.** The prompt rules were refined on one product and then
  tested on a product they had never seen.

## How the gold standard was made

The gold standard was built by reviewing the tool's output, not by reading
both labels independently first:

1. The tool compared all sections and saved its findings.
2. The expert checked every finding against both source texts, marked it as a
   real difference or not, and rated its relevance (high, medium, low), with a
   reason where the rating differs from the tool's.
3. Findings that repeat another finding were pre-filled as duplicates by Claude
   and confirmed by the expert. Duplicates count once.
4. Differences the expert noticed while reviewing, but the tool did not report,
   were added as "missed".

This has two consequences. Recall only counts differences that came up during
this review, and the expert saw the tool's rating before giving their own, which
can pull the two ratings together. The recall and relevance agreement figures are
therefore best read as upper bounds.

## Limits

- **Small sample.** Two products, one expert annotator. The numbers show that
  the approach works, not how it performs across the whole market.
- **Recall is too optimistic.** A difference counts as "missed" only if the
  expert noticed it while reviewing the tool's findings; the documents were not
  read in full independently beforehand. The expert also gave the relevance
  ratings after seeing the tool's ratings, and Claude pre-filled the duplicates.
  The 98.4 % is an upper bound. **Next step:** for a third public product, the
  expert reads one or two sections (for example 4.3 and 4.4) in full before
  looking at the tool's result, and recall is measured against that blind list.
- **Run-to-run variation is not yet measured.** The same input can give slightly
  different findings and ratings. **Next step:** run Kesimpta three more times
  and report the range of precision, recall and relevance agreement.
- **Relevance is the hardest part.** Most disagreements are ratings that are one
  level too low, for example differences in adverse reaction frequencies. The
  expert's reasons are now written down as rules for the next version.
- **Not for clinical decisions.** The tool supports a human reviewer. The
  official, current label texts are always authoritative.

## Run it yourself

Requirements: Python 3.13 and an Anthropic API key.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
cp .env.example .env   # then add your key after SMPC_API_KEY=
```

1. Download both PDFs for a product (links in [data/sources.json](data/sources.json))
   into `data/raw/`, named as listed there.
2. Run the four steps:

```bash
python -m smpc_compare.cli kesimpta          # PDF to text
python -m smpc_compare.pilot kesimpta        # compare all sections
python -m smpc_compare.make_report kesimpta  # HTML report, add "en" for English
python -m smpc_compare.evaluate kesimpta     # scores against the gold standard
```

Run the tests with `pytest`.

## Sources and data

- SmPC texts: European Medicines Agency (EMA), EPAR product information.
- Fachinformation texts: Swissmedic / AIPS (Refdata).
- The source PDFs are not part of this repository. The gold standards contain
  short quotes from the SmPC (source: EMA). Quotes from the Swiss
  Fachinformation are left out, here and on the website, because Refdata's terms
  require consent to republish them.
- Only public documents are used.

## About

Built by Dr. Nikolaus Schaefer as a learning project in Python and applied AI, with Claude as
coding partner.

## License

Code: [MIT](LICENSE). The label texts belong to their publishers (EMA, Swissmedic / Refdata
and the marketing authorisation holders) and are not covered by this license.
