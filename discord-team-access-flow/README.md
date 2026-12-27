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
  H -- Volunteer --> I{{"Owners approve?<br/>(maintainers: leads first)"}}
  I -- Yes --> J["You're a maintainer<br/>or lead"]
  I -- No --> X
```

## Four levels

| Level | What you do | How you get there |
|----|----|----|
| Follower | Read and chat in a team's channel | Pick it yourself |
| Contributor | Work on issues and pull requests | The team votes |
| Maintainer | Review and merge pull requests, triage issues | The relevant leads approve, then the owners |
| Lead | Set the team's direction and roadmap | The owners approve |

Following never changes anything on GitHub, and you don't need to follow a team before asking to join it.

## Restricted projects

The four levels apply to teams on the `#opt-in-channels` board. The bot keeps restricted projects off that board and out of public team listings and profiles. You can't follow their channels, ask to join or volunteer through the bot. If you need access or want to give it up, contact an organization owner privately. An owner must approve direct membership for each project separately.

Only owners can use `/restricted` in `#owners-desk`. Copy the project slug from `/restricted list`. Use `members` to review membership, `audit` to check permissions and `history` to review recent changes.

To `grant` or `revoke` direct membership, enter the slug, choose a linked member and give a reason in 10–500 characters. Check the private preview and confirm within ten minutes. Another team may still grant access after removal.

## Joining the organization

1. Run `/join-org` in our Discord and select **Sign in with GitHub**.
2. In the browser, check that both accounts are yours, then enter the code from Discord. Never enter a code someone else sent you.
3. Back in Discord, select **Continue**. Your request goes to the organization owners.
4. If an owner approves, accept the [GitHub invitation](https://github.com/orgs/Pick-Your-AI/invitation) within seven days.

Your Discord roles appear after the next sync. Already in the organization? The same command links your accounts. If you chose the wrong account or an owner declined your request, see the [FAQ](#frequently-asked-questions).

## Joining a team

In `#opt-in-channels`, choose **Ask to join a team**. The new contributor voting rule takes effect when the bridge quorum update is deployed. Three distinct eligible reviewers must vote at the same level.

- **Approved:** after quorum, when more than half of the eligible roster votes yes.
- **Declined:** after quorum, when a yes majority is no longer possible.
- **No decision in three days:** the next level starts a fresh ballot.
- **Fewer than three eligible reviewers:** skip that level and follow its reporting line. Earlier votes stay in the history.

Owners vote only at the final level. At the final level, one eligible owner can decide alone. With two eligible owners, both must approve and one decline closes the request. With zero eligible owners, new requests are refused and an existing request at that level closes after three days. You get a DM with the result and the reasons, but not who voted which way.

## Volunteering to maintain or lead

Choose **Volunteer to maintain or lead** and say why you'd be a good fit. Your request moves up one level at a time, with the owners last. For example:

| Role | Who approves, in order |
|----|----|
| Android maintainer | Relevant leads (Android leads), then owners |
| Android lead | Owners |
| Mobile Apps lead | Owners |

- A decline at any level ends the request.
- A level with no leads is skipped.
- After three days without a decision, the request goes straight to the owners.
- At the final level, one eligible owner decides alone; with two eligible owners, both must approve and one decline closes the request; with no eligible owners, new requests are refused and an open request closes after three days.

## Leaving or stepping down

Run `/leave-team`, pick a role, team or channel, and confirm. It takes effect right away.

Stepping down moves you one level: lead to maintainer, or maintainer to contributor. The bot then asks the team for volunteers, without saying who left.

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

Members of eligible teams can ask for a mailbox with `/mail-request`. Usually the team's leads and maintainers vote first, each with a reason, and then an owner approves. The request goes straight to an owner when the team has no eligible reviewers, or when the team has not decided within three days.

| Command | What it does |
|----|----|
| `/mail-request` | Ask for a mailbox |
| `/mail-forward` | Send a copy of your mail to another address |
| `/mail-reset` | Get a temporary password, once a day |
| `/mail-recovery` | Set a recovery address |
| `/mail-address show` | Check which mailbox is yours |
| `/mail-name` | Ask to change your display name |

Leaving the organization turns the mailbox off.

## Frequently asked questions

### My sign-in link expired. What should I do?

Run `/join-org` again. Use the newest link and code within 10 minutes, then select **Continue** in Discord.

### I used the wrong GitHub account. How do I switch?

If you haven't selected **Continue**, restart `/join-org`. If your request is awaiting review, ask an owner privately to decline it. When you retry, open the link in a private window and check both usernames before entering the code.

### Can an owner let me retry early after a decline?

Once the bot is updated, an owner can grant **one early retry** when declining your request or later. Otherwise, wait **24 hours after the decline**, even if you switch GitHub accounts. Run `/join-org` to sign in again and request a new decision.

### What if an owner already approved the wrong GitHub account?

Don't accept a pending invitation. Ask an owner privately to cancel it, or review your access if you've already accepted membership. Canceled invites can block a switch for up to seven days. Leaving won't unlink your accounts. After the update, owners can use **Reset GitHub link**. Wait for confirmation before retrying with a fresh `/join-org` sign-in. Team access and mailboxes don't transfer automatically.

### An owner approved me. Why can't I see `#opt-in-channels`?

[Accept the invitation](https://github.com/orgs/Pick-Your-AI/invitation) within seven days using the GitHub account you verified. The bot then syncs your roles.

### I can chat in a team's channel. How do I get repository access?

Following a channel lets you read and chat in Discord. In `#opt-in-channels`, choose **Ask to join a team**. Once you're approved, you get the team's GitHub permissions.

### Can I ask to join more than one team?

Yes. Reopen **Ask to join a team** and pick another team. Each team reviews its own request.

### How do I unfollow one channel?

In `#opt-in-channels`, open **Follow a channel** and select that channel again. Your other follows stay active.

## What stays private

Votes, reasons and requests stay in Discord and the bot's private storage, never in a public repository. See the [bot's privacy policy](https://pickyour.ai/legal#discord-bot-privacy).

*The restricted project instructions apply once the bridge update goes live. The rest of this guide reflects the bot documentation from December 14, 2026.*
