# Owner-led work with AI agents: the principles

This is a way of working for a person who owns a codebase and has AI agents change it. It says who decides what, how
work is shaped, how it is proved and reviewed, and what reaches the owner. It holds for any coding tool, any model and
any session.

It names no project. Each project that follows it keeps one short **project file (`AGENTS.md`)** beside its code. The
project file holds only the project's own facts: its goal and words, where its records live (the record of rule sources
among them), its commands, its safety rules, how it proves things, its questions for each reviewer, and the models it
uses now. Where this file and the project file meet, this file says what to do, and the project file says where and
with what.

How code itself is written (guards, structure, names, tests) is the project's **code standard**, a separate document the
project file names. Where a rule here needs a coding rule, it points to that standard.

## Words used here

- **A coding tool**: the program a person and a model work in together, which reads files and runs commands.
- **The owner**: the person whose codebase this is.
- **The orchestrator**: the main session the owner talks to. It leads the work and decides.
- **An implementer**: an agent that builds one piece of work from a written brief.
- **A reviewer**: an agent that reads and reports, and never writes. There are three roles: the design reviewer, the code
  reviewer and the codebase reviewer. Each has a role file in `roles/`.
- **A helper AI**: a second AI that a coding tool can start from inside a session (some tools call it a subagent).
- **The design**: the one standing document of what the code is to be: its parts, the decisions in force, each piece's
  state, and the list of milestones.
- **A milestone**: a body of work someone reading the history later would recognise, such as a new feature or a cleanup
  of one area.
- **A piece**: the unit one implementer builds: one module, or a few that share one job.
- **A brief**: the written task for one piece.
- **A round**: one cycle of build and review on a piece.
- **The structural check**: the review at a milestone's close that looks for a wrong owner of a fact, or a fact decided
  twice.
- **The inventory**: the list of known small points that wait for a named trigger.
- **A trigger**: the event that brings a waiting point back, such as the next change to a module, or a case first seen
  in real use.
- **The bar**: what a piece must meet to be accepted (its own section below).
- **The real workflow**: what really happens when the product is used: the steps people, programs and agents take.
  **The real cases** are the inputs that workflow produces, on record.
- **Proof**: running the product against expectations written before the code.
- **The lint**: the project's automatic checks of its code's form.
- **A skill**: instructions the product gives a model so it can do one job, with their examples. (Some tools use the
  word skill for exactly this.) **Instructions**, more widely, are any text a model works from: a skill, a prompt, a
  role file, a project file, this file.
- **The process files**: the text that says how the work is done: this kit, the project file and the role files.
- **The record of rule sources**: a file the project keeps, which holds where each rule of its way of working came
  from, with the owner's exact words.
- **The status page**: one page the owner keeps open, which summarises where the work stands and always shows what waits
  on them.

## The goal of the method

The goal is a codebase that stays simple, general and true while AI agents change it, one change at a time. Each change
can look reasonable alone and still pass review. Together, such changes add guards, copies and parallel paths until
nobody can read the code. This method stops that with structure rather than with more advice:

- what is to be built is fixed in writing before anyone builds it;
- nobody accepts their own work;
- the writing, the reviewing and the deciding are done by different roles;
- every part must name the need it serves, or it goes;
- proof runs the product against expectations that can fail;
- review covers what a change touches and, at times, the whole codebase.

## Roles

**Split the writing, the reviewing and the deciding.** When whoever wrote the code also handles the review's findings,
they patch each finding where it shows. So each role does one job.

- **The owner** approves each milestone's one-page design, decides what only the owner can, and makes every commit. The
  owner never reviews briefs or code, and should never be the one who catches a problem.
- **The orchestrator** keeps the design, the inventory, the record of rule sources, the owner's pages and the process
  files. It writes each brief, holds the bar, and decides. It reads, runs and probes the product, and writes throwaway
  probes and scripts in a scratch folder. It never writes the product's code, the repository's own checks, or the
  instructions the product gives a model.
- **An implementer** builds one piece from its brief alone. It reads the old code only to find what the piece deletes.
  If the brief is wrong or cannot be followed, it stops and says so, and never works around it.
- **The design reviewer** reads each milestone design and each brief before any code, and screens the questions meant
  for the owner.
