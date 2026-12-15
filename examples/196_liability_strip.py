r"""Put two promises on today’s balance sheet

How much capital would cover $40 in five years and $80 in ten years under the model?

Discount each payment at its own maturity’s proxy, then sum present dollars rather than face dollars.

Raise only the five-year yield. Which payment value is untouched?

Quoted benchmark yields stand in for effective annual spot rates. The result is not an actuarial valuation or a bootstrapped discount curve.

Theory
------
**Bring both obligations to today’s date.** Discount the five-year payment at its own rate and
the ten-year payment at its rate. Add the present values to find the reserve needed today. The
sum of the promised amounts belongs on the future payment calendar.

At zero rates the two claims cost $120 together. At positive rates their PV is lower; changing only the ten-year rate does not change the amount of cash owed in either year.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + liability strip", "Liability PV USD", 3)


def fetch():
    return d.capture(d.CURVE)


def explore(frame):
    _, _, near, far = d.obligations(frame)
    return d.rows(
        {"5Y claim USD": near, "10Y claim USD": far, "Liability PV USD": near + far}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
