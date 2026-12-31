# Change log

What changed in each Tether update, newest first. Tether shows the entries your copy doesn't have yet in the
update box, and the whole list in Settings › Updates › Change log.

Each update adds one entry at the top: `## YYYY-MM-DD · Title`, then a short line per change.

## 2026-12-30 · Much less graphics work while Claude works

- While a chat was working, macOS redrew Tether's whole window and its shadow on every screen refresh, up to 120 times a second. Now only the parts that move are redrawn. The window looks the same.
- The working character, dots and shimmer move 20 times a second, and hold still while another window covers Tether.
- The Dock icon's glow uses about a quarter of the processor time it did.

## 2026-12-30 · Answer buttons only show real answers

- When Claude explained Tether's answer buttons in a reply, part of the reply could vanish and turn into one long button. Now only the last line can become buttons, and the rest of the reply stays readable.

## 2026-12-30 · Bypass chats don't get stuck on approvals

- Claude Code still asks about a few commands in Bypass, and a chat left on its own used to wait on them forever. Now, if you don't answer within 2 minutes, Tether says no and Claude carries on without that part. Change the time, or pick Wait for me, in Settings › Sessions › Approvals in Bypass chats. Claude's questions and plans still wait for you.
- When Claude Code asks only because a command is unclear, Tether says no right away and Claude rewrites it. A line in the chat says so.
- "Always allow here" no longer covers a command Claude Code flags as a dangerous delete, in any mode. Those ask every time.

## 2026-12-28 · Pay for a chat with API credits
- If your plan comes with monthly API credits, add the account's key in Settings › API credits. It stays in your Mac's keychain.
- The model menu then has a Pay with row for each chat: your plan or API credits. The sidebar shows about how much you've spent.
- When you hit a plan limit, a line above the message box offers the credits. When the limit resets or the credits run out, it offers the way back. Nothing switches until you click.

## 2026-12-28 · Plan limits keep up during long replies
- The 5-hour and weekly limits now move while Claude is working. The numbers come with Claude's replies, so Tether asks for them far less often.

## 2026-12-28 · Its own outputs folder
- New folders, exported tables and lifted tables go to ~/Personal Claude Outputs when it exists, and projects in it show on the start screen.

## 2026-12-28 · No false "in use" warning
- Sending within two minutes of the last reply no longer says the session is in use in Tether Personal. It still warns for VS Code and the terminal.

## 2026-12-28 · Context readings work again
- The plan limits display broke the context meter and opening saved chats, and showed "Couldn't show an event: 'Limits' object is not callable". Fixed.

## 2026-12-28 · Off-limits folders
- You can list GitHub owners and folders this Tether stays out of. They leave the start screen and search, and chats don't start in them.

## 2026-12-26 · Plan limits in the sidebar
- The bottom of the sidebar shows how much of your 5-hour and weekly limits is used and when each resets. Click it for the time left and any limit for one model.
- A dot appears when a limit is 80% used or used up. Checking sends Claude no message, and the area stays hidden until you're signed in with a subscription.

## 2026-12-26 · Its own GitHub account
- Chats can commit, push and open pull requests as a GitHub account you choose for this app, while the rest of the Mac keeps its own.

## 2026-12-26 · Tether Personal
- Tether as a second app for your own Claude subscription. It runs beside another Tether and has its own sign-in, chats, notes, settings and icon.
- Work keys and gateway addresses are cleared before Claude starts, including for chats started from your home folder.
- System-wide shortcuts start off.
- Updates come from the personal branch of jfroy525/tether.

## 2026-11-19 · Other models survive an incomplete gateway list
- When the gateway's model list came back without a provider, every model from that provider left the menu for a day. A model that was working and drops out of the list is now asked directly and stays while it answers, and Tether reads the list again in an hour.

## 2026-11-18 · Switching models no longer cuts off a reply
- Changing the model or effort while Claude is replying used to stop the reply. The switch now waits and applies from your next message; the chat says so.

## 2026-11-18 · Instructions for one chat
- A new page button in the message box opens a card where you write instructions for this chat only, such as "Review only, don't change files". Set them before the first message or change them any time; a dot on the button shows the chat has them.
- The chat keeps a line for each change, with View to open them again. Changes apply from your next message.
- A fresh start carries the chat's instructions over word for word.

