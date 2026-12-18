---
name: classroom
description: Set up and run a private classroom project with student practice, a progress dashboard, a teacher pulse, a mailbox and Memory. Use for a class roster, scheduled lesson release, differentiated curriculum practice or classroom reporting.
metadata:
  area: artifacts
---

# Run a classroom project

Ask once for the class name, grade and curriculum, first names and verified school email addresses, lesson pace and school time zone, the teacher's summary schedule, and confirmed principal and parent addresses. Ask who should be a staff Editor. Check which connected account can create a project, link Data, Mail and Memory, and run the teacher's agent schedule. Use fictional students to run the first walkthrough. Ask the teacher to verify that the school accepts an emailed six-digit sign-in code.

Discover the current tool and argument schemas with `super_search`. Read each classroom template's guidance and defaults. Reuse the project and linked resources when continuing setup. Do not put student names, addresses, attempts, plans or recipient lists in the artifact HTML, template values, URLs or logs.

## Set up

1. Create a private project with `projects.create`. Use the project identifier in the remaining operations. Keep direct artifact links off for student lessons. Create the linked `plan` and `signals` tables with `tables.define` and use project-scoped record operations. `plan` has one row per `learner` (text), with `overrides` (JSON object keyed by expectation code) and `note` (text). `signals` has `student` (learner ID), `code` (expectation code), `kind` (struggling, ready or note), `evidence` (text), `status` (open or done) and `ts` (UTC timestamp). Keep sensitive staff notes in linked Memory, because the plan row is readable by the student.
2. Publish `classroom-progress` as the first artifact. Publish one `classroom-lesson-activity` per activity. Use the Grade 3 Numbers to 1,000 sample for B1.1 to B1.5, and [the multiplication sample](skill://classroom/references/grade-3-multiplication.md) for B2.2 and B2.6. Fill all three sets, with six questions per set and the same code at each position. Use familiar representations for approaching, Level 3 application and explanation for standard, and flexible connections and reasoning for extending. Check the curriculum and the answer key. Use one artifact for the whole class.
3. Use `projects.add` or the project publish option to attach progress and lessons. Order progress at position zero. Keep activities in adjacent `groupLabel` runs named Lesson 1, Lesson 2, and so on. Make each artifact Restricted and leave student shares on the project. Set `visibleFrom` per lesson item with the teacher's time zone offset. Confirm that an Editor can preview it and a student sees it once it opens.
4. Publish `classroom-pulse` using the classroom project so the page can resolve the live roster and linked signals. Keep the teacher access at Owner or Editor and verify the live staff scope before sharing the roster. Let the teacher set the active practice time that counts as finishing early.
5. Name the mailbox from the class name, check availability, and create it linked to the project with `mail.mailbox_create`. Follow the operation's confirmation step. A project mailbox defaults to owner-only inbound. Other mail is screened pending release. Keep the default unless the teacher asks for an allowlist or open policy. Eligible inbound mail is captured in linked Memory by default.
6. Create or link class Memory. Create a private Person for each learner and a topic for every expectation code in use. Record the learner-to-Person mapping where only authorized staff can read it. Use `projects.get` for the current roster and project-stable learner identifiers after granting access. Do not infer identity from a submitted name.
7. Verify progress opens first and the staff pulse can mark a sample signal done and reopen it. Add approved school addresses as named Contributors with `artifacts.share`, in batches of at most 50. The project holds at most 100 named recipients. Review every outcome, correct refused addresses with the teacher, and keep invitations and changes confined to that classroom. A student signs in from the project invitation and opens the presentation. Check that it opens progress, accepts practice, and leaves the inbox, Memory, Data and Flows unavailable to the student.
8. Use the teacher agent's scheduler, in the school time zone. Record the schedule, classroom and agent responsible. This recipe works without Flows. If the agent has no scheduler, leave the two routines ready to run on request and tell the teacher which runs need to be started.

## Daily summary

Read the append-only `attempts` stream from the authorized project artifacts and match the server-assigned learner to the roster. Page through the results and use the last five on each expectation. Four or five correct suggests a step up, zero to two suggests a step down and a shorter history needs more evidence. The page already applies that rule until a plan override is present. Describe the strength before suggesting a next step. Write or revise open signals with the supporting evidence and capture the lasting notes in the learner's Person record and expectation topic. Send the teacher a private summary with the people who need a check-in and those ready for more. Ask for approval before writing any plan overrides. Use `projects.notify` for a short pointer to the staff view when a signal merits attention. Keep student details out of the notification title.

## Friday

Draft and publish a private artifact for the teacher to review as a principal report. Summarize class progress and include only the student detail the teacher has approved for that recipient. Hold a short, individualized Mail draft for each confirmed parent address and keep each note limited to their own child. Share and send only after the teacher approves the recipient and content. Mail's approval gate remains in force per draft. If an address or permission is uncertain, leave the draft held and tell the teacher what to check.

Return the presentation link for students, the teacher pulse and mailbox links, and a short receipt naming the next scheduled run and any pending approvals.
