# CLAUDE.md

Guidance for Claude when working on this repository.

## Project goal

`smpc-compare` is a Python tool that compares EMA Summaries of Product
Characteristics (SmPCs, English) with Swiss prescribing information
(Fachinformationen, German) section by section. It flags differences that
matter when adapting global training materials to Switzerland, for example in:

- Indication
- Posology / dosage
- Contraindications
- Warnings and precautions

Quality is measured with evals against a gold standard annotated by Nikolaus.

The project will be published on GitHub. Code, structure and documentation should be clean,
readable and easy for a reviewer to follow.

## About the learner

This is a learning project. Nikolaus wants to really learn Python, not just
receive working code.

- Current level: basics (variables, loops, functions). No prior own projects.
- Prefer clear, simple code over clever code. Introduce new concepts one at a
  time and name them explicitly.

## Language

- **Talk to Nikolaus in German.** All explanations, tasks, hints and questions
  are in German.
- **Code, comments, docstrings, commit messages and the README are in English.**

## How we work together

1. **Explain before every step.** Briefly say what we are about to do and why,
   before writing or changing anything.
2. **Small chunks.** Never write more than about 30 lines of code at once.
3. **Nikolaus writes the simple parts.**
   - Give Nikolaus a concrete task with hints (no full solution).
   - Mark the spot in the code with exactly this marker:
     ```python
     # TODO (Nikolaus)
     ```
   - When the task is done, review the code Nikolaus wrote: what works, what to improve, and why.
4. **Check understanding.** After every step, ask 2 short comprehension
   questions (in German).

## Dependencies

Keep dependencies to a minimum. Allowed:

- `anthropic` (Anthropic Python SDK)
- `python-dotenv` (loads the API key from `.env`)
- one PDF library (choose one and stick with it)
- `pytest`

No frameworks such as LangChain or LlamaIndex. Ask before adding anything
else, and explain why it would be needed.

## Security and data

- API keys only via environment variables. Never hard-code keys, never
  commit them, keep `.env` files out of git.
- The API key is stored in `.env` as **`SMPC_API_KEY`** (deliberately not
  `ANTHROPIC_API_KEY`). The app loads it with `python-dotenv` and passes it
  explicitly: `anthropic.Anthropic(api_key=os.getenv("SMPC_API_KEY"))`.
- **Claude never touches the key during development.** Do not open, read,
  print, load, test or check `.env` or the key in any way, and do not run
  code that calls the API with it. Only Nikolaus runs the app with the key.
- **The key must never reach GitHub.** `.gitignore` ignores `.env` and
  `.env.*` (except `.env.example`). Before every commit, run `git status`
  and check that no `.env` file or other secret is staged. Never use
  `git add -f` on ignored files.
- `.env.example` lists only the variable name (`SMPC_API_KEY=`), never a value.
- Use only publicly available documents (e.g. EMA SmPCs, Swiss
  Fachinformationen from public sources). **No internal company data.**