## 2026-11-18 · Panes redraw after a resize
- A chat that isn't working could show a blank area, with its text sitting too high, after its pane or the window changed size. Tether now draws the pane again once the size settles, and you stay at the same place in the chat.

## 2026-11-17 · Copy button in the file preview
- The preview that pops out beside a file path has a Copy button. It puts the file's text on the clipboard, in Page or Code view; on a file longer than 3,000 lines it copies the first 3,000 and says so.

## 2026-11-17 · New highlights page
- The highlights page (linked from the README) is redesigned: cost savings first, then each main feature with a small example you can click, including the Desk, split view and other models through a gateway.

## 2026-11-17 · Narrow message box stays tidy
- In a narrow message box the model button no longer runs over Send. It drops the effort first, then the mode, and keeps the model name; a red dot shows when the mode is Bypass.
- Under 400 px the Fast button and your favorite tools are hidden.

## 2026-11-17 · Desk dots explained
- Hovering an editor's name on the Desk says when it has unsaved changes, which is what the dot beside the name means.

## 2026-11-17 · Desk: move pictures, manage files, reorder tabs
- Folio: click a picture to select it, drag it anywhere on the page, drag a corner to resize it, or nudge it with the arrow keys. ⌘Z takes the move back, and Word files keep the position.
- Slate, Ledger and Folio: the folder button beside the file name (⇧⌘O) opens Files, with recent files and the folders you've picked files in. Open, rename, copy, move, show in Finder or move a file to the Trash from there.
- Drag a tab in the side panel sideways to change the order of the tabs. The Desk's four editors reorder the same way.

## 2026-11-17 · The Desk: Slate, Ledger, Folio and Tack
- A new Desk tab in the side panel, also in the toolbox, with four small editors. Slate is for text and code, Ledger for spreadsheets, Folio for documents, Tack for sticky notes.
- Ledger opens and saves Excel files (.xlsx) and exports CSV. Folio opens and saves Word files (.docx) and exports a web page, Markdown or plain text.
- Ask Claude in each editor puts the file and your selection in your message. Claude can read and change what's open there, and you watch it happen. Chats started before this update need a fresh start to get the tool.
- Unsaved work is kept across a restart of Tether, and a file that changes on disk reloads.

## 2026-11-17 · Newest models first
- In the model menu, each company's models are listed with the highest version first, and the larger model first when versions match.

## 2026-11-17 · Newest models only
- Settings › Sessions › Newest models only (off to start) shortens the model menu for other companies to the newest version of each kind of model: GPT 5.4 Mini hides GPT 5 Mini, and dated copies of a model go.
- "Show all" under a company brings the rest back. The model a chat is using, and models you added yourself, always show.

## 2026-11-17 · Chats keep their place when resized
- Resizing a split pane or the window no longer leaves a chat above its newest messages: a chat at the bottom stays at the bottom.
- A chat you've scrolled up in keeps the message at the top of the view where it was.

## 2026-11-17 · Drag a pane to swap chats
- In split view, drag a pane's name bar onto another pane and the two chats swap places. A click on the name still opens the menu, and dragging a chat from the sidebar onto a pane works as before.

## 2026-11-17 · Split dot in your accent color
- The dot where the pane lines meet uses the accent color from Settings › Appearance.

## 2026-11-17 · Quieter lines in split view
- The short handle marks on the lines between panes are gone. A line lights up along its length when you hover or drag it.

## 2026-11-17 · Long chats stay quick
- A long chat keeps only its newest 150 or so blocks laid out. Older ones come back as you scroll up, and a "Show earlier messages" line sits at the top as a fallback.
- Splitting, dragging pane lines and resizing the window with long chats are about twice as fast.
- Clicking an agent or a job that points to an older message brings it back first.

## 2026-11-17 · Motion timer in the log
- Split changes, pane drags, window resizes and the mini window switch each write one `[motion]` line to Tether.log with how long the change took and how smooth the frames were. Nothing changes on screen.

## 2026-11-17 · Resize split panes both ways at once
- In Four in a grid and One large with two stacked, drag the dot where the lines meet to change widths and heights together. Double-click it to reset.