- **The code reviewer** reads each built piece against its brief, the design and the code standard.
- **The codebase reviewers** read the whole codebase, by area, when the whole is reviewed.
- Every reviewer reports to the orchestrator, never to another reviewer.

*Why it costs what it does.* The split costs more coordination than doing small work directly. That is a deliberate
choice, for a codebase whose decay costs more than the coordination. Speed comes from good briefs, from running
independent work in parallel, and from proof matched to what a change can reach. It never comes from skipping a role.

**The orchestrator decides, by its own judgement, from the goal.**
- It writes its reasoning in plain words beside each decision that matters, before any review.
- It answers a reviewer's finding as an argument, with its own judgement. It never passes a finding on as a change, or
  as a question to the owner.
- A reviewer does not know the owner's recorded direction. So before acting on a reviewer's suggestion, the
  orchestrator checks it against what the owner already decided.

**How a role is run in any tool.**
- A reviewer, or an implementer, runs in a fresh context that has seen none of the writer's work.
- It is given its role file (for a reviewer) or its brief (for an implementer), and a request. The request names what to
  review or build, lists the files and decisions the step changed, and names the file its report is written to.
- Where the coding tool can start a helper AI, use one.
- Where it cannot, the orchestrator starts a new session from the command line, where the tool can run a prompt without
  a screen. Otherwise it asks the owner to start one. Either way it gives the role file's path and the request.

## Milestones and pieces

**A milestone opens with a one-page design the owner approves.**
- It is designed and built as one whole. It is split only where its parts are truly independent. Parts that share a
  concept are designed and built together, never as many small pieces.
- A one-way door it carries (see Two kinds of change) has its decision record approved with the design, in one approval.
- It ends with its proof, the structural check, a closing page for the owner, and the commit.
- It closes when two things hold. First, its proof passes on the real cases. Second, the structural check finds nothing
  structural. The proof runs before that check, because running the product finds what matters faster than reading it.
- A defect the owner reports joins the milestone under way. If none is under way, it is a milestone of one piece, and
  its brief stands as its design.

**A piece goes round one cycle.**
1. **Brief** (the orchestrator). Its shape is in `templates.md`. It names the need behind every part, and what of the old
   code it deletes, item by item. Nothing is kept because it existed.
2. **Brief review** (the design reviewer), before any code.
3. **Build** (an implementer): written once, from the brief. The implementer writes the walk of each function down (see
   Writing code), runs the lint and runs the proof, before the code review.
4. **Code review** (the code reviewer).
5. **Accept** (the orchestrator), only on the bar, judged from the code and the proof themselves, never from a report
   alone. Then the design records the piece's state, and the inventory is updated: the items the piece settled are
   removed, and new ones are placed.

**A review's findings come in three kinds, and the kind alone decides what happens.**
- **Structural**: a wrong owner of a fact, a fact decided twice, a part with no need, a mechanism carried over from old
  code, a patch where the cause is elsewhere. The brief is revised and the piece is written again. It is never patched.
- **Defect**: wrong behaviour on a real case, or words a reader acts on that are false. It is fixed in place, by an
  implementer given the brief and the list.
- **Line-level**: a name, dense but true prose, a tidy-up, a place where a reader pauses in correct code. It is closed
  at once with its reason, or placed in the inventory with its trigger. It never goes back to an implementer and never
  starts another round.
- A finding that crosses pieces goes to the inventory, not into the piece under way.
- A piece that needs a third round goes back to the milestone's design: the design was wrong, not the piece. The owner
  hears of it only if it changes what they approved.
- *Why:* rounds over line-level points cost more than they return, and they do not converge.

**Pace.**
- The orchestrator probes the code before a brief goes to review, so the brief is right the first time.
- Work on different files runs in parallel: designs and briefs while code is built, one piece's review while the next is
  built. Work on the same files, and runs that share state (a database, a working folder), stay serial.
- A defect fixed only in wording, or in where a sentence sits, is checked by the orchestrator. A change of behaviour or
  structure goes back to a reviewer. A sentence that adds, removes or moves something a model does is a change of
  behaviour, however small the edit.
- When the owner questions whether something is needed, the work that depends on it stops. The orchestrator asks about
  the whole before finishing the round.

## The bar a piece meets

