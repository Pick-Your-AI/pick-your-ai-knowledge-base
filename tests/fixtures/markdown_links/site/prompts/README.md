# Prompt Index

- [Triage Prompt](triage.md)
- [Root Overview](../README.md)
- [Guide Legacy Anchor](../docs/guide.md#legacy-name)
- [Guide Heading Override](../docs/guide.md#heading-override)
- [Third Repeated Heading](../docs/guide.md#repeated-heading-2)

```markdown
[Broken inside fence](does-not-exist.md)
![Missing fenced image](assets/missing.svg)
```

    [Broken inside indented block](also-missing.md)

Inline code `[ignored](nope.md)` and multiline inline code ``[still
ignored](still-missing.md)`` must not fail.

<!-- [ignored html comment](comment-missing.md) -->

```sh
python3 scripts/helper.py --check
python3 scripts/<placeholder>.py
python3 $SCRIPT_PATH
```

Other tools: `other_repo_tool.py`, `shared.py`, `pick-your-ai-research/scripts/validate_research.py`.
