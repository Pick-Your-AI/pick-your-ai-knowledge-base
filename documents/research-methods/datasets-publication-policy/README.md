# Datasets publication policy

Download: [PDF](Pick-Your-AI-Datasets-Publication-Policy.pdf) · [Word](Pick-Your-AI-Datasets-Publication-Policy.docx) · [web page](Pick-Your-AI-Datasets-Publication-Policy.html) (download and open in a browser)

*From pick-your-ai-datasets. Original title: Publication policy*

A record moves through these states: `candidate` → `withheld` or `eligible` → `published`. A record can become `withdrawn` from any state.

## Gates for `eligible` and `published`

All of the following are enforced by `scripts/validate_catalog.py`:

1. Every version has a version label. Unversioned references are ambiguous and cannot be published.
2. Rights status is **Permitted for Metadata Use** or **Conditional**, and access classification has been assessed.
3. A reviewed `metadata_display` permission is allowed or conditional, and every recorded permission has been reviewed.
4. Accepted **rights**, **editorial** and **evidence** reviews exist, each by someone other than the proposer. Identities are compared without surrounding whitespace, an optional leading `@`, or case differences. Blank and known automation reviewers and future review dates are rejected. For each role, only its latest dated events determine acceptance; a change request or conflict on that date blocks publication until a later valid acceptance. Review history is retained.
5. All publisher, license, permission, relationship and withdrawal references resolve to recorded sources.
6. The contact heuristic checks every string, including HTTPS-prefixed text and URL components, and reports field locations without echoing detected contact values. This heuristic can miss personal data and can flag non-personal strings; passing it does not prove personal-data absence. Privacy/editorial review remains required.

These offline identity checks do not authenticate a person, establish reviewer authority or prove that an approval actually occurred. Required independent human review still applies.

`python3 scripts/validate_catalog.py --publication` rejects every proposal that is not eligible or published. Withheld records can never be released.

## Withdrawals

A withdrawal cites an authoritative notice and is dated. A withdrawn record keeps a tombstone (see `docs/MAINTENANCE.md`) and cannot be republished without a new review.

## What is never published

Dataset contents, samples, hidden test items, answer keys, red-team prompts, personal data, or anything whose display permission is unknown.

## Consumers

Consumers receive only `eligible` or `published` records, together with their display constraints (DATA-10.05). Non-comparable benchmark results must be labeled and never ranked together (DATA-08.03).

---

Copy of [docs/PUBLICATION_POLICY.md](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md) in `pick-your-ai-datasets`, version `0bdc680`. The original is the official version.
