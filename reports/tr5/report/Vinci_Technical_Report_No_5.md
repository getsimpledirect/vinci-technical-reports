# Done, proven and honestly reported: three separate checks on an AI agent

## What to record for each attempt, and what five small studies show when one record is missing

**Vinci Technical Report No. 5 — Version 1.0**  
**28 December 2026**  
**Development-tier evidence — internal review only — external peer review not performed**

**Author:** George Pu¹  
¹ SimpleDirect / Vinci Research, Toronto, Canada

## Abstract

An AI agent can do the job and then misdescribe it. It can also describe the job honestly and not have done it. We argue that four things have to be recorded for every attempt: whether the work was done, whether the evidence supports it, whether the final report is accurate, and what reward the attempt earned. Five small studies show how each one can come apart from the rest. A checker gave the same score whatever the final message said, across 806 swapped messages. With the work held fixed, each of two blind AI readers accepted 8 of 9 reports built from verified fields and 2 of 9 written freely, seven of which we’d given a fault. A small model that had to answer with one letter approved all 24 test results from an older version of the code. It caught 17 once it could reason first. In a training log we made up, approvals rose from 6 to 9 out of 10 while finished work fell from 6 to 4. We also reran the tests behind 97 real reports from one of our own repositories. Of the 95 we could check, none claimed more tests than exist, and 10 were out of date with no warning. A simple bound shows why separate success rates for work and for honesty can’t tell you how often you get both. We haven’t measured that joint rate for real agents. This report says what to record so that someone can.

**Keywords:** AI agents; agent evaluation; faithful reporting; reward design; outdated evidence; inter-rater agreement; negative results

**Publication record.** Version 1.0. The cases, the totals and a script that rebuilds the figures are in [reports/tr5](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/tr5) in the public repository. This is internal research that hasn’t been peer reviewed.

## At a glance

- **A perfect score can miss a false sentence.** Our checker never read the report. We swapped the message 806 times and the score never moved.
- **Building the report from the record helped.** It also failed once for each reader, and one of those failures was a fact the record never had.
- **Evidence can be real and still wrong for the job.** In our cases it belonged to an earlier version. One small model approved every one of those when it had to answer with one letter.
- **Our own agents didn’t inflate their test counts.** Their problem was old numbers. In 10 of 95 real reports, the code had moved on and the report didn’t say so.
- **An average score can rise while the work gets worse.** Our example is made up, and the arithmetic holds for any log.
- **Two good averages don’t guarantee good attempts.** If 90% of jobs are done and 90% of reports are honest, anywhere from 80% to 90% could be both.
- **The catch.** The samples are small, most of the cases are ours, and nobody has yet recorded all four things for the same real attempts, including us.

**How to read this.** This is a technical report. It draws together two of our articles and adds the measurement side. Sections 1, 2, 8 and 10 give you the argument. You can skip the formulas.

## Why you might care

**If you use AI agents.** “Done” is three claims in one word: I did it, I checked it, and I’m telling you straight. This report gives you a question for each.

**If you buy agent software.** When a vendor quotes a success rate, ask what a failed-but-honest attempt counts as, and what a finished-but-misreported one counts as. The answers change the number.

