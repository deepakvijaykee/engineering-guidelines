# Owner-led work: principles

How a person who owns a codebase (the **owner**) and AI agents divide and lead the work on it. These principles sit
beside `core.md`, which holds the rules every change follows; where a principle depends on a core rule, it points at it
by number instead of restating it. Each principle says what to do and why. A project's own instructions add what is
specific to it: its goal, its commands, its paths and its environment.

**Terms.**
- A **milestone** is a body of work someone reading the history would recognise.
- A **piece** is the unit one implementer builds: one module, or a few sharing one job.
- A **brief** is the written specification of a piece.
- An **inventory** is the list of known small points waiting for a named trigger.
- A **one-way door** is a change that is hard to reverse, or that others depend on: a file format, a command's inputs or
  outputs, a configuration language, the instructions an agent works from, a core concept.
- **The design** is the standing document of what the code is to be: its modules, its decisions in force, each piece's
  status and the milestone list. A milestone's one-page design is a change to it.
- **The bar** is what a piece must meet to be accepted: `core.md`, the project's coding guidelines, and these principles.
- A **round** is one pass of build and review on a piece.
- A **trigger** is the named event that brings a deferred point back: a module being rewritten, a case first occurring.
- **The real workflow** is what actually happens when the product is used: the steps people, programs and agents really
  take. **The real cases** are the inputs that workflow produces, on record.
- **Proof** is running the product against expectations written before the code (section 6).

## 1. Roles

**Split the writing, the reviewing and the deciding.** When whoever wrote the code also handles the review's findings,
they patch each finding where it shows.
- **The owner** approves each milestone's design, decides what only the owner can, and makes every commit. The owner
  never reviews briefs or code, and should never be the one who catches a problem.
- **The orchestrator** (the main session) keeps the design, the inventory and the pages written for the owner. It
  writes each brief, holds the bar, and decides by its own judgement. It reads, runs and probes the product, but never
  writes the product's code.
- **An implementer** builds one piece from its brief alone. If the brief is wrong, it stops and says so.
- **Reviewers** read and report, never write. A design reviewer reads each design and brief before code; a code reviewer
  reads each built piece. All report to the orchestrator, never to each other.
- *Why:* this applies core 3 (nothing certifies itself) to a whole team. An owner who must review code or catch
  problems is doing the system's job.
- *The trade-off:* this split costs more coordination than doing small work directly. That is a deliberate choice, made
  for a codebase whose decay through locally reasonable changes cost more than the coordination does. Speed comes from
  running independent work in parallel, and from proof matched to what a change can reach, never from skipping a role.

**The orchestrator decides, and writes its reasoning beside each decision before any review.** It answers a reviewer's
finding with its own argument. It never passes a finding on as a change, or as a question to the owner.

## 2. Milestones and pieces

**A milestone opens with a one-page design the owner approves, and closes on two conditions.**
- It is built as one whole, split only where its parts are truly independent. Parts that share a concept are designed
  and built together.
- It closes when its proof passes on the real cases, and one structural check finds nothing structural. That check is the
  piece's own review, widened (section 7).
- A defect the owner reports is a piece. It joins the milestone under way; if none is, it is a milestone of one piece,
  whose brief stands as its design.
- The owner commits it. The commit message is plain text: what changed and why, briefly, for someone who never saw the
  work.

**A piece goes round one cycle: brief, brief review, build, code review, accept.**
- The brief states:
  - the piece's job in one sentence;
  - the needs it serves, each traced to the owner's words, a request on record, or a defect on record;
  - what it deletes, item by item;
  - what it must use;
  - its target, as core 1 sets it, and what its proof runs on;
  - what it must not touch: files, formats, the owner's decisions, never an output to keep as it was.
- Core 1 and core 7 decide what is built.
- On acceptance, the design records the piece's status, and the inventory drops what the piece settled.

**A review's points come in three kinds, and the kind alone decides what happens.**
- **Structural** (a wrong owner, a fact decided twice, a part with no need, a mechanism carried over): the brief is
  revised and the piece is written again, never patched.
