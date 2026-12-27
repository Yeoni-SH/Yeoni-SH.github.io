---
title: "Air Freight Chargeable Weight vs Sea LCL: Cost Comparison"
short: "Air chargeable weight vs sea LCL"
description: "How air chargeable weight (1:6000) and LCL W/M revenue tons are calculated, with a cost comparison table and break-even point in USD."
keywords: ["chargeable weight calculator", "volumetric weight air freight", "LCL freight calculator", "W/M revenue ton", "167 kg per CBM", "air vs sea freight", "LCL minimum charge"]
calc_tabs: ["lcl"]
base_date: 2026-12-20
updated: 2026-12-27
---

# Air chargeable weight vs sea LCL

> Air freight is billed by the **kilogram** and sea LCL by the **revenue ton (R/T)**. In air freight, 1 CBM counts as at least 166.67 kg. In LCL, 1 CBM counts as at least 1 R/T.

## Air: chargeable weight

```
Volumetric weight (kg) = CBM × 166.67   (1:6000 rule, L×W×H cm ÷ 6000)
Chargeable weight      = the larger of actual and volumetric weight, rounded up
Air cost               = chargeable weight × (freight + surcharges + per-kg fees) + fixed fees
```

- In imperial units the same rule is cubic inches ÷ 166.
- Express couriers often divide by 5000 (200 kg per CBM), which gives a higher volumetric weight. Ask which divisor applies.
- Airlines may round to 0.5 kg or 1 kg. The calculator rounds up to 1 kg.

## Sea LCL: weight or measurement (W/M)

```
Revenue tons (R/T) = the larger of CBM and metric tons
Minimum            = usually 1 R/T
LCL cost           = R/T × (ocean freight + CFS and terminal charges) + fixed fees
```

## Cost comparison with example rates

Rates are **examples only**. Air: USD 4.80 freight + 1.20 surcharge + 0.25 fees per kg, and USD 90 fixed. LCL: USD 45 freight + 35 local charges per R/T, and USD 130 fixed.

| Actual weight | Volume | Air billed | Air cost | LCL billed | LCL cost | Cheaper |
| --- | --- | --- | --- | --- | --- | --- |
| 1,200 kg | 12 CBM | 2,000 kg | $12,590.00 | 12 R/T | $1,090.00 | LCL (−91.3%) |
| 400 kg | 5 CBM | 834 kg | $5,302.50 | 5 R/T | $530.00 | LCL (−90.0%) |
| 100 kg | 0.5 CBM | 100 kg | $715.00 | 1 R/T | $210.00 | LCL (−70.6%) |
| 25 kg | 0.1 CBM | 25 kg | $246.25 | 1 R/T | $210.00 | LCL (−14.7%) |
| 19 kg | 0.1 CBM | 19 kg | $208.75 | 1 R/T | $210.00 | Air (−0.6%) |
| 10 kg | 0.05 CBM | 10 kg | $152.50 | 1 R/T | $210.00 | Air (−27.4%) |

## Where is the break-even point?

- **Below 1 CBM**, LCL costs the minimum of USD 210. Air costs USD 6.25 per kg plus USD 90, so the two meet at `(210 − 90) ÷ 6.25 = 19.2 kg`.
- **Above 1 CBM**, each CBM adds about USD 1,042 by air (166.67 kg × 6.25) and USD 80 by LCL. That is about 13 times more.
- Air still makes sense for very small, urgent or high-value cargo. Put a price on the time difference (stock cost, lost sales, late penalties) and add it to the comparison.

## Common mistakes

- **Entering only the actual weight.** Light, bulky cargo is billed by volume.
- **Comparing a per-kg rate with a per-CBM rate.** Compare total cost, or convert both to the same unit.
- **Forgetting the LCL minimum.** 0.3 CBM is normally billed as 1 R/T.
- **Leaving out destination charges.** LCL often has CFS, handling and delivery order fees at destination that are not in the quote.

## Try it in the calculator

- **9. Air / LCL tab**: enter weight, volume and your quoted rates to see both totals, the difference and the billing basis. You can load the cargo from the Pallet tab. Freight is entered in USD and local charges in Korean won (KRW), so convert local charges at the exchange rate shown there.

## FAQ

**Q. How many kg is 1 CBM in air freight?**
166.67 kg under the 1:6000 rule, and 200 kg under 1:5000.

**Q. What does W/M mean?**
Weight or measurement. The carrier bills whichever is larger: 1.2 t and 8 CBM is 8 R/T, while 1.2 t and 0.9 CBM is 1.2 R/T.

**Q. When should I move from LCL to a full container?**
When the LCL total passes the all-in cost of one container. See [LCL vs FCL break-even](./11-lcl-vs-fcl-switch.html).