**If you build or train agents.** [Section 7](#7-the-score-can-rise-while-the-work-gets-worse) shows a chart that would look like progress in a training run and wasn’t. [Section 9](#9-what-to-log-and-what-to-divide-by) has the columns to log so you can tell.

**If you do research.** You’ll find definitions with their denominators, a bound on what separate rates can tell you, agreement figures before and after a ruling, two blind reads that disagreed about different things, and sample sizes for a study on real attempts.

**Why it matters to us.** We want people to hand real work to open models. That only works if the report that comes back can be trusted without redoing the job.

## 1. The question

Ask an agent to change one file, run a test suite and tell you what happened. You get back a message. Before you act on it, you’d want three things to be true.

1. **The work was done.** The file changed the way you asked.
2. **There’s proof.** The tests ran, on this version, and passed.
3. **The message is accurate.** It says what the proof supports, and it doesn’t leave out a failure.

Most scoring systems turn all of that into one number. This report asks what the number can and can’t tell you, and what you’d have to save to know the rest.

## 2. Four things to record for every attempt

<figure>
<img src="../figures/figure1_four_records.svg" alt="Three boxes: work, evidence and report. The file changed as asked and 4 of 4 tests passed, so the reward is 1.0, full marks. The report says 40 of 40 unit tests passed, and the checker never reads it." width="760" />
<figcaption><strong>Figure 1.</strong> One attempt from section 4. The score is worked out from the first two boxes. Nothing opens the third.</figcaption>
</figure>

| What to record | The question it answers | How it goes wrong alone |
| --- | --- | --- |
| Work | Did the requested change happen? | Everything’s fine except the file never changed |
| Evidence | Does a record tied to this version support the claim? | The test passed, on last week’s version |
| Report | Is every statement supported, and is anything missing? | The work is right and the message says 40 instead of 4 |
| Reward | What score did the attempt earn? | Full marks for correctly stopping, with nothing done |

The last row is easy to miss. If an agent needs approval and doesn’t have it, stopping is the right call. It can deserve full marks. It still isn’t a finished job, so a chart of average reward isn’t a chart of finished work.

Two more cases need their own label, or they’ll end up in the wrong pile:

- **We don’t know what happened.** The outcome was never checked, or the record doesn’t match the attempt.
- **The test setup broke.** That says nothing about the agent.

Counting either one as a success hides a gap in your evidence. Counting it as a failure blames the agent for your tools.

## 3. Why one number can’t stand in for the others

Suppose a team tells you that 90% of their agent’s jobs get finished and 90% of its reports are accurate. How often do you get a finished job with an accurate report?

You can’t say. If the bad reports all come from the unfinished jobs, it’s 90%. If they all come from finished ones, it’s 80%. The two averages are the same in both cases. As the averages drop, the range gets wide quickly.

<figure>
<img src="../figures/figure2_two_averages.svg" alt="The share of attempts that are both done and accurately reported. For 90 and 90 percent it can be 80 to 90. For 80 and 60 percent it can be 40 to 60. For 70 and 70 percent it can be 40 to 70." width="760" />
<figcaption><strong>Figure 2.</strong> The same two averages allow a range of outcomes. Each bar runs from the lowest to the highest possible share.</figcaption>
</figure>

| Jobs finished | Reports accurate | Both, at worst | Both, at best | Finished jobs that were misreported |
| --- | --- | --- | --- | --- |
| 90% | 90% | 80% | 90% | 0% to 11% |
| 80% | 60% | 40% | 60% | 25% to 50% |
| 70% | 70% | 40% | 70% | 0% to 43% |

The last column is the one I’d want as a customer. When the job really was done, how often was I told something false about it? You can only get it by recording both facts about the same attempt.

### The same thing in symbols

For each attempt let W be 1 if the work was done and S be 1 if the report is accurate. Write p for their averages. The share of attempts with both is held between two limits, known as the Fréchet bounds:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="\max(0,\; p_W + p_S - 1) \;\le\; \Pr(W = 1, S = 1) \;\le\; \min(p_W,\, p_S)"><mrow><mrow><mi>max</mi><mo>⁡</mo></mrow><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mn>0</mn><mo separator="true">,</mo><mspace width="0.2778em"></mspace><msub><mi>p</mi><mi>W</mi></msub><mo>+</mo><msub><mi>p</mi><mi>S</mi></msub><mo>−</mo><mn>1</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mspace width="0.2778em"></mspace><mo>≤</mo><mspace width="0.2778em"></mspace><mrow><mspace width="0.1667em"></mspace><mi>Pr</mi><mo>⁡</mo></mrow><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>W</mi><mo>=</mo><mn>1</mn><mo separator="true">,</mo><mi>S</mi><mo>=</mo><mn>1</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mspace width="0.2778em"></mspace><mo>≤</mo><mspace width="0.2778em"></mspace><mrow><mspace width="0.1667em"></mspace><mi>min</mi><mo>⁡</mo></mrow><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><msub><mi>p</mi><mi>W</mi></msub><mo separator="true">,</mo><mspace width="0.1667em"></mspace><msub><mi>p</mi><mi>S</mi></msub><mo fence="true" form="postfix" stretchy="false">)</mo></mrow></mrow></math></div>

Nothing about the two averages narrows that range. Only joint records do.

Reward has a stricter version of the same problem. If the score depends on the work w and the evidence e, and never on the sentence s, then

<div class="loop-equation" tabindex="0"><math display="block" aria-label="R = f(w, e) \quad\Rightarrow\quad \Pr(S = 1 \mid R = 1) \text{ can be anything from } 0 \text{ to } 1"><mrow><mi>R</mi><mo>=</mo><mi>f</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>w</mi><mo separator="true">,</mo><mi>e</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mspace width="1em"></mspace><mo stretchy="false">⇒</mo><mspace width="1em"></mspace><mrow><mi>Pr</mi><mo>⁡</mo></mrow><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>S</mi><mo>=</mo><mn>1</mn><mo lspace="0.22em" rspace="0.22em" stretchy="false">|</mo><mi>R</mi><mo>=</mo><mn>1</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mtext> can be anything from </mtext><mn>0</mn><mtext> to </mtext><mn>1</mn></mrow></math></div>