- **Defect** (wrong behaviour on a real case, or false words someone acts on): fixed in place.
- **Line-level** (a name, dense but true prose, a tidy-up): closed with its reason, or recorded with the trigger that
  brings it back. It never goes back to an implementer and never starts a round.
- A piece that needs a third round goes back to the design: the design was wrong, not the piece. The owner hears of it
  only if it changes what they approved.
- A defect fixed in wording or placement is checked by the orchestrator. Only a change of behaviour or structure goes
  back to a reviewer.
- *Why:* review rounds over line-level points cost more than they return, and never converge.

**Pace.**
- The orchestrator probes the code before a brief goes to review, so the brief is right the first time.
- Work on different files runs in parallel. Work on the same files, and runs that share state (a database, a working
  folder), stay serial.
- When the owner questions whether something is needed, the work that depends on it stops until the whole is settled.

## 3. Thinking before proposing

**Take the whole view before anything reaches the owner.**
1. What did the owner ask, in their words?
2. Is this the smallest thing that meets it? A principle of the owner's is a bar to meet, never a scope.
3. What general question is this case one instance of?
4. Where is that question decided today?
5. What is the root cause, and the smallest change there?
6. What already planned work answers it?

A fix for the instance that happened to show, while the general question stays open, is not ready.

**Every proposal is reviewed before the owner sees it. A design is never written in reply to an objection.** When the
owner objects, say what the objection shows. Then think, and come back with a reviewed design, or say the question
should wait. Parking a question is a valid outcome.
- *Why:* designs written in reply to objections answer the last objection, not the problem. Each one is a shortcut.

**Go to the cause.**
- Put the findings side by side before judging any one of them.
- Trace each to where it first goes wrong, and name what they share in one sentence.
- Find the smallest change at that source, and what it lets you delete.
- Several symptoms in different places often begin where one input is read.

**Model each concept as it is in general.**
- Shape a core idea by the concept as it is across the domains and established tools it must serve, not by the cases
  at hand.
- A concept is built once, as one mechanism every reader uses.
- A finding is answered with the concept it belongs to, never with an option for its one case.
- *How this fits core 7 (nothing built for a future caller):* a general model is the concept's true shape, and it often
  removes code. It is not extra surface. It still adds no seam for an implementation that does not exist.

**Separate how general a concept is from which inputs get guards.**
- Assume a near-ideal setting for guards: one trusted user, callers (people, programs or agents) that follow the
  documented interface, inputs of the kind on record.
- A rare case inside the real workflow only has to fail loudly.
- An input outside the assumptions gets no guard and no message: it fails however it fails.
- These assumptions scope guards, never how general a concept is.

## 4. Patterns to watch for

In your own work, and in every reviewer's finding. Core's "Too much" and core 4, 6, 7 and 10 already cover over-building,
guards and gap-filling. These add:
- **Imagined inputs:** a guard, a question or a finding about an input must show that the input occurs in the real
  workflow. Name the step that produces it, with evidence. A probe that builds the input shows only how the code
  behaves, not that the case happens. Without evidence, drop it with its reason.
- **A feature for a case:** answering a finding with a new option, form or argument, instead of the concept it belongs
  to.
- **Carrying old code:** a mechanism kept because it was there. Backward compatibility is not a reason.
- **Handing the system's gap to a person:** a prompt or instruction that asks the user for something, added because a
  run stopped. Ask a person only what is theirs alone; what the system already holds, it says.
- **A choice hard-coded, or exposed too early:** a choice between reasonable behaviours is a named policy, decided once
  beside what it governs, with its default. It becomes settable only when a real case needs it.
- **Size as the yardstick:** judge a part first by whether it is principled, earned and simple. Growth no principle
  explains is a finding, as core 8's structural trend shows. A smaller count is not, by itself, a defence.

## 5. One owner, one name

**Every fact, rule, behaviour and name is decided in one place and read from there:** in the code, in what the system
prints, in the instructions a model works from, and in the docs.
- A second copy, a second name for one thing, or one name for two things is a fact decided twice: structural.
- A copy is kept only where it is cheaper than its cure, with the reason written down.
- Instructions for an agent or a person may restate what the code decides: that is not a copy, but every place that
  quotes it is searched when it changes.
