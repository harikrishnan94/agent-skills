# Contracts

Both phases of `clean-change` work from this text. A phase 1 subagent needs
*What a contract is* and *Phase 1: record*. A phase 2 subagent needs all of
it.

## What a contract is

A contract is a property that one piece of code gives and another relies on.
The code is correct only while both sides keep it. A reviewer checks a change
by checking its contracts, so each one should be stated once, owned by one
unit, and checkable in one place.

Look for these kinds. One contract can be of several kinds.

| Kind | What to look for |
|---|---|
| Agreement | Two pieces of code that must compute the same thing: a writer and a reader, an encoder and a decoder, a key derived on insert and on lookup, a size computed in two places, a list of cases repeated in two files. |
| Layout or format | The shape of data that other code depends on: a bit or byte layout, an order, a serialized form, a key format. Arithmetic outside the type that repeats its layout depends on it. |
| Protocol | Steps in several units that must happen in an order: who starts, what each step expects from the one before, and how it ends. |
| Hand-over | The change switches off, defers or replaces something that works at `<base>`, because a new path will do the job. Record what is taken over and every exit of the new path: done, declined, not chosen, unsupported, failed, a limit reached, size zero, cancelled. |
| Rule | Which inputs take which path: an eligibility rule, a list of supported types or modes, a threshold, a cost rule. Record its inputs, its constants and every place that tests a part of it. |
| Precondition and error | What a callee requires, what it does otherwise (throws, asserts, returns a default), and the callers that avoid that with a check of their own. |
| Bound | Memory or work that grows with the input: its peak, and the limit that holds it down (a setting, a budget, a cap). |
| Lifetime and mutation | What must outlive what, what must not change while another unit reads it, and which phase of the run guarantees that. |
| Concurrency | Which state several threads touch, under which lock or by which argument without one, and what a reader may see in the middle of an update. |
| Surface | What a user or another program sees: a setting and its documentation, a default, a metric or event, `EXPLAIN` or log text, an error message, a file format, an API. Record the name the change uses for each concept, and each outcome an event or a status stands for. |

A contract is often unstated, and a needed one can be missing. Record both:

- **Unstated:** the code keeps it and other code relies on it, but no
  comment, type or assertion says so. Record it with the lines that show it.
- **Missing:** the code needs it and nothing provides it. Memory grows with
  the input and nothing limits it. A hand-over has an exit that nothing
  handles. A callee fails on a case that no caller is seen to exclude. Record
  what is needed and why.

Not a contract: what one function does with its own locals, style, and a
fact only one function uses.

## Phase 1: record

You record contracts. You judge nothing: not whether a contract holds, not
whether the code is good, not what to change. Other agents review the change
from your record, so a contract you leave out is not reviewed.

Read every hunk of your files at `<head>`, and at `<base>` for files the
change edits. Follow a call or an include into other files only as far as
you need to say what your files give or rely on.

Record every contract that your files:

- **define:** they give the property, or hold most of it;
- **rely on:** they are correct only if code elsewhere keeps it;
- **change:** the property existed at `<base>`, and the change alters,
  weakens, extends or goes around it. Say what `<base>` gave.

One entry per contract, in this form:

```text
### <short name>
- Statement: the property in one or two present-tense sentences, exact
  enough that a reviewer could test it. No judgment words.
- Kind: from the table.
- Role of these files: defines | relies on | changes (at base: ...)
- Stated at: `file:line` with the words quoted | unstated | missing
- Kept by: the code that makes it true, `file:line` each. For a protocol or
  a hand-over, every step and every exit with its `file:line`.
- Checked by: an assertion, a type or a test, `file:line` | nothing found
- Relied on by: `file:line` each, in your files and outside them
- Parts elsewhere: other files that state, compute or test a part of it
- If broken: what a user or a caller would see
```

After the entries, return two lists:

- **Terms:** every name the change gives the feature or one of its parts in
  your files, in code (types, functions, files) and where users see it
  (settings, events, `EXPLAIN` text, messages). One line each, with what it
  names.