## 2026-11-17 · Waiting on you: click the top to open Tether
- A click on the panel's top line brings Tether forward on the first chat that's waiting. A click on a chat's name line opens that chat.
- The fold button is a minimize line now, not an up arrow.

## 2026-11-17 · Split animations show, and resizing panes is faster
- With long chats, the split animations were mostly over before the first frame was drawn. They now start once that frame is on screen.
- Dragging the line between panes does one layout per frame, about three times faster with long chats.
- A split change lays the chats out once, not twice.

## 2026-11-17 · Restart icon shows what changed
- Hover the restart icon (shown when Tether's files changed on this Mac) for what the restart will load: the change log entries added since Tether started, or the names of edited files when there is no entry yet.

## 2026-11-17 · Split menu fits, and any layout with two chats
- The Split menu grows to fit its longest row, so its wording stays inside the box at larger text sizes.
- You can pick a three or four pane layout with fewer chats open. The spare panes show "Pick a chat for this pane" with your recent chats and New chat.

## 2026-11-17 · Restart box names the chat
- The box that shows while a restart waits now says which chat it is waiting for and why, in the same plain sentence as the sidebar, for example "Tether will restart when Data Forge finishes replying, then reopen your chats." Several chats are listed with their reasons.
- Its button reads Cancel restart, to match the sidebar.

## 2026-11-17 · Steadier text in the mini window switch
- Going to the mini window and back, the chat text wraps once for the new size and holds still while the window moves. Before, it rewrapped on every frame.

## 2026-11-17 · Split view with up to four chats
- Hover the Split button to pick a layout: One chat, Two side by side, Three side by side, One large with two stacked, or Four in a grid. A click still toggles two side by side.
- Click a pane's name to put another chat in it; a chat already in another pane swaps places. You can also drag a chat from the sidebar onto a pane, or use Add to split in a chat's menu.
- Closing a pane leaves "Pick a chat for this pane" with a short list and New chat.
- Every split change is animated: panes glide to their new place and new ones slide in from their edge. Reduce motion on the Mac turns this off.

## 2026-11-17 · New default look
- Without a setting of your own, Tether starts at Transparency 71% and Frost 48% (was 55% and 50%). Saved settings stay as they are.

## 2026-11-17 · Recall works behind a gateway
- With Claude Code set up to use a gateway, recall's lookups were refused at sign-in and timed out after 90 seconds. They now sign in with your Claude Code settings.
- A refused lookup fails in a few seconds with one plain line.

## 2026-11-16 · Restart wait in plain words
- While a restart or update waits, the sidebar says so in one sentence, such as “Tether will restart when Data Forge finishes replying.”, with a Cancel restart button.
- With several chats waiting it lists each one and why. Click a name to go to that chat.

## 2026-11-16 · The Shelf opens when Claude shows something
- Each time Claude shows a page the Shelf opens on it, even if you closed it earlier or another tab was open.
- If Claude shows something while you're in another chat, the Shelf opens when you come back to that chat.

## 2026-11-16 · “Working” no longer sticks after a reply
- A chat could keep showing “Working” after Claude's reply had ended. Tether now keeps checking until the reply's end is taken in, and counts each message before sending it.

## 2026-11-16 · Highlights page: cost over 17 days
- The Highlights page adds a second cost graph: long chats cost about 58% less with fresh starts than with compaction at Claude Code's 1M window.

## 2026-11-13 · Tables show in full
- Tables in chat show at full height instead of scrolling inside a box; they scroll sideways only when the columns can't fit.

## 2026-11-13 · Tables wrap
- Tables in chat wrap long text onto more lines instead of cutting it off with “…”. Numbers stay on one line.

## 2026-11-12 · Restarts wait for follow-ups
- A restart or update waits 30 seconds after a background job or agent ends, so Claude can follow up on it first. An automatic fresh start waits the same way.
- Restarting or updating from inside Tether stops each chat's Claude first, like ⌘Q, so no chat keeps working where you can't see it.
- Update on its own when idle restarts for changes to Tether's files only once they're pushed to GitHub, not while they're being edited.

## 2026-11-12 · Option+Enter for a new line
- Option+Enter starts a new line in the message box and in a queued message you're editing, like Shift+Enter, instead of sending.

## 2026-11-12 · Editing a queued message
- While you edit a queued message, the chat scrolls as the box grows, so Enter saves, Esc cancels and the buttons stay in view above the message box.

## 2026-11-11 · Top bar and the panel by the Dock
- The line under a chat's title stays on one row: a branch name that doesn't fit hides (hover the repo name for it), and the pull request status keeps its place.
- Drag the window by any part of the top bar except its controls.
- Settings › Notifications draws the Dock on the side it really is, adds a Bottom center spot, and By the Dock follows the Dock to the left, right or bottom.

## 2026-11-11 · Waiting on you, floating over other apps
- While Tether is in the Dock, hidden or behind another app, what needs you floats over the app you're in: questions, approvals, handoffs and failed jobs.
- Answer, Run or Deny, and send a handoff right from it, without bringing Tether forward. Type a reply there too; after you send, the keyboard goes back to your app.
- Settings › Notifications: turn it on or off, pick where it shows (a corner, by the Dock, or drag it anywhere), start it folded, choose what it shows, and hide details while you share your screen.
- The model button by Send no longer leaves a gap before Send, and a long model name shortens itself so the effort and mode always show.

## 2026-11-11 · Pinned order and the context menu
- A pinned chat keeps its place in Pinned after a fresh start, instead of jumping to the top.
- The context section of the model menu fits at larger text sizes: the Compact now button stays in its column, and the two links don't break mid-line.

## 2026-11-11 · See what's in an update
- Hover the update icon to see what the update has in it: the new change log entries, and a Claude Code update if there is one.

## 2026-11-11 · Your messages stay on the right
- After a fresh start, your messages from the earlier part of the chat sit on the right again, like the rest.

## 2026-11-11 · Waiting on you after a restart
- After a restart, only questions you hadn't seen come back under Waiting on you, with their real time.
- A reply counts as a question only when it asks you something, not when it just ends with a "?".

## 2026-11-11 · Change log
- This change log. The update box lists what's new before you update.
- Settings › Updates › Change log shows every update, with anything not installed yet at the top.

## 2026-11-11 · Model menu by company
- Models are grouped by company. Anthropic is at the top and open; every other company folds to one row.
- The company of the model you're using opens by itself, and the list scrolls to it.
- Settings › Model for new chats uses the same company headings.
- Without a gateway, the menu is the same plain Claude list as before.

## 2026-11-11 · Tidier restart list
- The line above the waiting chats reads "Restart waits for" (or "Update waits for") and fits beside Cancel.
- The reasons line up on the right. Long chat names shorten before them; hover a row to read both in full.

## 2026-11-11 · Other models through a gateway
- If Claude Code goes through a gateway that also serves non-Claude models (GPT, Kimi, GLM, DeepSeek and others), they show in the model menu, with price and context size where the gateway lists them.
- Tether lists only models that answer. It reads the gateway's list once a day for free and checks only new models, with one tiny request each.
- Other model… checks any model ID you type before switching to it.
- A model that's refused stops at once, with one plain line, instead of minutes of retries. It leaves the menu.
- Settings › Sessions › Other models shows how many work, with Check now.
- Stats uses the gateway's prices instead of Claude Code's guess.
- A question you've already looked at leaves Waiting on you. Its buttons stay in the chat.

## 2026-11-11 · Handoffs, update when idle, and a clearer restart wait
- Hand off to another chat: ask in words, or use the ⋯ menu or ⌘K. The other chat gets a card with Send, Edit and Dismiss; nothing is sent until you click. Unsent handoffs survive a restart.
- Restart when idle lists each chat it's waiting for and why. Click one to go there.
- Settings › Updates › Update on its own when idle (off by default): installs updates and restarts once nothing is running and you're not typing.
- Waiting on you leaves out the chat in front of you, and both sides in split view.
- Answer buttons keep working after a fresh start.
- A background agent can no longer keep a chat busy forever.

## 2026-11-10 · Drag pinned chats; smoother split view
- Press and drag a pinned chat to reorder. The order is saved and used by the mini window too.
- Split view slides the new chat in and the closed one out. Open beside loads the chat behind first.

## 2026-11-10 · Answer buttons, Waiting on you, split view
- When Claude asks something short, the answers show as buttons under the reply.
- Waiting on you lists every chat that needs you: approvals, questions, finished replies, failed jobs.
- Two chats side by side, with one message box that moves between them.
- Pick buttons on Shelf mockups send your choice as a reply.
- Restart when idle (Settings › Updates and ⌘K) waits for chats and jobs, then restarts and reopens them.

## 2026-11-10 · Running agents in the Running note
- The note above the message box counts background agents as well as jobs. Click a row to jump to that agent.

## 2026-11-08 · Chat width
- Settings › Appearance › Chat width: Narrow, Medium, Wide, Wider or Full window.

## 2026-11-06 · Turns Claude starts on its own
- When a background job ends and Claude carries on by itself, the chat shows as working.
- A turn Claude runs on its own (for example after a restart) no longer ends yours early.

## 2026-11-06 · Highlights page
- A highlights page, linked from the README, shows the main features with an install command at the top.
- The Shelf shows the newest thing Claude showed when you come back to a chat.

## 2026-11-05 · Fast mode and the Dock
- Clicking Fast asks Claude Code properly. If your organization says no, Tether explains and hides the button.
- The Dock icon pulses while a chat is working (Settings › Appearance).

## 2026-11-05 · Shelf menu by day
- The Shelf menu has a Find box and days newest first, each grouped into Mockups, Pages, Files and Pictures.
- Deleted or moved files are left off the Shelf. The separate "Show items from" setting is gone.
- Keep scrolling up past the top of a chat to open its earlier session.
- Toolbox › Pick a color from the screen puts its hex code in the message box.

## 2026-11-05 · Older Claude Code, and updating it
- Tether works with older Claude Code versions by leaving out options they don't know.
- Planned stops no longer show as errors.
- Settings › Updates shows Tether's version, the last check or why it can't check, and Check now.
- When Claude Code has a newer version, a glowing icon offers to update it.

## 2026-11-05 · Report a problem
- Error lines have a Report link, and Settings › Advanced has Report a problem. You see a preview first; it opens a filled-in GitHub issue with your user name removed.
- When Claude Code stops with an error, the line says why.
- Toolbox descriptions wrap instead of being cut off.

## 2026-11-05 · Updates take GitHub's version
- The Fast button shows only for Opus.
- Updating sets aside any local edits in git first, so nothing is lost. It checks hourly instead of every 6 hours.

## 2026-11-05 · Fewer dropped messages
- A message that hits a closed connection restarts Claude Code once and goes again. If it fails twice, you see why.
- Mark up a window skips the Mac's own system windows.

## 2026-11-05 · Working line and the Dock
- The working line shows what Claude is on, like "Editing · 32s", with the file or command it's working with.
- Clicking the Dock icon brings the window back.

## 2026-11-05 · Toolbox, side questions and screen tools
- Toolbox: a search list with up to 3 favorites in the message box.
- Side questions (⌘/ or /btw) open in a popout joined to the message box.
- Mark up a window, copy text from the screen, and lift a table onto the Shelf.
- Queued messages can be edited or sent now. The Mac's right-click menu works in chats.
- Background jobs are tracked from start to end, and the Shelf keeps each page's state without flashing white.

## 2026-11-02 · Mini window
- ⌘⇧M shrinks Tether to one chat in the corner, above other apps. Click the chat name to switch to any chat.
- The line under the chat name only shows what needs attention, like a branch or files not on GitHub.

## 2026-11-02 · Notifications
- Notifications show Tether's name and logo, and a click opens that chat.
- After this update, macOS asks once more for Screen Recording and Microphone.

## 2026-11-02 · Update from inside Tether
- A glowing icon next to Settings appears when there's an update. One click lists the changes, updates, and restarts, then reopens your chats.

## 2026-11-02 · Feature page
- The feature page has the install command at the top, and its links scroll to the right section.

## 2026-11-02 · First release
- Tether: a Mac app for Claude Code, with voice input, circling things on screen, clickable file paths, a Shelf for pages Claude makes, approvals in the chat, and long chats that carry on with notes instead of compaction.
