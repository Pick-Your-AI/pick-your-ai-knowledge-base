# Pick Your AI — Discord team access flow

Download: [PDF](Pick-Your-AI-Discord-Team-Access-Flow.pdf) · [Word](Pick-Your-AI-Discord-Team-Access-Flow.docx) · [web page](Pick-Your-AI-Discord-Team-Access-Flow.html) (download and open in a browser)

How to join Pick Your AI, get onto a team, take on more, and step back, all through our Discord bot.

## Illustrated walkthrough

The [detailed walkthrough](team-access-flow.html) covers joining the organization, requesting repository access through a team, following multiple channels, and how approvals work. Open the HTML file on GitHub, choose **Download raw file**, then open the downloaded page in your browser.

During the command rename, Discord may still show `/leave`. It opens the same picker as `/leave-team`.

## The whole journey

Anyone in the organization can follow a team's channel right away. Contributing takes two approvals: an owner lets you into our GitHub organization, then the team votes you in. Every approval or decline needs a written reason.

```mermaid
%% alt: Flowchart from joining Discord, through owner approval and the GitHub invitation, to following a team, or asking to join and being voted in
flowchart TD
  A["Join our Discord"] --> B["Run /join-org"]
  B --> C{{"Owner approves?"}}
  C -- No --> X["You get a DM<br/>with the reason"]
  C -- Yes --> D["Accept the<br/>GitHub invitation"]
  D --> E["Open #35;opt-in-channels"]
  E -- Follow --> F["Read and chat<br/>right away"]
  E -- Ask to join --> G{{"Team votes yes?"}}
  G -- Yes --> H["You're a contributor"]
  G -- No --> X
  H -- Volunteer --> I{{"Each level above<br/>approves?"}}
  I -- Yes --> J["You're a maintainer<br/>or lead"]
  I -- No --> X
```

## Four levels

| Level | What you do | How you get there |
|----|----|----|
| Follower | Read and chat in a team's channel | Pick it yourself |
| Contributor | Work on issues and pull requests | The team votes |
| Maintainer | Review and merge pull requests, triage issues | Each level above approves |
| Lead | Set the team's direction and roadmap | Each level above approves |

Following never changes anything on GitHub, and you don't need to follow a team before asking to join it.

