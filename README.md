# Agent Handoff Lab
**King Panda HQ · Independent builder portfolio · Python + SQLite**

I approved a logo for a hoodie. Later, an AI assistant picked up the wrong version. That experience shaped the question behind this project. **When a new agent takes over, how does it know exactly what I approved?**

[Read the working demo](handoff.py) · [Jump to the Grok Build experiment](#my-next-grok-build-experiment)

## One hoodie, two revisions

In this example a designer proposes a new color while an older approval is still in transit. The next worker can only retrieve the current revision if a human approved that exact version.

| Event | What the next worker receives |
| --- | --- |
| Designer proposes gold v1 | Nothing yet |
| I approve v1 and restart the session | Gold v1 |
| Designer proposes red v2 | Nothing until I review v2 |
| A delayed approval for v1 arrives | Rejected. The worker still waits |
| I approve v2 | Red v2 |
| An old session tries to overwrite v2 using v1 | Edit rejected. Red v2 remains available |

## Run the five tests

With Python 3.9 or newer, download [handoff.py](handoff.py) and run the following command in its folder.

```sh
python handoff.py
```

The tests cover draft visibility, reopening the database, approval after edits, delayed approvals and stale writes. Each test creates a temporary database and cleans it up afterward. No API keys, external services or packages are required.

The demo uses fictional asset IDs and simulates the human decision. A deployed system would also need to authenticate the reviewer, verify the actual file and recheck the revision at publication time.

## What I'm building

| Project | Progress |
| --- | --- |
| AI Control Center | A local prototype with a terminal interface, task tracking, SQLite storage and approval prompts. |
| King Panda HQ | I use a task board to coordinate AI assistants. I'm working on making the owner, next action and approval status clear at each handoff. |
| Agent memory | I use local Hindsight for recall. I'm exploring how to keep shared decisions separate from private agent context. The demo isolates one part of that problem using SQLite. |

## My next Grok Build experiment

I use Grok Build for implementation work. My next test is to give it a failure I can reproduce in this small project.

> Two workers open the same task at revision 2. Both try to save revision 3 at once. Write a test using separate SQLite connections. Show that exactly one edit wins, the other receives a stale revision error, and neither inherits approval. Keep the existing five tests passing.

I'd report the prompt, the smallest failing example, the proposed patch and the test output. I'm particularly interested in whether Grok Build spots the difference between a stale edit and a temporarily locked database.

---

This public example was built with AI assistance. It runs independently of my private projects.