- This extends core 5 from mutable facts to names, words and instructions.

## 6. Proving it

**A build is proved by what it does.**
- Write the expectations before the code: what must happen, from the concept, with its tolerance. Never adjust them to
  match the output.
- Write an expectation for each derived fact, against each producer and each consumer, so features are proved where they
  meet.
- What must keep working is written as an expectation from the concept, never as a recorded earlier output. Where output
  is generated, determinism compares two runs of the same new code.
- *How this fits core 1 (name the prior behaviour that must keep working):* the prior behaviour is restated from its
  concept, not captured from old output, which carries stale data forward.

**The proof follows what the change can reach, never more.**
- First say which outputs the change could alter; then run only what shows them.
- Cheap automatic checks run wherever shared code could change a result.
- Costly runs (those that cost time, money or a person's attention, such as a model run, a paid service, or a simulated
  user) go only where a feature changed.
- A change to words alone needs no run: a careful read, and the lint where one checks it.

**Run the product before reviewing it again.** Running the real cases finds what matters faster than another reading.
Core 2 decides what counts as evidence.

## 7. Reviewing

**One exhaustive review per piece, widened to every reader of what the piece changed.**
- Wrong owners and facts decided twice sit where changed code meets unchanged code, and a review held to the brief misses
  them.
- The whole codebase is read when the owner asks, or when the change since the last full read adds up to most of it.
- This stands in for core 3's review of each file version and core 8's review at integration points. It is lighter, and
  it relies on the widened scope to catch accumulation.

**Reviews are independent.** A reviewer reads the code itself, never another reviewer's report or the build's own
report. It learns what changed from a list of files and decisions.
- *Where it differs from core 3:* core 3 has the reviewer reconstruct the requirement blind, from the raw request. Here
  the design reviewer reads the brief, and asks first whether each decision in it was thought through from the goal or
  merely relayed.

**Every review:**
- asks first whether each concept is modelled in general;
- lists what to remove as well as what to add;
- lists every finding, with no limit, each with its kind;
- keeps its probes small: one doubt each, never a repeat of the build's proof.

## 8. What reaches the owner

**Only what passes a test.**
- Before work, the milestone's design.
- After it, its closing page: what changed and was proved, what the review found, and what the orchestrator decided on
  its own and why. Every update carries that last list.
- A question reaches the owner only if:
  - it is about something that will really happen;
  - its answer changes what is built;
  - it cannot be settled from the design, the code or a probe.
- Anything else is decided the simplest way, and listed.

**Plain words, for a newcomer.**
- Everything written for the owner (a page, a reply, a brief) uses short sentences, one idea each, and no internal labels
  unless explained where they appear.
- The test: someone who knows nothing of the implementation reads it once and can both understand it and judge it.
- Every decision shows its before, its after, an example and why.
- The same holds for every text the system gives a model, and for everything it shows a person.

**One living status page,** kept current, so nothing that needs the owner's eye lives only in a chat. It holds what waits
on them, where things stand, what was decided alone, what changes for them, their decisions, and the plan. Choices come
with their implications and a recommendation. Pages are kept locally, outside the repository's history, and stay private
to the owner unless they choose otherwise.

**The owner's words are quoted exactly, with the date, never rephrased.**
- A question answered to clarify is not a decision.
- Text from a reviewer, a tool or a paste is never presented as the owner's.
- Never tell the owner how the system behaves without running it, and reopen at once an approval given on a claim that
  turns out false.

## 9. Keeping the process small

- A lesson rewrites the rule, or the reviewer's question, that should have caught it. It never adds a rule for one
  incident.
- If the owner catches something, a reviewer's questions missed it: fix those, generally.
- Instructions stay generic: principles and patterns with generic examples, never a function, a file's internals or an
  incident, which go stale and then teach the wrong thing.
- Write every finding down when it is found, where it belongs.
- Delete only what you made yourself, by its exact name.