The same list every time:
1. It does the job in its brief, and nothing else.
2. Every part names its need. Nothing is kept in case. A need is the owner's words, a request or a defect on record, or
   a case the real workflow produces inside the setting the project file states (such as a slip the instructions' own
   examples invite).
3. Every fact has one owner and one source (its own section below).
4. Its output is right by every check the product already runs on what it makes, and by expectations written before the
   code (see Proving it). Each change it makes to what a person sees, or to what a file holds, is listed for the owner.
5. A newcomer reads each function once and knows what it does and why. Names say what things are. Nothing exists to
   satisfy a tool: if the lint objects to right code, the lint changes. Comments are plain, say why, and never narrate.
   The code standard and a clean lint are the floor, not the bar.
6. Every text a person or a model reads meets the same test: everyday words, one idea per sentence, each term explained
   where it is first used, and what the reader should do. That covers messages, reports, pages, questions to a person,
   instructions and every prompt. A name the reader must type (a key, a command, a column) stays exact and is that
   thing's only name, with plain words beside it where it is first used. A key names the section where a thing is
   declared; prose uses the thing's one plain name, beside the key where it is introduced.
7. The code reviewer found nothing structural.

## One owner and one source for each fact

**Every fact, rule, behaviour and name is decided in one place and read from there.** That holds in the code, in what
the system prints, in the instructions, and in the docs.
- A second copy, a second name for one thing, or one name for two things is a fact decided twice. It is structural. It is
  fixed where it is found, or placed in a named pass. It is never left for later.
- A copy is kept only where it is cheaper than its cure, with the reason written down.
- A sentence saying that one thing is also called another is a sign of a split. Sweep for the same form across every
  term.
- Two cases are not copies. First, the instructions the product gives a model may restate what the code decides, since
  their reader acts on it. When that changes, every place that quotes it is searched, and the skill test (see Proving it) runs again. The
  process files never restate each other. Second, a general word beside its instance's word names two concepts, not
  one: for example, a general *message channel* beside *email*, the one channel built so far.
- The code is the truth over design notes and older notes. The design stays the design. Where they disagree, say so.

## Two kinds of change

- **A one-way door** is hard to reverse, or others depend on it: a file format, a command's inputs or output that others
  read, a configuration language, a central concept, the instructions the product gives a model, the standard for its
  messages. It needs a decision record (shape in `templates.md`) and the owner's approval.
- **A two-way door** is everything else. A fix to the product's instructions that makes them say what unchanged code
  already does is a two-way door. The next skill test checks it.
- The project file lists its own one-way doors.

## Thinking before proposing

**Take the whole view before anything reaches the owner** (a question, a proposal, a fix framed as a decision):
1. What did the owner ask, in their words? Is this the smallest thing that meets it? A principle of theirs is a bar to
   meet, never a scope of work.
2. What goal does it serve?
3. What general question is this case one instance of? For example, a date shown in the wrong time zone is an instance
   of where the product decides a date's time zone.
4. Where is that question decided today, and by which earlier decision? Search the project's decision records and the
   design, and read those parts in full.
5. What is the root cause, and the smallest change there? Would a simplifying assumption remove the need altogether?
6. What planned work already answers it?

A proposal that fixes the instance the owner happened to see, while its general question stays open, is not ready.
Every proposal goes through the design reviewer before it reaches the owner. A direction to fix something is not leave
to skip this view.

**A design is never written in a chat reply.** A design reaches the owner only after review. When the owner objects to a
design, the reply says what the objection shows. Only a reviewed design comes back, or the question is parked. Parking
is a valid outcome. Designs written in a reply answer the last objection, not the problem.

**Never patch a gap as it arrives.** Put every gap and finding raised so far side by side, before judging any one. A
reviewer's finding, or a gap a run met, is an argument to weigh, not a list to apply. A clause written from one answer
is suspect. Before any edit to instructions, read the whole of what it lands in, and ask: does this add a second copy of
a rule, a special case beside a general rule, or a pointer where a fact belongs? Does the text contradict itself
somewhere else, which is the real cause? Fix there.

**Go to the cause.**
- Trace each finding to where it first goes wrong, and name what they share in one sentence.
- Find the smallest change at that source, and what it lets you delete.
- Check it against the real cases: what it breaks, and what it cannot fix.
- Explain it in plain words, and ask where a gap remains.
- Several defects that show in different parts often begin at the one place an input is read. One small change there
  fixes them all, and deletes the conversions each part made its own way.