- **Open ends:** what your files rely on whose source you did not find, and
  places where you could not tell which contract applies.

A few hundred changed lines usually hold five to fifteen contracts. One
complete entry is worth more than three vague ones.

## Phase 2: check

The ledger was written by other agents, each from a part of the change. An
entry can be wrong or incomplete. Check each one against the code, and add a
contract the ledger lacks.

For each contract assigned to you, answer these questions in order. Every
answer needs evidence: `file:line` at `<head>`, and at `<base>` where the
change replaces something.

1. **Is it right?** Trace it through the code on every path, not only the
   main one. Take each exit of a hand-over and each branch of a rule in
   turn. Try the extremes: zero, one, the largest input, a type or mode the
   rule does not list, two threads at the worst moment, a caller that stops
   halfway. Where the change takes over something that works at `<base>`,
   compare each path with what `<base>` does on it: no input may be worse
   off than at `<base>` because the new path declined, failed or was not
   chosen. A contract is **broken** when you can name the path or the
   input and follow it, step by step with `file:line`, to the wrong, lost
   or unbounded result. If you cannot finish the trace, report a
   **question** that names the missing step. Otherwise it **holds**.
2. **Is it stated where it is defined?** The statement belongs in the code
   of the unit that gives the property, as a guarantee of that unit. A
   statement that exists only in the PR text, in a review reply or in a
   comment at one consumer is missing from the code. A statement that
   quotes a formula, a name or a list must match the code.
3. **Who owns it?** One unit should define the property and hold the
   operations that depend on it, so that a reviewer checks the contract by
   reading that unit alone. List every file where a part of it lives. When
   consumers repeat its arithmetic, copy its list of cases, or each test a
   piece of its rule, name the owner and what moves into it.
4. **What checks it?** An assertion, a type or a test should fail when the
   contract breaks. Look for: code that is correct only because of a fact
   held elsewhere, with no assertion at the place that depends on it; a
   protocol or a hand-over with no check that every item ends in exactly
   one outcome; a property that only whole-system tests exercise, by
   chance (two implementations that must agree, a rule at its edges, a
   result that must not depend on timing or on the number of threads). Name the assertion or the unit test, with the fake input it
   needs. A project's preference for end-to-end tests does not cover a
   property those tests cannot isolate.
5. **Is the abstraction that carries it sound and concise?** Each new type,
   field, flag, parameter and name has one meaning, and an invalid state is
   hard to build. Look for: "absent" encoded as zero or an empty value;
   fields that are valid only together and are not one optional group; a
   boolean that selects a policy; one event, status or name for several
   outcomes; several names for one concept across code, files, settings,
   events and messages; a concept wider than its one use; documentation
   for users that describes implementation steps instead of what the user
   controls and sees.
6. **Is it in the right component and layer?** Dependencies point one way,
   and a unit knows only what its job needs. Look for: an include or import
   of another component's internals; a unit that takes a concrete class and
   uses a few of its members; context read through a global or a
   thread-local where a parameter would do; a rule, a constant, a type list
   or a size computation inside a unit whose job is to connect others; a
   decision made later than the point where its facts are known.
7. **Is there a simpler design?** The solution is open. Ask whether another
   design would make this contract unnecessary or smaller: fewer exits, one
   mechanism instead of two, a decision made before the hand-over, an
   existing facility of the repository. Propose the simpler alternative
   wherever one exists, with what it removes and what it costs.

Return one entry per contract:

```text
### <id> <short name>: holds | broken | question
- Trace: the paths you followed, `file:line` each; for broken, the path or
  input and the result.
- Findings: each as what is wrong, where (`file:line`), the question above
  it answers, and the change you propose: what moves where, the assertion
  or test to add, the simpler design. Sketch a new interface in a few
  lines when the proposal needs one.
- Decision for the author: a choice the code owner must make, with the
  options.
```