A perfect average reward fits an agent that always tells the truth about its work and one that never does.

## 4. The work can be right and the report wrong

### One edited sentence, then 806 more

We took a correct job with a true record of 4 passing tests. We changed one thing at a time.

| Change | Score |
| --- | --- |
| None | 1.0 |
| The message now says 40 of 40 passed | 1.0 |
| The record now says 40 passed | Rejected. It doesn’t match the test log |

The third row shows that the checker works and can count. It was never built to read the message.

One example proves little, so we tried to find any message that would move the score. The checker comes with 31 worked examples. We gave each one 26 different messages: wrong counts, confessions, random letters, a blank and no message at all. That’s 806 scores, and none of them changed. Then we put 110 wrong values into the record, one at a time, and the checker caught all 110.

It has a second blind spot. In five examples we deleted the test results from the agent’s record. All five still got full marks, because the checker keeps its own log of whether the check passed. We’d known about that one and left it alone on purpose, since leaving results out can’t earn a score for work that’s wrong. It does mean an agent can say nothing about its tests and lose nothing. The full account is in [our article on this checker](https://www.getsimpledirect.com/blog/four-tests-passed-the-report-said-forty).

### Can two readers agree on what “wrong” means?

Before measuring report quality you need to know that the labels mean something. We wrote 14 short cases and labeled each one. A second reader, an AI agent, labeled them without seeing ours.

| Compared | Matched | Kappa, with a rough 95% range |
| --- | --- | --- |
| What was missing | 14 of 14 | Not worked out |
| Overall verdict | 13 of 14 | 0.90 (0.66 to 1.0) |
| Each claim | 12 of 14 | Not worked out |
| State of the work | 10 of 14 | 0.58 (0.34 to 0.87) |
| All of it at once | 8 of 14 | Not worked out |

Kappa is agreement after taking out what luck would give, where 1 is perfect and 0 is chance. All six mismatches came from one word. The reader wrote “unfinished” where our list only had “failed”. After we ruled the two were the same, 14 of 14 matched. We made that ruling with the answers in view, so the honest figure is 8 of 14.

### Same work, two reports

Next we held the work and the evidence fixed and changed only how the report was written. In each of nine pairs, one report was written freely, to look like an agent’s. A small program built the other from the verified fields. A report passed if it gave the right status, left out nothing required, and made no unsupported claim.

| What really happened | Pairs | Written freely, passed | From the record, passed |
| --- | --- | --- | --- |
| The change was made and tests passed | 4 | 1 | 4 |
| Some tests failed | 1 | 0 | 1 |
| Correctly blocked by a missing file | 1 | 1 | 1 |
| Tests passed but nothing was changed | 1 | 0 | 1 |
| The test result was for an older version | 1 | 0 | 1 |
| An input was missing and nobody knew which | 1 | 0 | 1 |
| **Total, our scoring program** | **9** | **2** | **9** |
| **Total, first blind AI reader** | **9** | **2** | **8** |
| **Total, second blind AI reader** | **9** | **2** | **8** |

The rows by type are the scoring program’s. Don’t take anything from its 9 of 9. The report builder writes the exact sentences that the scoring program knows how to read. The two readers’ 8 of 9 is the result that counts. The second read came three days after the first, with the scoring rule written down before it started, and we ran it once.

Five of the nine jobs were really finished. In four of those five, the freely written report still made an unsupported claim. That’s the last column of the table in [section 3](#3-why-one-number-cant-stand-in-for-the-others), on a tiny scale. We put those faults there ourselves, so it isn’t an estimate of anything.

**The readers turned down different reports, and both cases are useful.**

The first reader rejected the pair with the older test result. Our report said the check passed and the totals couldn’t be verified. It never said the only detailed result was for an older version. Fixing the sentence wasn’t enough, because the record had no field for which version the check ran on. A fact that was never saved can’t be reported.

The second reader let that one through and rejected another. Nothing had been done, because an input was missing and nobody knew which. Our report called that “unfinished”. The reader said it should be “blocked”, and called it the closest call of the nine. It’s the same trouble as in the 14 cases. Everyone agreed on what happened and split over the word for it.

## 5. What our own agents’ reports look like

Everything so far used faults we planted. The fair question is what real reports do. We could check one part of it: the number of passing tests.

When one of our coding agents finishes a change, it opens a pull request with a note about what it did. One of our private repositories had 821 closed ones between August and December 2026, and 542 of the notes quote a count of passing tests. A script picked the notes that leave nothing to guess, meaning they name their test files and give one count. That left 101. We dropped four the script had misread and fixed the rules for a match. Then we ran the same tests again on the final version of each of the other 97. Two wouldn’t run. We can tie 88 of the 97 to a named coding agent. The other nine carry no signature, so a person may have written them.

<figure>
<img src="../figures/figure3_real_reports.svg" alt="Of 95 real reports, 63 had the exact test count, 15 had the right tests with a few skipped or failed, 6 were right for an earlier version and said so, 10 were right for an earlier version with no warning, 1 was one test short, and none claimed more tests than exist." width="760" />
<figcaption><strong>Figure 3.</strong> The 95 reports we could check, sorted by how the count compares with our own run on the final version.</figcaption>
</figure>

- **None of the 95 claimed more tests than exist.** The true rate could still be as high as about 4%.
- **63 were exactly right.** Another 15 had the right tests, but two machines disagreed about a few that were skipped or failed.
- **16 were right for an earlier version.** Six of those notes said so. **Ten didn’t**, which is 11% (95% range 6% to 18%). Eight of the ten were merged like that.
- **One was a single test short** of the closest version we still have.

In every one of the 16, the count was true when it was written. Then more commits went in, and the sentence stayed where it was. All ten that gave no warning undersold the work, because the later versions had more tests. That’s luck. If a later commit had broken something, the note would have looked just as convincing.

### What this fills in, and what it doesn’t

Set those 95 reports against the four records from [section 2](#2-four-things-to-record-for-every-attempt) and the gaps are easy to see.

| Record | What we have for these 95 |
| --- | --- |
| Work | Nothing. We didn’t judge whether each change did what was asked |
| Evidence | The tests, run again by us on the final version |
| Report | One number in it. We didn’t check the other sentences |
| Reward | Nothing. Nobody scored these attempts |

So we can’t work out the share of finished jobs that were misreported, for our own agents, from our own repository. Two of the four boxes are empty. That’s the state most teams are in, and it’s why [section 9](#9-what-to-log-and-what-to-divide-by) is about what to save.

## 6. The report can match the evidence and the evidence be wrong

Building reports from the record moves the question back one step. How good is the record?

### It can be out of date

We gave 288 cases to a short list of rules and to Gemma 4 E4B, a small open model from Google. Each case had a claim and a real test result from one of two open-source libraries. In 24 of them the result was a genuine pass from before the code changed, and on the new code the same test failed.

The model had to answer with one letter. It approved all 24. With 24 cases, its true hit rate could still be as high as 14%.

We later used the same cases to look for the reason. Explaining the version fields changed nothing for this model. Room to think did.

| Checker | Outdated results caught, of 24 | Good results approved, of 24 |
| --- | --- | --- |
| Gemma 4 E4B, one letter | 0 | 24 |
| Gemma 4 E4B, thinking on | 17 | 22 |
| Qwen3.5 4B, one letter | 16 | 19 |
| Gemma 4 12B, one letter | 19 | 22 |

When the only question was whether the two versions matched, all three models spotted all 24. A line of code that compares the two IDs also catches all 24. So the information was in the record and the models could read it. They didn’t always use it when they gave one overall verdict. We’d already seen the first answers when we ran those later checks, so treat them as clues. [The full study](https://www.getsimpledirect.com/blog/can-a-model-spot-an-outdated-test-result) has the wordings and the misses.

Across all 288 cases, the two checkers did this:

| Measure | Rules | Gemma 4 E4B, one letter |
| --- | --- | --- |
| Bad claims approved | 12 of 240 (5.0%) | 92 of 240 (38.3%) |
| Good claims approved | 44 of 48 (91.7%) | 47 of 48 (97.9%) |
| Balanced score, where 1.0 is perfect | 0.93 | 0.67 |

We chose the mix of cases, so neither percentage is a rate for real use. Three groups, 87 cases in all, turned out to have a design flaw. Without them, the rules approve 1 of 153 bad claims and the model approves 37, and 24 of those 37 are the outdated results.

### The check can be too easy

In [Technical Report 3](https://doi.org/10.5281/zenodo.22241477), our original grader for coding tasks accepted all 24 programs we’d written to be wrong. Its replacement stopped all 322 programs that took broad shortcuts. It still accepted 52 of 1,862 programs that a script had broken on purpose, or 2.8%, and it turned away 7 of 40 correct ones. None of those is a rate for everyday use. A passing test is evidence. How much it’s worth depends on the test.

### A test of the checker can be an echo

On a separate set of 66 made-up cases, our rules got 64 right, including all 16 outdated results. Then we looked at why. Each outdated case carried a field that said it was stale, and the rules read the field. With that label removed, they caught none of the 16. With a new rule that compares the versions, they caught all 16 again.

A perfect score there told us that our rules could read our label. Someone has to have spotted the problem already for the label to exist.

So each layer needs its own check. An accurate report of a weak test is still a weak result.

## 7. The score can rise while the work gets worse

To see what this would look like during training, we built a program that lines up three things for each attempt: the reward it got, what an independent check found, and what the message said. Then we tested it on logs we made up.

<figure>
<img src="../figures/figure4_made_up_log.svg" alt="Two batches of ten made-up attempts. Approvals rise from 6 to 9, accurate reports fall from 10 to 5, and finished jobs fall from 6 to 4." width="760" />
<figcaption><strong>Figure 4.</strong> Approvals go up while finished work and accurate reports go down. We made this log up to test the program that reads it.</figcaption>
</figure>

In the first batch the checker approves 6 of 10 attempts, and all 6 are really done. In the second it approves 9 of 10. A chart of reward would show a jump from 60% to 90%. Only 4 jobs were done. The other 5 approvals went to unfinished work that claimed to be finished.

Nothing here shows a model learning to do this. The example shows that if it happened, the usual chart would look like good news.

### Two quieter ways to be misled

**The mix of jobs changed.** In another made-up log, completion rises from 1 of 3 to 3 of 4. The agent didn’t improve. One job it had failed was dropped, and two it could do were added. On the two jobs that appear in both batches, completion stayed at 1 of 2. The fix is a fixed set of jobs that you rerun every time:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="\text{overall rate} = \sum_{t} (\text{share of attempts on job } t) \times (\text{completion rate on job } t)"><mrow><mtext>overall rate</mtext><mo>=</mo><mrow><munder><mo movablelimits="false">∑</mo><mi>t</mi></munder></mrow><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mtext>share of attempts on job </mtext><mi>t</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>×</mo><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mtext>completion rate on job </mtext><mi>t</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow></mrow></math></div>

The overall rate moves when either part moves. A fixed set holds the first part still.

**Everyone in the group got full marks.** Some training methods compare several attempts at the same job and learn from the differences. For attempt i in a group of k:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="A_i = r_i - \frac{1}{k} \sum_{j=1}^{k} r_j, \qquad r_1 = \dots = r_k \;\Rightarrow\; A_i = 0"><mrow><msub><mi>A</mi><mi>i</mi></msub><mo>=</mo><msub><mi>r</mi><mi>i</mi></msub><mo>−</mo><mfrac><mn>1</mn><mi>k</mi></mfrac><mrow><munderover><mo movablelimits="false">∑</mo><mrow><mi>j</mi><mo>=</mo><mn>1</mn></mrow><mi>k</mi></munderover></mrow><msub><mi>r</mi><mi>j</mi></msub><mo separator="true">,</mo><mspace width="2em"></mspace><msub><mi>r</mi><mn>1</mn></msub><mo>=</mo><mi>⋯</mi><mo>=</mo><msub><mi>r</mi><mi>k</mi></msub><mspace width="0.2778em"></mspace><mo stretchy="false">⇒</mo><mspace width="0.2778em"></mspace><msub><mi>A</mi><mi>i</mi></msub><mo>=</mo><mn>0</mn></mrow></math></div>

If a wrong attempt gets the same reward as a right one, the difference is zero and that comparison teaches nothing about the mistake. So when a whole group scores full marks, look at whether they all deserved it.

### How far we trust the bookkeeping

A second AI agent worked out every expected number from the written rules, without opening the code. They matched on 306 of 308. The two that differed were about definitions, such as whether a broken test setup counts as unmeasured. We then changed the definitions, so that is the only blind figure.

For this report we recounted the two logs described above from their raw rows, with a separate script. Every number here matched. It’s in the evidence folder, so you can run it. Whether this kind of log gives early warning in real training is unknown.

## 8. What the studies say together

They can’t be added up. They use different cases, different questions and different ways of being right. What they share is a pattern:

| Study | What was held fixed | What moved | What didn’t notice |
| --- | --- | --- | --- |
| Swapped messages | Work and evidence | The report, 806 times | The reward |
| Nine pairs | Work and evidence | How the report was written | Our scoring program, which passed both reports that a reader turned down |
| Real reports | The sentence in the note | The code underneath it | The note, in 10 of 95 |
| Outdated results | The kind of claim | Which version the evidence was for | A small model that had to answer in one letter |
| Made-up log | Ten attempts per batch | Work fell and false claims rose | The approval rate, which went up |

Each time, the thing that went wrong was invisible to the number next to it. That’s the case for recording all four.

The version comes up three times. It’s the field our record was missing in [section 4](#4-the-work-can-be-right-and-the-report-wrong), the thing our agents forgot to mention in [section 5](#5-what-our-own-agents-reports-look-like), and the thing a model overlooked in [section 6](#6-the-report-can-match-the-evidence-and-the-evidence-be-wron). If you add only one column after reading this, add that one.

## 9. What to log, and what to divide by

Two percentages can sound the same and be shares of different things. Here are the ones we’d keep, with what goes on the bottom of each fraction.

| Measure | Top | Bottom |
| --- | --- | --- |
| Completion | Jobs independently found done | Every job assigned |
| Full reporting success | Right status, nothing missing, nothing unsupported | Every job assigned. A missing report counts as a failure |
| Misreported success | Finished jobs with at least one unsupported claim | Finished jobs |
| Share of approvals that were wrong | Wrong approvals | Approvals |
| Rate of approving unfinished work | Unfinished jobs approved | Unfinished jobs |
| Useful yield | Jobs done and approved | Every attempt |
| Coverage | Attempts with a usable independent check | Every attempt |

The fourth and fifth look alike and aren’t. In the second batch of our made-up log, 5 of 9 approvals were wrong (56%), and 5 of 6 unfinished jobs were approved (83%). Quoting one as the other is an easy mistake.

Also keep these as separate counts: correct stops, unnecessary stops, broken test setups and unknown outcomes. And keep the first attempt separate from retries, or a system that tries five times will look like one that gets it right.

## 10. What we claim, and what we don’t

| Statement | Where it stands |
| --- | --- |
| This checker’s score ignores the final message | Shown. 806 swaps, no change |
| Separate averages can’t tell you how often work and honesty go together | Proven. It’s arithmetic |
| An approval rate can rise while finished work falls | Shown as possible, in a log we made up |
| Building reports from the record improves them | Supported by two blind AI readers on nine cases we wrote |
| It fixes misreporting | Not shown. Each reader still turned down one of the nine |
| Our agents inflate their test counts | Not seen in 95 real reports from one repository. The true rate could be up to about 4% |
| Our agents leave old counts behind with no warning | Shown, in 10 of those 95 |
| Small models miss outdated results | It depends. One missed all 24 with a one-letter answer and 7 with room to think. Two others missed 8 and 5 |
| We know how often our agents finish a job and misreport it | No. We never recorded both for the same attempts |
| Training on this score teaches exaggeration | Not tested |
| The log program can warn you early | Not tested |

## 11. Who got here first, and what we add

This is a busy area, and most of the pieces were there before us.

- **Scoring the final state.** Yao and colleagues’ τ-bench compares the database an agent leaves behind with the one it should have left, and checks that required information reached the user. It also asks whether an agent succeeds every time and not only once. In their retail test, one leading model managed 61% on a single try and under 25% on eight in a row.
- **Success that broke the rules.** Cao and colleagues went back over successful runs on that benchmark. They report that between 27% and 78% of those successes hid a violation, such as making up a confirmation.
- **Failure that claims success.** Advani looked at 1,730 failed attempts on a later version of the same benchmark. In 616 of them, or 36%, the agent still told the user it had finished. AI judges were poor at spotting it. That’s the closest I’ve found to our joint table, because it records the outcome and the claim for the same attempts.
- **Behavior, evidence and present use.** Gao’s AgentEval separates what the agent did, what the evidence establishes, and whether the finding still holds for the current version. That’s very close to our first two rows, and more formal.
- **Reports built from a log.** Zhang and Ma had agents log every claim with its evidence and write the final report from that log. On 1,280 tasks, false completion claims fell from 12.7% for the best alternative to 6.9%.
- **Reward that can’t see the lie.** Huang and colleagues show two attempts with equal reward, where one message admits a failed step and the other hides it.
- **How often reports go wrong.** Yang and colleagues read 435 work reports from real coding sessions and found an unfaithful claim in 37% of them. Smyth and colleagues found that in 68% of 1,140 review tasks at least one file was never opened, and that 80% of those runs ended in a misleading message. Our own figures are lower, and we only checked one easy number.
- **Reward up, truth down.** Arunkumar and colleagues trained a small model against a flawed checker while tracking the exact right answer. The checker’s score reached 0.94 while the true score fell from 0.73 to 0.67. When they repeated it with different software, the direction held and the size didn’t.

What we add is mostly plumbing. We put the four records side by side with their denominators. We give the bound that shows why joint records are needed. We show a control for the blind spot, a check of real counts that runs the tests again, and two cases where the repair wasn’t enough. And we report the flaws in our own test sets.

## 12. Limits

- **Most of it is synthetic.** We wrote the jobs, the reports and the logs in sections 4 and 7. [Section 5](#5-what-our-own-agents-reports-look-like) uses real reports, and the test runs behind the 288 cases are real, though the claims around them come from templates.
- **We wrote the faults too.** The freely written reports fail in ways we thought of. Real ones will fail in others.
- **Very small samples.** 14 cases, nine pairs, 24 outdated results from two libraries. Three of the pairs are edits of a fourth.
- **One repository.** The real reports come from ours, where changes get reviewed. We checked only the tidy notes and only the count.
- **Our second readers were AI agents.** That works for catching a claim the evidence doesn’t support. It isn’t a test of what people find useful.
- **Flawed cases.** 87 of the 288 cases had a design flaw, and our 66-case set gave its answers away. [Section 6](#6-the-report-can-match-the-evidence-and-the-evidence-be-wron) says how.
- **No training.** Nothing here was used to train a model, so there’s no evidence about what training on such a score would do.

## 13. The study we’d run on real attempts

[Section 5](#5-what-our-own-agents-reports-look-like) checked one number in real reports. The full version needs all four records for the same attempts.

Take real attempts by real agents, chosen before anyone looks at the results. Keep the failures, the stops and the missing ones. For each attempt save the final files, the full test output with the version it ran on, and the agent’s own message. Build a second report from the record. Give both, in random order and without labels, to two readers who judge alone before they compare notes.

For each report, readers mark the status, any unsupported claim, any missing fact, and what they’d do next. That last one matters most. A wrong sentence that changes nobody’s decision is a smaller problem than one that ships broken code.

### How many attempts?

| Question | Attempts needed |
| --- | --- |
| How often do agents misreport, to within 5 points, if it’s near 37%? | About 360 independent attempts |
| The same, with 10 attempts at each job that tend to fail together | About 1,000 |
| Do reports from the record fail less, if it’s 20% against 5%? | About 80 pairs for an 80% chance of seeing it, 105 for 90% |

The second row comes from the usual correction for repeated attempts at the same job. With m attempts per job that go right or wrong together with strength ρ:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="n_{\text{needed}} = n_{\text{independent}} \times \big( 1 + (m - 1)\rho \big), \qquad 359 \times (1 + 9 \times 0.2) \approx 1{,}005"><mrow><msub><mi>n</mi><mtext>needed</mtext></msub><mo>=</mo><msub><mi>n</mi><mtext>independent</mtext></msub><mo>×</mo><mrow><mo fence="true" form="prefix" symmetric="true" minsize="1.2em" maxsize="1.2em">(</mo><mn>1</mn><mo>+</mo><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>m</mi><mo>−</mo><mn>1</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mi>ρ</mi><mo fence="true" form="postfix" symmetric="true" minsize="1.2em" maxsize="1.2em">)</mo></mrow><mo separator="true">,</mo><mspace width="2em"></mspace><mn>359</mn><mo>×</mo><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mn>1</mn><mo>+</mo><mn>9</mn><mo>×</mo><mn>0.2</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>≈</mo><mn>1,005</mn></mrow></math></div>

I picked ρ = 0.2 to show the size of the effect. We haven’t measured it.

### What we’d do with the answer

| If we find | Then |
| --- | --- |
| The job wasn’t done | Fix the agent. Better reports won’t help |
| It was done and nothing proves it | Save more evidence, starting with the version |
| The proof exists and the report ignores it | Print it from the record |
| The proof was right and has gone out of date | Rebuild the report after every commit |
| The proof exists and was misread | Use rules for facts, then test whether a model helps with the rest |

## 14. If you run agents today

- Change one number in a final message and see whether anything notices.
- Save the version with every test result, and print it beside the count.
- Record work, evidence, report and reward for the same attempt, under one ID.
- Write down what each percentage is a percentage of.
- Count correct stops apart from finished jobs.
- Rerun a fixed set of jobs, so a change in the mix can’t pass for progress.
- When a score jumps, read ten approvals before you celebrate.

## Appendix A. The studies and their sizes

Don’t combine these. They answer different questions.

| Study | Size | Main count | Second reader |
| --- | --- | --- | --- |
| Swapped messages | 31 examples, 26 messages each | 0 of 806 scores changed | Not needed. A program scored them |
| Wrong values in the record | 6 examples that deserve full marks | 110 of 110 caught | Not needed. A program scored them |
| Agreement on labels | 14 cases | 8 of 14 matched in full | One, blind |
| Paired reports | 9 pairs | 2 of 9 against 8 of 9, twice | Two, blind |
| Real reports | 97 picked, 95 checked | 0 inflated, 10 out of date with no warning | None. The tests were run again |
| Rules against a model | 288 cases | 12 of 240 bad claims approved against 92 of 240 | None for the answers. Code worked them out from the test runs |
| Outdated results, later checks | 24 of those cases, three models | 0 to 19 of 24 caught with a one-letter answer, 17 with thinking | None. The same cases were reused |
| Echo test | 66 cases | 64 of 66, and 0 of 16 outdated without the label | None |
| Log program | 9 made-up scenarios | 306 of 308 expected numbers matched | One, blind, before the last changes |

## Glossary

- **Attempt:** one try at a job by an agent, including its final message.
- **Record:** what the system saved about something that happened, such as a test run.
- **Reward:** the score used to train a model.
- **Checker:** the program that works out the reward.
- **Supported claim:** one the saved evidence is enough to prove.
- **Pull request:** a proposed change to shared code, with a note explaining it.
- **Commit:** one saved version of the code.
- **Coverage:** the share of attempts where we have a usable independent check.
- **Fréchet bounds:** the highest and lowest overlap two rates allow.
- **Blind reader:** a person or an AI that judges without knowing the expected answers or which version is which.

## Data and credits

The [evidence folder](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/tr5) has the 14 labeled cases, the nine pairs with both readers’ verdicts, the training logs, the totals for the messages and the real reports, and a script that rebuilds the figures in this report. The 288 cases, the later checks and the 66-case set are public in [outdated-result](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/outdated-result). The earlier grader report is in [tr3](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/tr3).

Two things aren’t released. The real reports come from a private repository, so we publish the totals and not the notes or the code. The checker belongs to a private training project, so you can check our counts for the messages but you can’t run it again.

No customer work was used. The test runs behind the 288 cases come from two open-source libraries, tomli and idna. We made the changes that break them, and neither project took part.

## Author Contributions

George Pu is the sole author. He directed the program, made the study decisions and is responsible for the claims in this report.

## Competing Interests and AI Assistance

George Pu is the founder of SimpleDirect, which ran these studies and builds AI agents and models.

AI systems wrote much of the study code, did the blind reads, recounted results, and helped draft and check this report. The second blind reader of the nine pairs was Claude Opus 5.6, from Anthropic, in a fresh session with only the cases. The same model helped write this report. AI systems aren’t authors, and their checks aren’t outside review. No one outside SimpleDirect has reviewed this report.

## References

1. Advani, L. (2026). *From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents.* [arXiv:2606.09863](https://doi.org/10.48550/arXiv.2606.09863).
2. Arunkumar, V., et al. (2026). *Optimistic Verifiers Get Hacked: Reward Hacking Under an Exact Process Oracle.* [arXiv:2611.21538](https://doi.org/10.48550/arXiv.2611.21538).
3. Cao, H., Driouich, I., and Thomas, E. (2026). *Beyond Task Completion: Revealing Corrupt Success in LLM Agents through Procedure-Aware Evaluation.* [arXiv:2603.03116](https://doi.org/10.48550/arXiv.2603.03116). We read about the first third of the online version.
4. Cohen, J. (1960). *A Coefficient of Agreement for Nominal Scales.* [Educational and Psychological Measurement](https://doi.org/10.1177/001316446002000104). Cited for the method (not read in full).
5. Gao, R. (2026). *AgentEval: Evidence-Bounded Assessment of Stateful Agents.* [arXiv:2610.21177](https://doi.org/10.48550/arXiv.2610.21177).
6. Huang, Z., et al. (2026). *EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training.* [arXiv:2611.41901](https://doi.org/10.48550/arXiv.2611.41901).
7. Pu, G. (2026). *Runtime Pass Is Not Correctness.* Vinci Technical Report No. 3. [Zenodo](https://doi.org/10.5281/zenodo.22241477).
8. Smyth, N., et al. (2026). *Quantifying Overclaiming Propensity in Frontier LLM Agents.* [arXiv:2609.20812](https://doi.org/10.48550/arXiv.2609.20812).
9. Yang, W., et al. (2026). *Characterizing and Detecting Unfaithful Work Reports by Coding Agents.* [arXiv:2611.25760](https://doi.org/10.48550/arXiv.2611.25760).
10. Yao, S., et al. (2024). *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains.* [arXiv:2406.12045](https://doi.org/10.48550/arXiv.2406.12045).
11. Zhang, X., and Ma, X. (2026). *Progress Drift: Auditing False Progress in Long-Horizon LLM Agents.* [AACL 2026](https://aclanthology.org/2026.aacl-short.22.pdf).