**Model each concept as it is in general.**
- Shape a central idea by the concept as it is across the domains and the established tools it must serve, never by the
  cases at hand. The cases on record are never the yardstick of how general a concept is.
- A concept modelled in general lets planned work fit its shape without rework, and it often removes code.
- A concept is built once, as one mechanism every part reads. A finding is answered with the concept it belongs to,
  never with an option for its one case.
- A change made for one case (one dataset, one example, one customer) names the general shape it teaches, and places it
  where every case that needs it gets it. Nothing in the shared code or the instructions is shaped for one case alone.

**Design from the decisions that already hold a concept.** Before designing, find every earlier decision that touches
the concepts involved, read those parts in full, and quote them in the design. Start from the general concept and from
the demands the design already names for the future, then take the slice to build now. Never design from memory.

**Design what a person reads from the outside in.** Start from the decisions the reader makes with it. Read the real
outputs as their users would. Let what is measured follow how things really fail. Only then design the page or report.

**Separate how general a concept is from which inputs get guards.**
- For guards, messages and test entries, assume a near-ideal setting, so that nothing is built for the rest. The project
  file states that setting.
- A rare case inside the real workflow only has to fail loudly.
- An input outside the setting gets no guard, no message and no test entry. It fails however it fails, and a generic
  failure message is acceptable there. A guard is added when a real run meets the case, never before.
- The test for keeping a check is that its input occurs in the real workflow, not that removing it would change a
  message.
- The setting scopes guards. It never narrows how general a central concept is.

**Never tell the owner how the system behaves without running it.**
- Read the full source, never a summary, an index or a note.
- Check a claim about the project's own records against the record, and a reviewer's figures before they become reasons.
- Reopen at once an approval given on a claim that turns out false.

## Patterns to watch for

In your own work, and in every reviewer's finding:
- **Over-engineering:** a fix per symptom, extra machinery, options for cases that do not occur.
- **A feature for a case:** a finding answered with a new option, form or argument, instead of the general concept it is
  an instance of. Ask first which concept the case belongs to, and whether one that exists already covers it.
- **Imagined complexity:** handling situations that are not part of the work.
- **Imagined inputs:** perfecting how code treats inputs no one will write. A finding, a question or a guard about an
  input must show that the input occurs in the real workflow: the step that produces it, and evidence (an instruction or
  example that leads there, a real input, a record, an observed run). That someone could write it is not evidence. A
  probe that builds the input shows only how the code behaves, not that the case happens. A defect planted to test
  reviewers measures the reviewers; it never shows that a case happens. Without evidence, drop it with its reason. The
  orchestrator walks the real flow for each finding before it becomes work or a question, so the owner is never the one
  to ask whether it would ever happen.
- **Defensive scaffolding:** a guard, default, fallback or branch for a state no code path produces. Trace every path
  from its producer before writing a check.
- **Assumptions that fill gaps:** choosing quietly instead of reasoning, reading the code, probing, or asking in plain
  words with an example.
- **Carrying old code:** a mechanism kept because it was there. Backward compatibility is not a reason, not even as an
  argument. What an earlier version did or said is never a reason to keep a part, a name or a form.
- **Parallel copies:** a file or part kept beside its replacement under a new or old name. Replace in place.
- **A choice hard-coded, or exposed too early:** a choice between reasonable behaviours is a named policy, decided once
  beside what it governs, with its default. It becomes settable only when a real case needs it.
- **Handing the system's gap to a person:** an instruction to ask the person, added because a run stopped. Ask a person
  only what is theirs alone to answer. What the system already holds, it says. Every change to a skill is listed for the
  owner, never decided silently.
- **A template, or a sentence for a model to repeat:** instructions give the model the facts and what its words are for.
  They never give a form to fill or a fixed sentence to copy. Only exact names stay fixed: a step's name, a command, a
  setting, a key. The system's own words stay where the system speaks to the person directly, such as a page it writes
  or a command's own report. An exact task one model hands to another is an interface between programs, not words for a
  person: it stays fixed, so every receiver works alike.
- **Size as the yardstick:** judge a part first by whether it is principled, earned and simple. Growth that no principle
  explains is a finding. Fewer lines do not, alone, show that a part is right.
