# What extra computation buys in a looped language model

## Accuracy at every depth from one to eight, ten tests, and the attempts that failed

**Vinci Technical Report No. 4 — Version 1.0**  
**27 December 2026**  
**Development-tier evidence — internal review only — external peer review not performed**

**Author:** George Pu¹  
¹ SimpleDirect / Vinci Research, Toronto, Canada

## Abstract

Some language models can run part of their network several times before writing each word. This lets us change how much a model computes while its weights, prompt and training stay fixed. We studied one such model, TML-d24-varloop-research, across a series of tests that ask for the current value in a history of updates. Moving from three passes to eight raised accuracy by 15.4, 22.2 and 33.0 percentage points on three layouts of the same task. Between 85% and 96% of that gain had arrived by the fifth pass, which is the edge of the range the model was trained on. Almost all of it came from fewer outdated answers. The gain moved with the test. Shifting irrelevant text changed it by 6.8 points, it was 7.1 points when numbered records were shuffled, and the main version of a test with approvals and withdrawals ruled out a gain of five points. On 200 of the same histories with the right record moved to the bottom of the page, the gain came back at 12 points, in a comparison we hadn’t planned. We also report four attempts that couldn’t answer the question. We can’t say how the model finds the right value, and every test except the reading questions is synthetic.

**Keywords:** looped language models; recurrent depth; test-time computation; open-weight models; evaluation validity; recency; negative results

**Publication record.** Version 1.0. The counts behind every figure, and a script that rebuilds them, are in [reports/tr4](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/tr4) in the public repository. This is internal research that hasn’t been peer reviewed.

## At a glance

- **Extra passes can help a lot.** Three to eight passes gained 15 to 33 points when the task was “what’s the latest value?”
- **Most of the gain comes early.** The fourth pass alone gave 11 to 21 points. Passes six to eight averaged between 0.2 and 1.4 points each.
- **It depends on the task.** On short reading questions we couldn’t find a useful gain. On revision histories there was none either, unless the right record came last on the page.
- **Wrong answers were nearly all old answers.** On the main task, the model named the right locker and gave a tag that used to be true.
- **Cheap rules still win.** On every test where the rule can be written down, simple code gets 100%.
- **The catch.** One model, mostly tests we wrote, and pass counts up to about three times the deepest it was trained on.

**How to read this.** This is a technical report, so it’s longer than our articles. Sections 1, 4, 10 and 13 are enough for most people. Formulas sit in their own blocks and you can skip them.

## Why you might care

**If you use AI.** A slower “deeper” setting isn’t better or worse in general. It mostly cut one kind of mistake here, which is giving you yesterday’s answer. If that’s your problem, it may be worth the wait.

