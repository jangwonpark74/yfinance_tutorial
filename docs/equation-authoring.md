# Authoring equations

Use LaTeX to write equations, not Unicode approximations or screenshots.

- In numbered Python lesson docstrings, use a raw docstring and the inline delimiter pair `\(\)` or the display delimiter pair `\[\]`. Leave backticked Python, CLI commands, dates, money amounts, and numeric table output as code or ordinary text.
- In Python walkthrough and glossary strings, escape the backslashes or use raw strings. Keep existing variable definitions and units with the formula.
- In Markdown use dollar delimiters for inline math and a separate double-dollar block for display math, as used in the [volatility desk guide](volatility-measures.md).
- For a hand-authored HTML exercise, generate the MathML with `equation_markup.mathml` and keep its `application/x-tex` annotation together with the MathML element. Use the generated HTML rather than embedding a browser script.

Run `make guide` after editing the numbered lessons. Both the historical site and the student archive use the shared renderer. It converts LaTeX to native MathML during the build and retains the original TeX in the MathML annotation. A current MathML-capable browser needs no network access to display it.
