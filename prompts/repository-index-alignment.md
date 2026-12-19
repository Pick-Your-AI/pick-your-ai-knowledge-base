# Repository index alignment

Make it possible for a contributor starting at the README to answer three questions. Where is this repository's vocabulary defined? Which files govern its work? Where is upcoming work tracked?

```yaml
REPOSITORY: "Pick-Your-AI/pick-your-ai-schema" # Replace with the target.
MODE: audit                                  # audit (default) or edit-index
```

## Find the index

Read the target's default-branch README, contributor guidance and any index issue linked from its knowledge-base vocabulary hand-back. Follow the README's navigation and compare it with `local_docs.index` in the hand-back. A renamed repository can retain its original hand-back filename. Identify the repository-wide index and any narrower indexes, such as a catalog or a set of research prompts. If several documents claim to be the main index, use the repository's guidance to resolve the conflict or record the specific decision its lead needs to make.

## Check coverage and accuracy

If there is no accessible hand-back, continue with the target's README, index and repository tree. Mark the hand-back comparison unverified and route any proposed follow-up through the repository's designated channel.

1. Read the index and follow each entry. Resolve relative links from the document that contains them. Check path case, fragments and external destinations. Verify that the destination actually answers the question its description promises. Report inaccessible destinations as unverified.
2. Work in the other direction. Inspect the repository tree, current guidance and relevant consumers for authoritative sources the index misses. Look for the local glossary and roadmap, then sources that define this repository's work, such as schemas, data contracts, decision records or maintained guides. Include a source when you can say what question it answers. In a planning repository, distinguish an issue proposing a future artifact from a file contributors can use today.
3. Compare the entries with the hand-back's structured `index` list. Identify broken or moved paths, duplicate destinations, descriptions that overstate a source's authority, and missing entry points. Where a source is generated, link contributors to the maintained input for edits and identify the generated view when it serves readers. Preserve intentional historical links and keep restricted material within its authorized audience.

## Deliver and verify

In `audit` mode, return the findings and proposed corrections. In `edit-index` mode, follow the target repository's contribution workflow to update the existing index. If it is missing, create it at the declared path or follow the repository's convention. Where neither exists, use the template's `INDEX.md` default. Add or repair the README link where needed. Give each entry a descriptive link and a short statement of what contributors can find there. Link to narrower indexes where they already maintain the detailed inventory.

Prepare any corresponding hand-back corrections for the lead. Record the repository-relative index path under `local_docs.index` and propose source entries with `path` and `what`, following the [hand-back template](../vocab/_template.yaml) and [dictionary guide](../dictionary/README.md). Index cleanup alone does not establish readiness of the full hand-back.

Walk the route again from the README through the index to the glossary, roadmap and each listed source that exists. Run applicable documentation checks after edits. Return the index path and revision checked, the sources inspected, and one row per finding with the current entry, evidence, and proposed or applied correction. List missing artifacts, unresolved ownership questions and unverified links separately so the lead knows what still needs attention.
