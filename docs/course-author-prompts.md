# Editorial prompts for the quant research course

Use these for a new edition or one revision. Replace bracketed fields, attach the named source files, and ask for actual edits in the checkout when implementation is intended. Keep proposed checks separate from checks actually run.

## 1. Review and improve an edition

> Act as a quant instructor, Python reviewer and course editor. Inspect [checkout], the numbered scripts, the learning path and their runnable entry points. Our audience is [learner], who should be able to [observable decision or skill] using [available tools]. Build a table of prerequisites, what each stage produces, where a beginner could get stuck and how mastery is assessed. Reproduce the three most consequential gaps on small, original inputs. Cite file and symbol for each. Implement the smallest coherent improvements to code and lessons. Replay the affected examples, inspect generated pages and report exact checks, limits and remaining editorial decisions. Keep existing authors’ work and offline commands intact.

## 2. Teach one concept and assess transfer

> Revise [lab and source] for [level]. Start with a decision a researcher must make. Invent a three-to-five-row input with units, including one missing value or deliberately tempting mistake. Ask the learner to predict one row before running Python. Show the actual runnable code, a hand calculation, one intermediate value and an interpretation in plain language. Then change one input and ask for a fresh prediction. Put the hint and solution after the question. State a measurable pass criterion. Execute the calculation and reconcile the published answer with unrounded output. Mark every invented value as synthetic.

## 3. Audit an experiment for leakage and false discoveries

> Audit [strategy, ledger and input provenance]. Trace a single observation through feature timestamp, last training outcome, signal, order submission, fill and exit. Identify all opportunities to choose a universe, threshold or model after seeing an outcome. Perturb a future observation and verify earlier decisions are unchanged. Compare with cash and an exposure-appropriate matched benchmark. Recalculate both sides of costs, participation, drawdown and a dependence-aware interval on paired observations. Give the row that would falsify each claim. Keep losses and no-fill periods. Deliver a reproducible counterexample or explicit evidence for every material finding.

## 4. Build a graded expert assignment

> Starting with [numbered labs], give learners a research question they can reject. Freeze universe, horizon, comparator, costs and primary metric before revealing the held-out results. Require a dated ledger, one independently reconciled trade, a stress experiment and a one-page decision memo. Write a ten-point rubric with partial credit, a hint for a timing error and a worked answer that can receive full credit with a negative result. Run the solution from the student entry point and verify its reported figures. Explain which conclusions apply only to the supplied scenario.

## 5. Prepare a customer package and product description

> Inspect the exact [candidate archive], not just the repository. Inventory teaching text, source, inputs, outputs, embedded charts, screenshots and third-party dependencies. Record origin and any documented distribution permission for each class. Use original synthetic inputs for the paid build wherever commercial rights are unconfirmed. Generate all displayed values from those inputs. Build from an explicit inclusion list, extract to a clean directory, check links and replay every lab without network access. Draft a factual sales description naming the audience, prerequisites, delivered materials and a representative assignment. Omit expected profits and comparative rankings without independent evidence. Report exactly what still needs the publisher’s decision.

## 6. Tutor without revealing the answer

> I am on [lab] and my prediction is [prediction]. Here is my code and output: [submission]. Check units, time alignment, handling of missing values and interpretation. Ask me one question that exposes my first incorrect assumption. Give one next-step hint and wait for my revision. After I submit it, grade correctness, use of pandas, readability and generalizability. Give me one new input that distinguishes my revised approach from a superficially correct solution.
