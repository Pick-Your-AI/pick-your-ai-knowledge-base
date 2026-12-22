# Rebuilding the documents

`build.py` turns each original listed in `manifest.py` into Markdown, a web page, a PDF and a Word file. It needs Python 3, [pandoc](https://pandoc.org) 3.8 or later, and Chromium.

1. Clone the source repositories side by side into one folder.
2. From the Knowledge-Base folder, run `python3 documents/build/build.py <that folder>`.

Add a document by adding a line to `manifest.py`. Don't edit the copies by hand: change the original, then rebuild.

Nothing rebuilds the copies automatically, and no check compares them with their originals. When an original changes, its copy goes out of date until someone reruns `build.py` and commits the result. Each copy names the version it came from.

The files in `brand/` come unchanged from [brand kit](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit) v1.0.1.

## What the build leaves out

The copies are public, so `build.py` removes three kinds of detail from every document as it builds: public server addresses (documentation ranges such as `192.0.2.x` stay), hosting account names (shown as `[hosting account]`, with `/home/<account>` paths shortened to `~`), and SSH host key fingerprints. The originals are not changed. Check the output after adding a document that describes servers or hosting.

## Originals kept here

Most originals live in their own repositories. A document with no other home keeps its original in `documents/sources/`, and its copy links back to that file: today only the user onboarding guide (`documents/sources/user-onboarding.md`).