Sub-teams aren't in **Follow a channel**. Following or belonging to a team lets you see its channel. After the bridge's sub-team update is deployed, that includes its public [sub-team threads](#sub-team-threads).
## Restricted projects

The four levels apply to teams on the `#opt-in-channels` board. The bot keeps restricted projects off that board and out of public team listings and profiles. You can't follow their channels, ask to join or volunteer through the bot. If you need access or want to give it up, contact an organization owner privately. An owner must approve direct membership for each project separately.

Only owners can use `/restricted` in `#owners-desk`. Copy the project slug from `/restricted list`. Use `members` to review membership, `audit` to check permissions and `history` to review recent changes.

To `grant` or `revoke` direct membership, enter the slug, choose a linked member and give a reason in 10–500 characters. Check the private preview and confirm within ten minutes. Another team may still grant access after removal.

## Joining the organization

1. Run `/join-org` in our Discord and select **Sign in with GitHub**.
2. In the browser, check that both accounts are yours, then enter the code from Discord. Never enter a code someone else sent you.
3. Back in Discord, select **Continue**. Your request goes to the organization owners.
4. If an owner approves, accept the [GitHub invitation](https://github.com/orgs/Pick-Your-AI/invitation) within seven days.

Your Discord roles arrive by themselves after that. Already in the organization? The same command links your accounts. If you're declined, you can ask again after 24 hours.

## Joining a team

In `#opt-in-channels`, choose **Ask to join a team**. The new contributor voting rule takes effect when the bridge quorum update is deployed. Three distinct eligible reviewers must vote at the same level.

- **Approved:** after quorum, when more than half of the eligible roster votes yes.
- **Declined:** after quorum, when a yes majority is no longer possible.
- **No decision in three days:** the next level starts a fresh ballot.
- **Fewer than three eligible reviewers:** skip that level and follow its reporting line. Earlier votes stay in the history.

Owners vote only at the final level. With fewer than three owner votes, the request stays open. You get a DM with the result and the reasons, but not who voted which way.

Some teams have sub-teams, named like **Android - UI/UX**. The sub-team steps take effect when the bridge's sub-team update is deployed.

- **Picking a team with sub-teams:** a second picker lets you ask for one of its sub-teams. It's optional: submit the team on its own to skip it.
- **Already on the team:** pick it again in **Ask to join a team** to ask for one of its sub-teams that you aren't on yet.
- **Who decides:** a sub-team request goes to the same voters as its parent team, the parent team's leads and maintainers, with the same quorum, reporting-line fallbacks and owners review.
- **Approval** adds you to the sub-team on GitHub and syncs its Discord role.

## Sub-team threads

Teams in Research, Mobile Apps, Websites and Education have GitHub sub-teams. Each sub-team gets a public thread in its parent team's channel, named after the part after " - ". For example, **Android - UI/UX** gets a **UI/UX** thread in `#android`. Education's sub-teams have their threads in `#education`. Like the sub-team picker, the threads arrive when the bridge's sub-team update is deployed.

- Each parent channel with sub-teams has one pinned **Sub-team threads** message, which the bot keeps up to date.
- Threads archive after seven days without activity. The bot unarchives them on its next sync, so they stay visible.
- When a sub-team is deleted, the bot archives and locks its thread. The messages stay.

The `Maintainers - <Team>` teams aren't sub-teams and don't change. Sub-teams aren't tracked separately for activity, `@pickyour.ai` mailboxes or team page profiles.

## Volunteering to maintain or lead

Choose **Volunteer to maintain or lead** and say why you'd be a good fit. Your request moves up one level at a time, with the owners last. For example:

| Role | Who approves, in order |
|----|----|
| Android maintainer | Android leads, Mobile Apps leads, owners |
| Android lead | Mobile Apps leads, owners |
| Mobile Apps lead | Owners |

- A decline at any level ends the request.
- A level with no leads is skipped.
- After three days without a decision, the request goes straight to the owners.
- One owner can settle it at any level.

## Leaving or stepping down

Run `/leave-team`, pick a role, team or channel, and confirm. It takes effect right away.

Stepping down moves you one level: lead to maintainer, or maintainer to contributor. The bot then asks the team for volunteers, without saying who left.

Once the sub-team update is deployed, `/leave-team` also lists each sub-team you're on.

- Once the sub-team update is deployed, leaving a sub-team ends only that membership on GitHub and in Discord. Any existing parent-team membership stays.
- Once the sub-team update is deployed, leaving a parent team also removes you from its sub-teams.

## If you go quiet

Activity on our GitHub or in our Discord keeps you active. Discord activity means posting a message or using a voice channel. The bot records who and when, never what was said.

```mermaid
%% alt: Flowchart of inactivity: check-in at 30 days, down one level at 60, down another at 90, and an owner decides on removal at 120
flowchart TD
  A["30 days quiet<br/>Friendly check-in"] --> B["60 days<br/>Down one level"]
  B --> C["90 days<br/>Down another level"]
  C --> D{{"120 days<br/>Owner approves removal?"}}
  D -- Yes --> E["Removed from<br/>the organization"]
  D -- No --> F["You stay"]
```

- You get a warning seven days before each change. Select **I'm still here** to reset the clock.
- Coming back doesn't restore a level you lost. Ask to join or volunteer again.
- Owners are exempt, and they can exempt others.

## Messages from the bot

The bot guides you one step at a time, with a DM when you reach each one. Use `/tips off` to stop the tips. Inactivity warnings still come.

| Command | What it does |
|----|----|
| `/join-org` | Join the organization or link your accounts |
| `/leave-team` | Step down, leave a team or unfollow |
| `/meetings` | See the next meeting and set your reminders |
| `/profile edit` | Fill in your profile for our team page |
| `/tips off` | Stop the tips; `/tips on` brings them back |

## Your @pickyour.ai mailbox

Members of eligible teams can ask for a mailbox with `/mail-request`. The team's leads and maintainers vote first, then an owner approves.

| Command | What it does |
|----|----|
| `/mail-request` | Ask for a mailbox |
| `/mail-forward` | Send a copy of your mail to another address |
| `/mail-reset` | Get a temporary password, once a day |
| `/mail-recovery` | Set a recovery address |
| `/mail-address show` | Check which mailbox is yours |
| `/mail-name` | Ask to change your display name |

Leaving the organization turns the mailbox off.

## What stays private

Votes, reasons and requests stay in Discord and the bot's private storage, never in a public repository. See the [bot's privacy policy](https://pickyour.ai/legal#discord-bot-privacy).

*The restricted project instructions apply once the bridge update goes live. The rest of this guide reflects the bot documentation from December 14, 2026. The sub-team sections describe the bridge's sub-team update as of December 16, 2026, before it was deployed.*
