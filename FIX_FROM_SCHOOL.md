# Fix from school

You only need two websites: **github.com** and **claude.ai**. No computer at home has to be on.

## Do this once, before you change anything on the website

GitHub writes your email address into every change you make on the website, and this repo is public.
Open <https://github.com/settings/emails> and switch on **Keep my email addresses private** and **Block command line pushes that expose my email**.

## What happens by itself

- Every **Tuesday and Friday at 11:07** (India time) GitHub takes the next unused script from the folder `scripts`, makes the Short, checks it and publishes it under **Releases**. It is ready about 1 hour later.
- At **13:37, 15:37 and 17:37** it looks again. If no run worked yet, it tries again. If the Short is already there, it does nothing.
- **GitHub often starts planned runs late.** The first one came about 6 hours after its last planned time and was ready after midnight. So look on **Wednesday and Saturday morning**. If there is no new Short by then, press the button (see "Make a Short now").

## Check if it works (1 minute)

1. Open the repo and look at **Releases** on the right. The newest one should be from the last Tuesday or Friday, or from the night after it.
2. Open it. All checks should have a green ✅. Look at the 12 pictures and play the `.mp4`.
3. No new Release? Open the **Issues** tab. A failed run writes there what went wrong and the likely fix.
4. No issue either? Open the **Actions** tab. Yellow = still working, green = done, red = failed, nothing = GitHub skipped it. Then press the button (next part).

`done.json` shows which scripts are used, which failed, and when the last run was.

## Make a Short now

1. **Actions** → **Make a Short** (left side) → **Run workflow**.
2. Leave the box empty and press the green **Run workflow**.
3. Wait about 1 hour. The next Short appears under Releases.

A test that publishes nothing: type a script number, for example `05`, in the box. The result is at the bottom of the run's page, under **Artifacts**.

## Pause and start again

- **Pause:** **Actions** → **Make a Short** → the **⋯** button at the top right → **Disable workflow**.
- **Start again:** same page → **Enable workflow**.
- **Stop one run:** open the run → **Cancel workflow**.

GitHub switches the timetable off when nothing changes in a public repo for 60 days. Every run saves `done.json`, so this should not happen while it runs. After a long pause, press **Enable workflow** and then **Run workflow** once.

## When something is wrong

| What you see | What to do |
|---|---|
| Issue "Short not made: setup problem" | Usually an internet problem at GitHub. Press **Run workflow** again later. |
| Issue "Short not made: (a script)" | Read the likely fix in the issue. The next run tries once more. After two failed runs the script is skipped. |
| "Camera never blocked" | Something stands in front of the camera. Change the `[camera ...]` line at that time, or where people stand. |
| "Script length" | The Short must be 45 to 60 seconds. Add or remove a few spoken lines (about 125 to 150 words is right). |
| "Loudness" | Change nothing. Run it again. If it repeats, ask Claude. |
| Issue "Few scripts left" or "No scripts left" | Add new scripts (next part). |
| The Short is fine, but you don't like it | Just don't use it. You can delete the Release. It is not made again. |

**Use a repaired script again:** open `done.json` → pencil button → remove the script's line under `failed` → **Commit changes**. Remove the comma before it too if it was the last line of the list.

**Make a finished script again:** change the script, then remove its part under `done` in `done.json`, **and** delete its Release and its tag.

## Add new scripts

1. Open the folder `scripts` → **Add file** → **Create new file**.
2. Name it with the next number, small letters and `-`: `27-the-name-of-the-story.txt`. The lowest unused number is made first.
3. Paste the script → **Commit changes**.
4. Test it: **Run workflow** with the number in the box. This publishes nothing.

Two Shorts a week need 8 or 9 scripts a month. [README.md](README.md) explains how a script looks and which words work.

**Let Claude write them.** On claude.ai, paste this:

> Read README.md, FIX_FROM_SCHOOL.md and two files in the `scripts` folder of (paste the address of this repo here). Write 8 new scripts in exactly the same format, numbered after the last one. Each is 125 to 150 spoken words, funny and a little spooky, with a strong first 2 seconds and a real twist. Use different places, people and endings. Not every one starts with a rule. Search the web for each idea and drop any that is close to existing work. Use only words that the README lists. No brand names and no real people.

Claude can give you the text, and you paste it as above. If the GitHub connector is on in Claude's settings and may write, you can also ask Claude to put the files in the repo.

## Let Claude find the mistake

On claude.ai, paste this together with the text of the issue:

> This is from my repo (paste the address of this repo here). Read FIX_FROM_SCHOOL.md, README.md, make.py and the script named in the issue. Tell me the cause in simple words and give me the complete repaired file.

If Claude needs the log: open the red run → click the red step → copy the last 40 lines.

## Make many at once

**Actions** → **Make many Shorts** → **Run workflow**. It makes every script in the folder `extra` and puts all of them in one Release. Type a new name for the Release, for example `more-shorts-1`. To make only some, type their names in the third box, for example `goodbye-olive tooth-refund`. This does not use up the scripts for Tuesday and Friday.

## Never do this

- Never put passwords, keys, private names or email addresses in a file, an issue or a Release. Everybody can read them.
- Don't rename the folders `scripts`, `studio` and `web`.