**If you pay for AI.** [Section 4](#4-what-each-pass-buys) has the table I’d want before buying more computation. It shows points gained per extra pass. The first extra pass is worth more than ten times what a sixth, seventh or eighth one is.

**If you build with AI.** The order of records and the distance to the question changed the results as much as computation did. Rearranging your prompt adds no computation. Try it first.

**If you do research.** You’ll find accuracy at every depth from 1 to 8 on three layouts, extensions to 16, item-level persistence, error types, a sampling control and the tests that failed. Four of the studies are public with code and outputs. For the rest, we’ve published the counts and a script that rebuilds our figures from them.

**Why it matters to us.** We want small open models to go further on hardware people can own. Extra passes are one way to do that, so we need to know when they work.

## 1. The question

Ask an assistant for the current version of a policy and two things have to go right. It has to find the right policy. Then it has to pick the version that’s true now, out of several that used to be true.

A looped model can spend more computation before it answers, by running its middle layers again. We ask three things. Does that help with this kind of question? Which mistakes does it fix? And is the help large enough, and steady enough, to change the setting you’d use?

## 2. The model and the tasks

**Model.** TML-d24-varloop-research is an open-weight research model from Thinking Machines Lab, with 26.4 billion parameters. It has 24 layers, and the middle 12 can be repeated. One trip through them is a pass. During part of training it saw one to five passes, mostly three, and it was then post-trained at three. Its [makers warn](https://www.thinkingmachines.ai/model-card/tml-d24-varloop-research/) that behavior at other settings may be unpredictable. We treat three as the reference and call anything above five an extrapolation.

**Main task: latest value.** The model reads a list of made-up records. Each says that a named locker now has a certain tag. Lockers get new tags again and again. Records for different lockers are mixed together, and a later line is a newer record. The question asks for one locker’s current tag. The answer is a short code, so grading is exact.

We used three layouts, all with 96 updates:

| Layout | Lockers | Updates per locker | Histories |
| --- | --- | --- | --- |
| 6 × 16 | 6 | 16 | 1,000 |
| 4 × 24 | 4 | 24 | 1,000 |
| 3 × 32 | 3 | 32 | 960 |

**Follow-up tasks** change one thing or add rules: moving irrelevant text, numbering and shuffling the records, asking about a past date, and adding approvals and withdrawals. **Other tests** cover short reading questions and following chains of links.

The third layout has 960 histories because we cut it before the run to save computing time. Numbers from one set of answers sometimes appear in more than one section. They’re views of the same data, not repeats of the experiment.

## 3. Methods

**Decoding.** The model takes its most likely next word each time, unless we say otherwise. Questions run one at a time. When we reran 400 questions at the same setting, no output changed, and shared settings matched on all 1,000 questions across separate runs.

**Main measure.** Every history is answered at every setting, so we compare like with like. For history i and r passes, let y be 1 if the answer is right. The gain from depth is:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="\hat{\Delta}(r) = \frac{1}{n} \sum_{i=1}^{n} \big( y_i(r) - y_i(3) \big) = \frac{\text{fixed} - \text{broken}}{n}"><mrow><mover><mrow><mi mathvariant="normal">Δ</mi><mspace></mspace></mrow><mo stretchy="false" style="math-depth:0;">ˆ</mo></mover><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><mrow><munderover><mo movablelimits="false">∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover></mrow><mrow><mo fence="true" form="prefix" symmetric="true" minsize="1.2em" maxsize="1.2em">(</mo><msub><mi>y</mi><mi>i</mi></msub><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>−</mo><msub><mi>y</mi><mi>i</mi></msub><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mn>3</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo fence="true" form="postfix" symmetric="true" minsize="1.2em" maxsize="1.2em">)</mo></mrow><mo>=</mo><mfrac><mrow><mtext>fixed</mtext><mrow><mspace width="0.222em"></mspace><mo>−</mo><mspace width="0.222em"></mspace></mrow><mtext>broken</mtext></mrow><mi>n</mi></mfrac></mrow></math></div>

**Allowing for luck.** Someone who found the right locker and picked one of its U tags at random would be right 1 time in U. To compare layouts fairly we also remove that share:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="a'(r) = \frac{a(r) - 1/U}{1 - 1/U}"><mrow><msup><mi>a</mi><mo lspace="0em" rspace="0em">′</mo></msup><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>=</mo><mfrac><mrow><mi>a</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>−</mo><mn>1</mn><mi>/</mi><mi>U</mi></mrow><mrow><mn>1</mn><mo>−</mo><mn>1</mn><mi>/</mi><mi>U</mi></mrow></mfrac></mrow></math></div>

**Share of mistakes removed.** A gain of 10 points means something different at 50% than at 85%. So we also report how much of the remaining error went away:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="\text{share removed} = \frac{e(3) - e(r)}{e(3)}, \qquad e(r) = 1 - a(r)"><mrow><mtext>share removed</mtext><mo>=</mo><mfrac><mrow><mi>e</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mn>3</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>−</mo><mi>e</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow></mrow><mrow><mi>e</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mn>3</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow></mrow></mfrac><mo separator="true">,</mo><mspace width="2em"></mspace><mi>e</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>=</mo><mn>1</mn><mo>−</mo><mi>a</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow></mrow></math></div>

**Intervals.** We use Tango’s interval for paired right-or-wrong answers, Newcombe’s for two separate groups, and resampling of whole histories where one history has several questions. Where a study asked several questions of the same data, its intervals are wider than 95% to allow for that. We give the level each time.

**What was fixed in advance.** Each study had a written rule, frozen before its scored run, saying which comparisons counted and what words we could use. Those planned comparisons are the gains. The breakdowns by type of mistake and by place in the text are descriptions, and we made some of them after the run.

## 4. What each pass buys

<figure>
<img src="../figures/figure1_accuracy_by_depth.svg" alt="Accuracy at each number of passes on three layouts. All three climb steeply to about five passes. After that, six lockers stay near 73 percent, four lockers creep up to 88 percent at sixteen, and three lockers reach 90 percent at eight." width="760" />
<figcaption><strong>Figure 1.</strong> Most of the gain arrives by the fifth pass. The latest-value task, with 1,000 histories per layout (960 for three lockers). We didn’t test every depth above eight.</figcaption>
</figure>

The same shape shows up on all three layouts. Accuracy is poor at one pass, climbs fast to about four or five, and then flattens or creeps.

| Layout | 3 passes | 8 passes | Gain | 95% interval | Mistakes removed |
| --- | --- | --- | --- | --- | --- |
| 6 × 16 | 58.0% | 73.4% | +15.4 | +12.2 to +18.6 | 37% |
| 4 × 24 | 60.5% | 82.7% | +22.2 | +19.2 to +25.3 | 56% |
| 3 × 32 | 56.8% | 89.8% | +33.0 | +29.9 to +36.2 | 76% |

Before the run we planned seven comparisons with three passes on each layout. All 21 were clear at the stricter 99.29% level. One and two passes were worse. Four through eight were better.

### The price of a point

Here’s the average number of points gained per extra pass:

| Layout | Pass 4 | Pass 5 | Passes 6 to 8 | Passes 9 to 16 |
| --- | --- | --- | --- | --- |
| 6 × 16 | 11.4 | 3.4 | 0.2 | 0.1 |
| 4 × 24 | 13.0 | 5.9 | 1.1 | 0.6 |
| 3 × 32 | 21.1 | 7.7 | 1.4 | not tested |

By pass five, 96%, 85% and 87% of the three-to-eight gain had arrived. Five is also the edge of the model’s trained range. If I had to pick one setting for a task like this without testing, I’d start at four or five, not eight.

Each pass costs the same amount of layer work. With 12 layers that run once and 12 that repeat, a word takes 12 + 12r layer visits: 48 at three passes, 60 at four, 72 at five and 108 at eight.

### Past eight

We pushed two layouts further.

- **6 × 16.** Nine, ten, twelve and sixteen passes gave 74.1%, 74.9%, 74.9% and 74.3%. We couldn’t separate any of them from eight. That isn’t proof of a ceiling. Between them, the 99.44% intervals allow changes from −2.4 to +4.5 points.
- **4 × 24.** Twelve passes gave 86.4% and sixteen gave 87.6%, against 82.7% at eight. Both gains are clear: +3.7 points (98.33% interval +1.7 to +5.9) and +4.9 (+2.6 to +7.4). Sixteen against twelve is not: +1.2 (95% interval −0.2 to +2.7).

So a model trained at up to five passes can still be improving at twelve. It depends on the layout, and we don’t know why.

### Why do the layouts differ?

The gain grows from 15 to 22 to 33 points as there are fewer lockers with more updates each. We hadn’t planned to test that difference. As a rough check afterward, the steps between layouts are 6.8 points (95% range about 2.4 to 11.2) and 10.8 (6.4 to 15.2), so sampling luck alone doesn’t explain them.

That still doesn’t tell us the cause. When you have fewer lockers and more updates, you also change how far apart competing records are and how many wrong answers are on offer.

## 5. Naming the locker is easy. Giving its current value isn’t.

A wrong answer can be wrong in different ways. It can be an old tag of the right locker, a tag from another locker, or a code that isn’t in the text at all. We counted each kind.

| Layout | Passes | Right | Old tag, right locker | Any other mistake |
| --- | --- | --- | --- | --- |
| 6 × 16 (1,000) | 1 | 170 | 827 | 3 |
|  | 3 | 580 | 419 | 1 |
|  | 8 | 734 | 266 | 0 |
| 4 × 24 (1,000) | 1 | 109 | 888 | 3 |
|  | 3 | 605 | 395 | 0 |
|  | 8 | 827 | 173 | 0 |
| 3 × 32 (960) | 1 | 65 | 887 | 8 |
|  | 3 | 545 | 414 | 1 |
|  | 8 | 862 | 98 | 0 |

Look at the one-pass rows. With a single pass the model already gives a tag from the right locker more than 99% of the time. It just gives the wrong one. So in this layout, a single pass is enough to name the right locker. What improves with extra passes is which of its values the model gives, and that’s where the gain comes from.

Splitting the error into two parts makes this exact. S is the share of answers that are an old tag and O is everything else that’s wrong:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="\hat{\Delta}(r) = \underbrace{\big( S(3) - S(r) \big)}_{\text{fewer old tags}} + \underbrace{\big( O(3) - O(r) \big)}_{\text{fewer other mistakes}}"><mrow><mover><mrow><mi mathvariant="normal">Δ</mi><mspace></mspace></mrow><mo stretchy="false" style="math-depth:0;">ˆ</mo></mover><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>=</mo><mrow><munder><munder><mrow><mo fence="true" form="prefix" symmetric="true" minsize="1.2em" maxsize="1.2em">(</mo><mi>S</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mn>3</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>−</mo><mi>S</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo fence="true" form="postfix" symmetric="true" minsize="1.2em" maxsize="1.2em">)</mo></mrow><mo stretchy="true" style="math-depth:0;">⏟</mo></munder><mtext>fewer old tags</mtext></munder></mrow><mo>+</mo><mrow><munder><munder><mrow><mo fence="true" form="prefix" symmetric="true" minsize="1.2em" maxsize="1.2em">(</mo><mi>O</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mn>3</mn><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>−</mo><mi>O</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo fence="true" form="postfix" symmetric="true" minsize="1.2em" maxsize="1.2em">)</mo></mrow><mo stretchy="true" style="math-depth:0;">⏟</mo></munder><mtext>fewer other mistakes</mtext></munder></mrow></mrow></math></div>

From three to eight passes on 6 × 16, that’s 15.3 points from old tags and 0.1 from the rest.

This is about what the answers look like. It doesn’t show us how the model computes them.

## 6. Do the gains last?

Accuracy can hold steady while the questions underneath it change. On the 6 × 16 layout we followed the same 1,000 questions through ten settings, from three passes to sixteen.

| Step | Fixed | Broken | Net |
| --- | --- | --- | --- |
| 3 to 4 | 127 | 13 | +114 |
| 4 to 5 | 56 | 22 | +34 |
| 5 to 6 | 40 | 45 | −5 |
| 6 to 7 | 37 | 31 | +6 |
| 7 to 8 | 31 | 26 | +5 |
| 8 to 16 | 73 | 64 | +9 |

The fourth pass fixes about ten answers for each one it breaks. After the fifth, the two nearly cancel. Between eight and sixteen passes, 137 questions switched between right and wrong, and the score moved by 9.

Most of the early repairs stick. Of the 127 questions fixed at four passes, 106 were still right at sixteen, or 83%. Of the 293 that four passes missed, 145 were right at sixteen, or 49%. The gap was 34 points (99.375% interval 21 to 45). We saw the same pattern on the other two layouts, up to eight passes.

There’s a catch in reading that. Questions fixed first are probably just easier. So this doesn’t show that the fourth pass wrote something that later passes kept.

Of the 1,000 questions, 450 were right at every one of the ten settings, 109 at none, and 441 at some but not all.

## 7. Where things sit in the text

### Moving irrelevant lines

We took the 6 × 16 task and moved 24 lines of filler from after the records to before them. The records and the question stayed the same. This is [published in full](https://www.getsimpledirect.com/blog/moving-irrelevant-text-changes-what-extra-loops-buy).

| Filler | 3 passes | 8 passes | Gain |
| --- | --- | --- | --- |
| After the records | 55.1% | 69.5% | +14.4 |
| Before the records | 70.6% | 91.8% | +21.2 |

Moving text that carries no information was worth 15.5 points at three passes. That’s slightly more than five extra passes gave in the original order, and it adds no computation.

The gain from depth also grew by 6.8 points (98.33% interval 1.8 to 11.8). It would be easy to say that extra passes work better in that order. The mistakes tell a different story. With the filler first, the model sometimes gave another locker’s tag, usually the very last code in the text. Extra passes cut those by 85, from 97 to 12. They cut old-tag mistakes by 127, against 144 in the original order. So the larger gain comes from undoing a new kind of mistake that the new order introduced.

The records also ended up closer to the question. We can’t separate “what comes last” from “how far away it is”.

### Shuffling numbered records

In the main task the newest record is always the last one listed for its locker. A model could do well by preferring later lines. So we numbered the records and shuffled them. In 875 of 1,000 histories, the newest record was no longer the last one shown. This one is [published in full](https://www.getsimpledirect.com/blog/right-key-wrong-value-recency-and-position) too.

- **In order:** 74.8% at three passes, 98.6% at eight (all 1,000 histories).
- **Shuffled, newest record not last:** 48.6% and 55.7%. The gain is 7.1 points (98.33% interval 4.2 to 10.0).

A system that can still read the numbers shouldn’t lose 43 points at eight passes because lines moved. All 388 remaining mistakes were old tags of the right locker. In 145 of them the model picked the last tag shown, about 2.6 times what an even spread over the old tags would give. In 262 it picked the second-highest number. Those two groups overlap.

The clearest sign is this one. Each locker has eight records, and we grouped the questions by where the newest one landed among them.

<figure>
<img src="../figures/figure2_place_of_newest_record.svg" alt="Accuracy by the place of the newest record among its locker’s eight. It is near zero when that record is shown first and near 100 percent when it is shown last, at both three and eight passes." width="760" />
<figcaption><strong>Figure 2.</strong> Where the newest record sits decides most of the score. 1,000 numbered and shuffled histories, 108 to 148 at each place. A reader that used only the numbers would score the same at every place.</figcaption>
</figure>

When the newest record came first, the model got 2 of 126 right at eight passes and none at three. When it came last, it got 124 of 125. The record numbers were there to read in both cases. Extra passes lifted places two to four by 10 to 11 points and hardly touched the first. At eight passes, 85% of all mistakes came from questions where the newest record was in the first four places.

We also checked a crude shortcut: pick any of the locker’s tags whose number is in the top quarter. It would score about 54.9%, close to the model’s 55.7%. It misses different questions, so the model isn’t simply doing that. But a score this close means we can’t claim it compares the numbers either.

## 8. Does it hold with sampling?

Most tests here use the model’s single most likely answer. Real products often sample with some randomness. We reran the 6 × 16 questions at temperature 0.7 with three tries each.

|  | 3 passes | 8 passes | Gain |
| --- | --- | --- | --- |
| Most likely answer | 58.0% | 73.4% | +15.4 |
| Sampled, mean of three | 44.5% | 66.2% | +21.7 |

The gain holds: +21.7 points (97.5% interval 18.9 to 24.5). It’s 6.3 points larger than without sampling (3.8 to 8.8). That sounds like a win for sampling and it isn’t. Sampling did worse at both settings, by 13.5 and 7.2 points. It just had further to climb.

How much larger depends on how you count. As a share of mistakes removed, the two are close: 37% without sampling and 39% with it. Nearly half of the 6.3 points comes from made-up codes, which sampling produced in 152 of 3,000 answers at three passes and 63 at eight.

The three tries also agreed more often with more passes. They disagreed on 419 of 1,000 questions at three passes and on 266 at eight.

## 9. Tests where depth helped less, or we couldn’t tell

**Dated lookup.** The model is asked which value was in force on a past date, so the newest record can be wrong. Eight passes got 57.3% against 48.4% at three, on 1,024 questions about 128 histories. That’s +8.9 points (98.75% interval 4.7 to 13.2). It also beat the best simple shortcut, which scores exactly 50%, by 7.3 points (1.4 to 13.2). This test and the next one are [published in full](https://www.getsimpledirect.com/blog/when-do-extra-passes-help).

**Revisions.** Here a record counts only if it’s approved, in scope, in effect and not withdrawn. On 1,400 histories, five passes changed accuracy by +0.8 points (99% interval −1.6 to +3.2) and eight by −1.5 (−4.3 to +1.3). We’d set five points as the smallest useful gain before the run, and both intervals rule it out.

That main version never puts the right record last on the page. We also asked about 200 of the same histories with the right record at the bottom, twice each. There, eight passes scored 59.8% against 47.8% at three, a gain of 12.0 points (99% interval +6.5 to +17.5). With the right record anywhere else, the same histories gained 0.8 points (−4.2 to +5.8). We only made this comparison after opening the outputs, so it needs a fresh run.

On 25 more histories with no valid answer, the model said so 9 times at three passes and 9 times at eight. It nearly always did when no record qualified, and never when two records tied. Our grader first scored all 25 as wrong, because it wanted one exact phrase.

**Short reading questions.** On 1,967 questions from SQuAD, where the answer is a phrase in a paragraph, three passes scored 83.5% and eight scored 84.1%. No setting from four to eight was clearly different from three. One pass was 3.2 points worse on exact wording. When we also accepted near matches, that shrank to 1.1 points and was no longer clear (99% interval −2.4 to +0.3).

**Four attempts that couldn’t answer the question.** They still cost us time, so here they are:

| Attempt | What happened |
| --- | --- |
| Plain lookup, up to 96 facts | 99 or 100 right of 100 at every difficulty. No room to improve |
| Following two to six links | 8 of 60 right at three passes. Below the floor we’d set |
| Following links, three easier versions | 10, 11 and 21 right of 40. The best missed our entry bar by one, and we didn’t bend it |
| Checking claims against receipts | The model failed our format check twice, so we never read its accuracy |

None of these says that depth does or doesn’t help on those tasks.

## 10. All the tests together

<figure>
<img src="../figures/figure3_ten_tests.svg" alt="Change in accuracy from three to eight passes on ten tests, from plus 33.0 points on three lockers to minus 1.5 points on revisions and approvals." width="760" />
<figcaption><strong>Figure 3.</strong> The same extra computation, ten tests, very different gains. Intervals run from 95% to 99% depending on the study, and the table below gives each one. Several rows share histories, so don’t average them.</figcaption>
</figure>

| Test | Histories | 3 passes | 8 passes | Change | Interval |
| --- | --- | --- | --- | --- | --- |
| 3 × 32 | 960 | 56.8% | 89.8% | +33.0 | +29.9 to +36.2 (95%) |
| 4 × 24 | 1,000 | 60.5% | 82.7% | +22.2 | +19.2 to +25.3 (95%) |
| 6 × 16, sampled | 1,000 | 44.5% | 66.2% | +21.7 | +18.9 to +24.5 (97.5%) |
| 6 × 16, filler first | 1,000 | 70.6% | 91.8% | +21.2 | +18.3 to +24.2 (95%) |
| 6 × 16 | 1,000 | 58.0% | 73.4% | +15.4 | +12.2 to +18.6 (95%) |
| 6 × 16, filler last | 1,000 | 55.1% | 69.5% | +14.4 | +11.2 to +17.6 (95%) |
| Dated lookup | 128 | 48.4% | 57.3% | +8.9 | +4.7 to +13.2 (98.75%) |
| Numbered and shuffled | 875 | 48.6% | 55.7% | +7.1 | +4.2 to +10.0 (98.33%) |
| Short reading questions | 1,967 | 83.5% | 84.1% | +0.6 | −0.5 to +1.6 (95%) |
| Revisions and approvals | 1,400 | 66.1% | 64.6% | −1.5 | −4.3 to +1.3 (99%) |

Three things stand out to me.

**The big gains share a feature.** In the top six rows, the right record is always the last one listed for its locker. When that stopped being true, in the dated and shuffled tests, the gains fell to 7 to 9 points and the eight-pass scores to 56% and 57%. The revision test points the same way: no useful gain in its main version, which never puts the right record last, and 12 points when we moved it there.

**Room to improve isn’t enough.** The reading questions started at 84%, so there wasn’t much to gain. Revisions started at 66%, with plenty to gain, and the main version didn’t move.

**We can’t rank tasks from this.** The tests differ in length, format, number of rules and how we built them. “Depth helps when the right record comes last” fits the table. It doesn’t fit the shuffled test in [section 7](#7-where-things-sit-in-the-text), where the last place was already at 98% at three passes and the biggest gains were in places two to four. We haven’t run the test that would settle it.

## 11. Who got here first, and what we add

The idea that depth helps some tasks and not others isn’t ours.

- **Gains that level off.** Geiping and colleagues trained Huginn, a looped model with 3.5 billion parameters. On a set of school science questions, its score went from 49.1% at 4 steps to 65.1% at 8 and 69.5% at 16, then stayed there at 32.
- **Reaching past the trained depth.** Kohli and colleagues found that small looped models could follow longer chains of facts with extra passes than they’d seen in training. The benefit ran out at around 15 passes.
- **Fixing and breaking at once.** Fu and colleagues counted single words that a second pass corrected (8.7%) and ones it spoiled (2.1%). Our table in [section 6](#6-do-the-gains-last) is the same kind of count for whole answers.
- **This exact model.** Its makers report one to five passes. On their long graph task, scores were 21.1, 54.5, 63.2, 64.3 and 64.9, so three passes captured nearly everything. In our main task the model still had 15 to 29 points to gain between three passes and five.
- **This exact model, past five.** Agrawal tested it at up to eight passes and saw a multi-step lookup task rise from 35.5% at one pass to 57.3% at eight. He was there before us in showing that lookup can keep improving beyond the trained range.
- **Position.** Liu and colleagues showed that language models use information at the start and end of a long input better than in the middle. In one of their tests, a model fell from about 76% to 54% as the answer moved from first to middle. Our shuffled test shows a different shape: worst at the start, best at the end.

What we think is new here is narrower:

1. Accuracy at each depth from one to eight on three layouts of one task, with the same questions at every depth.
2. A split of the gain by type of mistake. One pass is enough to name the right locker, and the gain is in which of its values the model gives.
3. A case where a larger gain from depth came from undoing a mistake that the layout had caused.
4. A question-by-question count of what sixteen passes changed.
5. The null results and failed attempts, in the same document.

## 12. What could be going on

We don’t know how the model picks a value. Here are three readings, with what fits and what doesn’t.

| Reading | What fits | What doesn’t |
| --- | --- | --- |
| It compares the record numbers or dates, and extra passes do it better | It beat the closest-date shortcut at eight passes. In the shuffled test, extra passes raised accuracy at places two to four | 2 of 126 when the newest record is shown first |
| It prefers later lines | Accuracy climbs steadily with the newest record’s place. The last tag shown is a common mistake | Extra passes helped when the newest record was early, where this habit should hurt |
| It prefers high numbers without ranking them | Its score is close to that rule’s. 262 of 388 mistakes at eight passes were the second-highest number | With only one high number to pick, it was right 66% of the time. The rule would be right every time |

A mix of all three would fit. I wouldn’t bet on any single one from this data, and [section 15](#15-the-test-that-would-settle-the-most) describes the test that could rule some out.

## 13. What we claim, and what we don’t

| Statement | Where it stands |
| --- | --- |
| Eight passes beat three on the latest-value task, on all three layouts | Supported. +15.4, +22.2 and +33.0 points |
| Most of that gain has arrived by five passes | Supported on these three layouts. 96%, 85% and 87% |
| Accuracy keeps rising after eight | Supported on 4 × 24 at twelve and sixteen. Not resolved on 6 × 16. Not tested on 3 × 32 |
| The gain is mostly fewer old tags | Supported on this task. It describes the answers, not the mechanism |
| Moving filler changes how much depth appears to help | Supported. 6.8 points, 98.33% interval 1.8 to 11.8 |
| Depth helps on dated lookup | Supported. +8.9 points, 98.75% interval 4.7 to 13.2 |
| Depth gives five points or more on our main revision test | Ruled out at 99%, with one prompt, when the right record is never last |
| Depth helps on revisions when the right record comes last | Seen once, in a comparison we hadn’t planned. +12.0 points, 99% interval +6.5 to +17.5 |
| Fewer lockers with more updates cause a larger gain | Not shown. Several things change together |
| Extra passes help the model compare numbers or dates | Not shown |
| Early repairs are carried forward by later passes | Not shown. The questions fixed first may be easier |
| There’s a best number of passes | Not shown, and it probably depends on the task |
| Any of this holds for other models or real records | Not tested |

## 14. Limits

- **One model.** A single checkpoint of a research model whose makers don’t recommend it for production.
- **Beyond training.** Six passes and up are outside what the model saw. A model trained at eight might behave differently at eight.
- **We wrote the records.** They’re neat, short and made by a generator. Real files are messier. The reading questions are the one exception.
- **In the main task, newest means last.** So [section 4](#4-what-each-pass-buys) can’t tell “tracks the current value” from “prefers later lines”. [Section 7](#7-where-things-sit-in-the-text) shows why that matters.
- **Shared data.** Sections 4, 5, 6 and 8 reuse many of the same 6 × 16 questions. They aren’t separate confirmations.
- **Chosen after the fact.** Each study was planned on its own. Putting them together in one report was decided later, and the intervals don’t allow for that.
- **No run by an outside team.** Every number here was generated by us. Second readers recounted our outputs, which catches counting errors and not generation problems. They were AI agents working inside our own process.
- **No timing.** We give layer visits. We didn’t measure speed under real load for these runs.

### How the counts were checked

| Study | Second count |
| --- | --- |
| 6 × 16, depths 1 to 8 | All 364 figures matched. The code was frozen first, but totals had reached the reader, so it wasn’t blind |
| 4 × 24, depths 1 to 8 | Blind. 311 of 311 matched, after one restart that stopped before counting anything |
| 3 × 32, depths 1 to 8 | Blind. 238 of 238 matched |
| 4 × 24, twelve and sixteen | Blind. 81 of 86 matched exactly. The other 5 differed by 0.02 points or less because of a small difference in formula |
| Persistence | Blind. 254 of 254 matched |
| Filler moved | Blind by the reader’s own account. All 27 groups matched |
| Numbered and shuffled | Blind. All 72 groups matched |
| Sampling | The reader had seen part of one log with the digits hidden. All 22 groups matched |
| Dated lookup | Matched. The reader had seen the totals |
| Revisions | Blind. 116 of 116 matched |

The runs past eight on 6 × 16 were also recounted before the reader opened our totals, and matched. On the reading questions, a second program gave the same counts and intervals on all 45 rows.

## 15. The test that would settle the most

Take a history where numbered records decide which value is current. Swap the numbers on the newest and second-newest records. Leave every other character and every position alone. The right answer is now the other value.

A model that ignores the numbers sees two texts that look the same to it. It gives the same answer to both, so it can be right on one version at most. That gives a clean measure:

<div class="loop-equation" tabindex="0"><math display="block" aria-label="J(r) = \frac{1}{n} \sum_{i=1}^{n} y_i^{\text{original}}(r) \; y_i^{\text{swapped}}(r), \qquad J(r) = 0 \text{ if the numbers are ignored}"><mrow><mi>J</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>=</mo><mfrac><mn>1</mn><mi>n</mi></mfrac><mrow><munderover><mo movablelimits="false">∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover></mrow><msubsup><mi>y</mi><mi>i</mi><mtext>original</mtext></msubsup><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mspace width="0.2778em"></mspace><msubsup><mi>y</mi><mi>i</mi><mtext>swapped</mtext></msubsup><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo separator="true">,</mo><mspace width="2em"></mspace><mi>J</mi><mrow><mo fence="true" form="prefix" stretchy="false">(</mo><mi>r</mi><mo fence="true" form="postfix" stretchy="false">)</mo></mrow><mo>=</mo><mn>0</mn><mtext> if the numbers are ignored</mtext></mrow></math></div>

With 200 pairs and no double successes, J could still be as high as 1.8% (95% interval). Any J well above that would be strong evidence that the numbers matter, as long as the neutral swap below shows the edit itself isn’t doing it.

The plan has four more parts:

- **A neutral swap.** Exchange two numbers that don’t change the right answer. If the model changes its answer anyway, it’s reacting to the edit.
- **Three against five passes first.** Both are inside the trained range. To detect a five-point difference in J with 80% power, we’d need about 470 to 780 pairs if the two settings disagree on 15% to 25% of them. Eight passes is a separate run.
- **Probabilities, not only answers.** For each version we’ll record how likely the model finds the full current value and the full old one, including where the answer ends. Those have to be reported separately. The old value can gain ground on the current one while both become less likely.
- **The analysis frozen first.** Before anyone sees an output.

If the swap works, we’ll know the numbers matter. We still won’t know what happens inside the network.

## 16. If you’re choosing a depth setting

- Write down the smallest gain that’s worth the wait before you test.
- Try one extra pass before you try five.
- Reorder the input first. Put the records that matter near the question and see what that alone does.
- Count the answers each setting fixes and the ones it breaks. The net hides both.
- Sort mistakes by type. A gain in one type can hide a problem in another.
- Shuffle the order of your records. If the score collapses, the model was leaning on order.
- If a written rule gives the right answer, run the rule.

## Appendix A. Accuracy at every depth

Latest-value task, percent right. The adjusted columns remove the share a random pick among the right locker’s tags would get.

| Passes | 6 × 16 | adjusted | 4 × 24 | adjusted | 3 × 32 | adjusted | SQuAD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 17.0 | 11.5 | 10.9 | 7.0 | 6.8 | 3.8 | 80.3 |
| 2 | 34.7 | 30.3 | 28.5 | 25.4 | 24.5 | 22.0 | 83.4 |
| 3 | 58.0 | 55.2 | 60.5 | 58.8 | 56.8 | 55.4 | 83.5 |
| 4 | 69.4 | 67.4 | 73.5 | 72.3 | 77.9 | 77.2 | 84.0 |
| 5 | 72.8 | 71.0 | 79.4 | 78.5 | 85.6 | 85.2 | 84.1 |
| 6 | 72.3 | 70.5 | 82.3 | 81.5 | 88.9 | 88.5 | 84.4 |
| 7 | 72.9 | 71.1 | 82.8 | 82.1 | 89.9 | 89.6 | 84.0 |
| 8 | 73.4 | 71.6 | 82.7 | 81.9 | 89.8 | 89.5 | 84.1 |

## Appendix B. Settings

| Setting | Value |
| --- | --- |
| Model | TML-d24-varloop-research, revision 422ff4f8 |
| Layers | 24, of which the middle 12 repeat |
| Passes in training | One to five in the ratio 1 : 2 : 6 : 2 : 1, then post-trained at three |
| Decoding | Most likely word each time. Sampling test at temperature 0.7, three tries per question |
| Questions run | One at a time |
| Grading | Exact match on the first line of the answer |
| Planned comparisons | 99.29% intervals for the seven depths against three. The 95% intervals in section 4 are descriptive |
| Repeat check | 350 to 400 questions rerun at a fixed setting in several of the runs. No output changed |

## Glossary

- **Pass:** one trip through the part of the model that repeats.
- **Layer visit:** one word going through one layer once. A rough stand-in for computation.
- **History:** one made-up set of records with its question.
- **Point:** one percentage point of accuracy.
- **Paired comparison:** the same questions at both settings, compared one by one.
- **Interval:** the range of true values that fit the data. Higher percentages mean wider, more cautious ranges.
- **Not resolved:** the data fit both an increase and a decrease.
- **Blind count:** a second count made before the reader has seen the first one’s results.

## Data and credits

TML-d24-varloop-research is made by Thinking Machines Lab and released under Apache 2.0. SQuAD is by Rajpurkar and colleagues. None of the records contain customer data.

**Public in full.** Four studies, with their questions, model outputs and scoring code: moving filler ([loop-01](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/loop-01)), numbered and shuffled records ([loop-02](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/loop-02)), and dated lookup and revisions ([loop-03](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/loop-03)).

**Public as counts.** The three main layouts, the runs past eight, persistence, sampling, the reading questions and the failed attempts are in [tr4](https://github.com/getsimpledirect/vinci-technical-reports/tree/main/reports/tr4). That folder has the totals, the fixed and broken counts, and a script that rebuilds the figures in this report from them. We haven’t released the individual questions and answers for these studies. You can check our arithmetic, but not our grading.

## Author Contributions

George Pu is the sole author. He directed the program, made the study decisions and is responsible for the claims in this report.

## Competing Interests and AI Assistance

George Pu is the founder of SimpleDirect, which ran these studies and builds AI products. The model we tested was made by another lab.

AI systems from OpenAI and Anthropic wrote and ran much of the experiment code, recounted the results ([section 14](#14-limits)) and helped draft and check this report. They aren’t authors, and their checks aren’t outside review. No one outside SimpleDirect has reviewed this report.

## References

1. Agrawal, K. K. (2026). *Breaking the Limit Cycle in Looped Transformers.* [Post, 3 December 2026](https://people.eecs.berkeley.edu/~krishna/kernel/limit-cycle.html).
2. Fu, T., et al. (2026). *Think-at-Hard: Selective Latent Iterations to Improve Reasoning Language Models.* Version 2, 26 April 2026. [arXiv:2511.08577v2](https://arxiv.org/abs/2511.08577v2).
3. Geiping, J., et al. (2025). *Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach.* [arXiv:2502.05171](https://doi.org/10.48550/arXiv.2502.05171).
4. Kohli, H., et al. (2026). *Loop, Think, & Generalize: Implicit Reasoning in Recurrent-Depth Transformers.* [arXiv:2604.07822](https://doi.org/10.48550/arXiv.2604.07822).
5. Liu, N. F., et al. (2024). *Lost in the Middle: How Language Models Use Long Contexts.* [TACL](https://doi.org/10.1162/tacl_a_00638).
6. Newcombe, R. G. (1998). *Interval estimation for the difference between independent proportions: comparison of eleven methods.* [Statistics in Medicine](https://doi.org/10.1002/%28SICI%291097-0258%2819980430%2917%3A8%3C873%3A%3AAID-SIM779%3E3.0.CO%3B2-I). Cited for the method (not read in full).
7. Rajpurkar, P., et al. (2016). *SQuAD: 100,000+ Questions for Machine Comprehension of Text.* [arXiv:1606.05250](https://doi.org/10.48550/arXiv.1606.05250) (not read in full).
8. Tango, T. (1998). *Equivalence test and confidence interval for the difference in proportions for the paired-sample design.* [Statistics in Medicine](https://doi.org/10.1002/%28SICI%291097-0258%2819980430%2917%3A8%3C891%3A%3AAID-SIM780%3E3.0.CO%3B2-B). Cited for the method (not read in full).
9. Thinking Machines Lab (2026). *TML-d24-varloop-research Model Card.* [Model card](https://www.thinkingmachines.ai/model-card/tml-d24-varloop-research/).