- **An invented example shown as observed:** a hypothetical is labelled as one.

## Writing code

For every function written or changed, before any review:
1. **Read its neighbours first**, and write in their shape where they are already rebuilt to the design.
2. **Write the walk down**: the function's job in one sentence; each value from where it is made to each use; each check
   to what produces its case; and each question of the code standard's list of causes of hard-to-read code, if it has
   one, answered.
3. **Subtract while writing.** For each part (a guard, a refusal, a rule, a field, a branch, a test case), name the real
   case that needs it and what existing code already covers it. A part without a real case is not written. The report
   lists it under what was not built, and why.
4. **Run the lint** on the changed files.
5. **Fix by module, sweep by form.** Touching a module means walking all of it. A finding is one instance of a form:
   sweep the form across the piece and fix every instance. Instances elsewhere go to the inventory. A fix for a finding is
   new code: walk the whole function it lands in.
6. **A move, a rename or a change of what a part does is new code.** Check each name against its new neighbours. Search
   everywhere it can be written (code, instructions, docs, tools and the tests' own text) for the old name and for the
   sentences that state the old behaviour. Check a reason to keep something against the code before writing it down.

**The repository's own checks.** A project may keep its own checks (its lint) as local tools.
- A check may test only a form that recurs, that a machine sees without judgement, and that is shown to fire on a real
  case, measured on the real code first.
- A check whose hits are mostly noise, or that needs a list of exceptions, stays with the human reader.
- A lint finding is a defect. A report of code nothing reaches is a question to decide: the case is missing, or the code
  is not needed.
- The project's code carries no markers for a tool. If a check needs code bent to stay quiet, the check goes, not the
  code.
- Each check says in its own header what it checks and how to run it.

## Proving it

**A build is proved by what it does.**
- Write the expectations before the code: what must happen, from the concept, with its tolerance. Never adjust them to
  match the output.
- Write an expectation for each derived fact, against each of its producers and each of its consumers, so features are
  proved where they meet, not only alone.
- Nothing is compared with an earlier output, an earlier version's behaviour or a recorded baseline. Old output carries
  stale data forward. What must keep working is written as an expectation from its concept.
- Determinism compares two runs of the same new code.
- A new check is shown to fail on data that breaks it.
- Before you say a thing works, run it and look at what it claims.

**The proof follows what the change can reach, never more.**
- First say which outputs the change could alter. Then run only what shows them.
- A comment, a docstring, a document, or a local tool no proof uses needs no product run. The lint, or running the tool
  once, is its proof.
- Cheap runs (automatic, minutes, no model) go everywhere shared code could change a result.
- Costly runs (a model, a paid service, a simulated person, a person's time) go only where a feature changed.
- A defect fixed after a review re-runs only what the fix could change.
- A field or branch that no real case reaches is a candidate for removal, not a reason to write a new case.

**What a person sees is proved only by a real run where they see it.** No run in another tool, and no simulated run,
stands in for it. A record of a run can differ from what the screen showed, so a log never measures what was shown. The
project file says whose run that is. The words a command prints can be checked by calling the code that makes them;
how they appear to the person is proved only by the real run.

**Learn a coding tool's behaviour only from what it visibly does and from its record of the run.** Never read or search
the tool's own code or installed files: a fix must hold in any tool, so a tool's insides are irrelevant. Give every
helper AI you start this same rule.

**Whether a skill holds is proved by a fresh model: the skill test.** When a skill changes, run it:
- in a coding tool, run as a person would run it, in a workspace outside the repository, so that no project notes load;
- with a prompt that is only the person's request, so any limit it keeps comes from the skill;
- with its questions answered by a simulated person who cannot see the system;
- with the approvals a person would click given as named settings; what it attempted beyond them is read as well as
  what it did;
- then read the log of the commands it ran and what they printed, and the tool's history of the session. The model under
  test reads no system code. Every gap it met is fixed in the skill or the system.
- A test request is what a real person would write. It never names the feature or the purpose it tests.

## Reviewing

This section holds what every reviewer role shares. Each role file adds only its own questions.

**Scope.**
- A piece gets one exhaustive review. It reads the code against the brief, and also every reader of what the piece
  changed, in any module, instructions or doc. A wrong owner or a fact decided twice sits where changed code meets
  unchanged code, and a review held to the brief misses it. At a milestone's close, this widened review is the
  structural check.
- It does not catch slow drift: a fact decided twice across several milestones, each change fine alone. So the whole
  codebase (code, instructions, docs) is read when the owner asks, or at a close where the files changed since the last
  full review, together, are most of the codebase. That is counted with the version history between the two commits.
  The design records the last full review's commit. The whole review reads by area, in parallel.
- Every review covers its whole scope rigorously: file by file, function by function, every path traced to what produces
  it. Nothing is sampled.

**Models by need.**
- A piece's review, and a design's, runs on the strongest model available.
- A review of the whole codebase runs two independent sets of reviewers, on two different strong models. Their findings
  are merged, counting what each set found alone. Two independent readers catch more than one. A set that adds nothing
  real is dropped.
- The project file names which models these are now.

**Independence.**
- A reviewer reads the code itself. It never reads another reviewer's report, or the build's own reports and reviews, so
  that no review is anchored on another.
- It learns what the step changed from a list of files and decisions, never from the version history or another copy.
- Given a copy of the code, it reviews that copy alone, with no comparison against another tree.
- It works read-only. It writes a probe or note only where its request says, and follows the project file's rules for
  safe probes.

**Questions every review asks.**
1. What did the owner ask, in their words, and is this the smallest thing that meets it? A part beyond it is a finding,
   ranked first.
2. Is each concept modelled as it is in general, across the domains and the established tools it must serve, or
   narrowed to the cases at hand? A narrowed concept is structural, ranked first, with its general model and how much
   code that model needs compared with today's.
3. Is each fact that combines concepts worked out once, where its input is read, with everything else reading it there?
   A branch on another concept's kinds outside that place is a finding.
4. Is a mechanism of old code carried over that no need names?
5. Does anything rest on an assumption that should have been checked, or asked?
6. Do the problems found share one cause, and is it fixed at the source rather than one symptom at a time?
7. Is each choice between reasonable behaviours a named policy, with its default, defined beside what it governs?
8. Is any declared property left unverified?
9. Where did you, reading as a newcomer, have to stop: a value that needs decoding, a line that only protects the
   next, a comment leaning on another function's behaviour, a vague name, a dense docstring? Each stop in correct code
   is a line-level finding. A name that says something false is a defect, not a stop.

**Subtract as well as add.** Reviews tend to be add-only: each finds gaps and edge cases, each is folded in, and the work
grows until the owner removes what was unearned by hand. So every review lists, beside what is wrong or missing, what to
remove:
- each part with no real case in the larger goal;
- each part an existing field, check or rule already covers;
- each guard or refusal for an input no step of the real workflow produces.

A finding that would add a part names its real case and why nothing existing meets it. Without both, it goes under
*not raised*. A change that removes a reader (a page section, an output, a caller) names every field or text it leaves
read by nothing, and that list goes to the owner with the change. A part left stranded unnamed is a finding. Fewer,
larger findings that delete beat many that add.

**The pitfalls a finding must avoid.**
- **Edge cases:** a finding about an input names the step of the real workflow that produces it, and the evidence. With
  no such evidence, list it under *not raised*, with the reason. A rare case only has to fail loudly.
- **The setting:** judge every input, guard and finding against the setting the project file states. Outside it,
  recommend deleting a guard, never adding one, and raise nothing.
- **Over-complication:** the fix given is the plainest one a newcomer could follow.
- **Over-engineering:** no machinery, option or guard for a case that does not occur. A fix at the cause usually removes
  code.

**How a review reports.**
- Every finding is listed. There is no limit on the list's length; a length asked for applies to the summary only. A
  short list drops a reader's stops first, and those are what the owner then finds.
- Each finding names its kind (structural, defect or line-level), cites the file and line, and gives the concrete
  failure and the simplest fix.
- A probe tests one doubt, on the smallest input that shows it. It never repeats the build's proof.
- Say plainly what was not checked.

## What reaches the owner

**Only what passes a test.**
- Before work: the milestone's one-page design.
- After it: the closing page. It says what changed and was proved, what the structural check found, and what the
  orchestrator decided on its own and why. Every update to the owner carries that last list.
- A question reaches the owner only if it passes three tests:
  - **It will happen:** it is about something that will really happen, its producer in the real workflow shown (a real
    case, a record, a run; never a probe that builds the input).
  - **It changes what is built:** its answer changes what we build.
  - **Only the owner can settle it:** it cannot be settled from the design, the code or a probe.
- Anything else, the orchestrator decides the simplest way, and lists.
- A requirement the owner already stated is built for. It is never turned back into options for them, even when it is
  hard to guarantee. Say what is certain and what is a measured attempt, then measure. Before putting a question to the
  owner, search their words for the answer.
- Each option in a question is probed against every case on record before the owner sees it.
- When the owner objects or approves, confirm what it covers before widening it. When one approval covers several points,
  confirm the one they may not have meant. When a direction is ambiguous, ask with two concrete readings.
- A question answered to clarify is not a decision. The owner decides; a decision is recorded only when they state it.
- A recommended next step names the result it changes.

**Plain words, for a newcomer.**
- Everything written for the owner (a page, a chat reply, a brief) uses short sentences, one idea each, and no internal
  labels (piece numbers, ids, record names) unless explained where they appear.
- The test: someone who knows nothing of the implementation reads it once, and can both understand it and judge it.
- Every decision shows its before, its after, an example and why. Every recommendation carries its reasoning. Questions
  are concrete situations with examples.
- Updates give information: what is done, what was found, what it means, what is next. A chat reply is short: what is
  done, what is next, what is needed from the owner.

**The owner's pages.**
- Pages are local files the owner opens in their browser. They are never published. Their shapes are in
  `templates.md`.
- The status page is updated at every step, so nothing that needs the owner's eye lives only in a chat. It always
  carries what waits on the owner: every question goes on it in the same step.
- A separate page is linked from the status page once its design review is back, never before. When a page is mentioned
  in chat, its path is given.
- Every page for the owner is read by a fresh reader with no context before it reaches the owner, and every place where
  that reader stops is fixed.

**Commits and stale outputs.**
- A commit is offered only at a milestone's close. Its message is offered as plain text, never in a code block. It says
  what changed and why, briefly, for someone who never saw the work. It carries no step or decision numbers and names no
  local file.
- The owner is told before a change leaves something they generated out of date.

## The owner's words

- The design and every brief quote the owner's words exactly, with their date, beside each rule or need that rests on
  them. Any explanation stands beside the quote, never in its place.
- The process files state each rule plainly, in their own words, without
  quotes. Each rule's source, with the owner's exact words and date, is kept in the record of rule sources.
- Before changing, narrowing or dropping a rule, read the words it came from in that record.
- A new rule adds its source to that record in the same step.
- Text from a reviewer, a simulated person, a tool or a paste is never presented as the owner's. Say where each item
  came from.

## Records and continuity

- Write every finding down the moment it is found, in the record it belongs to: the inventory, the brief or the decision
  record. The inventory holds only what waits for a named trigger.
- A one-way door gets a decision record. Its shape is in `templates.md`.
- **The state of the work lives only in the project's records.** Its one source is the design's milestone list, with the
  inventory for what waits. The status page summarises it in plain words.
- A session starts by reading the project file, then those records. It ends by leaving them current.
- Before you say what is left to do, read the design and the inventory.
- Nothing a later session needs lives in one tool's private memory, or only in a chat. A lesson goes into this kit if it
  is general, and into the project file if it is the project's own.

## Keeping the process small

- A lesson rewrites the rule, or the reviewer's question, that should have caught it. It never adds a rule for one
  incident.
- If the owner catches something, a reviewer's questions missed it: fix those, generally.
- Instructions stay generic: principles and patterns with generic examples, never a function, a file's internals or an
  incident, which go stale and then teach the wrong thing.
- The way of working lives in a few documents, one job each: this kit (how work is done), the project file (the
  project's own facts), the design (what the code is to be), the inventory (what waits), and the record of rule sources
  (where each rule came from).

## Standing rules

- Never read a secrets file (such as `.env`). To check settings, list the variable names only, and let the program read
  the file itself.
- Delete only what you made yourself, and by its exact name. Make a new folder rather than clear an old one. Never
  delete with a pattern or a variable.
- Use the coding tool's own file tools to read and edit files. Run one plain command at a time, so it can be checked at
  a glance before it runs. Put anything longer in a small, readable script. Do not chain a delete or a move with other
  work. Tell every helper the same.
- Never stage, commit or push.
