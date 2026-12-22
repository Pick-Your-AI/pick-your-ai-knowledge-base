# Pick Your AI — Discord #ideas planning flow

How members turn an idea in `#ideas` into a reviewed `plan.md` using the `#ideas` planner bot, and how blind `/api-key` sponsorship lets members sponsor a session without sharing keys.

## The whole journey

1. Run `/grill` in `#ideas` to start a planning thread.
2. Choose **Solo** or **Collaborative**.
3. Answer the bot's frontier questions, using **Research Web** when you need outside facts.
4. Review the generated `plan.md` and GitHub tree preview.
5. Request **Lead**, **Maintainer**, or **Owner** approval before implementation starts.

```mermaid
%% alt: Flowchart from running /grill in #ideas, choosing Solo or Collaborative, answering frontier questions and optional Research Web, reviewing plan.md and the GitHub tree preview, to Lead/Maintainer/Owner approval
flowchart TD
  A["Run /grill in #ideas"] --> B{{"Solo or Collaborative?"}}
  B -- Solo --> C["Private-style thread<br/>only you + bot (+ mods)"]
  B -- Collaborative --> D["Open thread<br/>other members can join"]
  C --> E["Answer frontier questions<br/>optional Research Web"]
  D --> E
  E --> F["Review plan.md &<br/>GitHub tree preview"]
  F --> G{{"Lead / Maintainer / Owner<br/>approves?"}}
  G -- Yes --> H["Ready for implementation"]
  G -- Changes needed --> E
```

## Starting a session with `/grill`

In `#ideas`, run `/grill` and describe what you want to build or change. The `#ideas` planner bot opens a dedicated thread and walks you through structured planning questions one frontier at a time.

### Solo vs. Collaborative threads

| Mode | Who can participate | When to use it |
|----|----|----|
| **Solo** | You and the `#ideas` planner bot | Exploring an early idea or working through your own answers without interruption |
| **Collaborative** | Any member who joins the thread | Brainstorming a shared feature or gathering input from a team |

> **Moderator visibility note:** Discord servers with `MANAGE_THREADS` allow moderators to view Solo threads for safety and moderation. Do not treat a Solo thread as end-to-end encrypted or hidden from server moderators.

### Frontier questions and `Research Web`

- Answer each round of questions directly in the thread.
- Select **Research Web** when a question depends on external documentation, libraries, or current facts so the bot can check public sources before continuing.
- Once open questions are settled, the bot produces `plan.md` alongside a **GitHub tree preview** showing which repository files the plan expects to touch.
- Review both carefully, then request approval from a **Lead**, **Maintainer**, or **Owner** before moving to implementation.

## Blind `/api-key` sponsorship

If you do not have your own API key configured, another member can sponsor a single planning session without ever revealing their key to you—and without you ever touching their credentials.

| Command / action | What it does |
|----|----|
| `/api-key` | Choose from 24 supported AI hosts, manage your own key, or request a blind sponsor |
| **Request blind sponsor** | Sends a DM request for a single-session sponsorship; the sponsor's key is never shown to you |
| **Revoke** | Stops an active sponsorship at any time |
| **Clear** | Removes your stored key configuration |

- **Single-session scope:** A blind sponsor covers one planning session only.
- **No key sharing:** Neither party sees the other's raw API key in Discord.
- **Full control:** Sponsors can revoke at any time, and members can clear their keys with `/api-key`.

## Privacy and safety boundaries

- **What leaves Discord:** Your `#ideas` prompt, thread replies, and planning context are sent to the configured AI provider (and to web search when you select **Research Web**) to generate `plan.md`.
- **Never paste secrets:** Do not paste API keys, tokens, passwords, private repository URLs, or personal data into `#ideas` or planning threads. Use `/api-key` for provider credentials.
- **Solo thread visibility:** Server moderators with `MANAGE_THREADS` permission can still see Solo threads.
