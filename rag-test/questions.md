# RAG test questions: 4 PDFs × 4 questions

Every answer below was checked against the text of the PDF. Page numbers are **PDF page numbers** (what a PDF viewer shows). Where the printed page number differs, it is given as "printed p. N".

Question types:
- **Fact**: one fact from one chunk
- **Multi-part**: several facts that sit close together
- **Multi-hop**: facts from two or more sections or pages
- **Conflict**: the document itself states two different values; a good answer notices
- **Negative**: tests whether the system says what the document does *not* do

---

## 1. Attention Is All You Need: `1706.03762v7.pdf` (Vaswani et al., 2017)

### Q1.1 (Fact)
**How many identical layers are in the Transformer's encoder and decoder stacks, and what output dimension do all sub-layers produce?**

**Expected answer:** Both the encoder and the decoder have N = 6 identical layers. All sub-layers and the embedding layers produce outputs of dimension d_model = 512. The decoder adds a third sub-layer that performs multi-head attention over the encoder output.
**Source:** p. 3, section 3.1 "Encoder and Decoder Stacks"
**Must contain:** `6`, `512`

### Q1.2 (Multi-part)
**How many attention heads does the base model use, and what are the per-head key/value dimensions and the feed-forward inner dimension?**

**Expected answer:** h = 8 heads; d_k = d_v = d_model / h = 64; the feed-forward inner layer has d_ff = 2048.
**Source:** p. 5, sections 3.2.2 (multi-head attention) and 3.3 (feed-forward networks)
**Must contain:** `8`, `64`, `2048`

### Q1.3 (Multi-hop)
**What hardware were the models trained on, and how long did the base and big models train?**

**Expected answer:** One machine with 8 NVIDIA P100 GPUs. Base models: 100,000 steps or 12 hours (about 0.4 s per step). Big models: 300,000 steps (3.5 days, about 1.0 s per step).
**Source:** p. 7, section 5.2 "Hardware and Schedule" (the 3.5 days also appears on p. 1 and p. 8)
**Must contain:** `8`, `P100`, `12 hours`, `3.5 days`

### Q1.4 (Conflict)
**What BLEU score did the big Transformer achieve on WMT 2014 English-to-French?**

**Expected answer:** The paper gives two numbers. The abstract (p. 1) and Table 2 (p. 8) say **41.8**, but the text of section 6.1 (p. 8) says **41.0**. A good answer reports 41.8 and points out that section 6.1 says 41.0.
**Source:** p. 1 (abstract), p. 8 (Table 2 and section 6.1)
**Must contain:** `41.8` (bonus if it also mentions `41.0`)

---

## 2. Berkshire Hathaway 2024 shareholder letter: `2024ltr.pdf`

### Q2.1 (Fact)
**How much did Berkshire pay the IRS in 2024, and what share of all US corporate tax payments was that?**

**Expected answer:** Four payments totalling $26.8 billion, about 5% of what all of corporate America paid. Berkshire also paid income taxes to foreign governments and to 44 states.
**Source:** p. 5
**Must contain:** `26.8 billion`, `5%`

### Q2.2 (Multi-hop)
**Which five Japanese companies does Berkshire invest in, when did it first buy, and how does the expected 2025 dividend income compare with the interest cost of its yen debt?**

**Expected answer:** ITOCHU, Marubeni, Mitsubishi, Mitsui and Sumitomo. First purchases were in July 2019. Expected 2025 dividend income is about $812 million, against about $135 million of interest on the yen-denominated debt.
**Source:** p. 10 (company names), p. 11 (July 2019, $812M, $135M)
**Must contain:** all five names, `July 2019`, `812`, `135`

### Q2.3 (Fact, narrative)
**What pay did Pete Liegl ask for when Berkshire bought Forest River, and when did Buffett first hear of the company?**

**Expected answer:** $100,000 a year in salary, plus an annual bonus of 10% of any earnings above what the company was then earning. Buffett first heard of Forest River on June 21, 2005, in a letter from an intermediary.
**Source:** p. 2, section "Pete Liegl – One of a Kind"
**Must contain:** `100,000`, `10%`, `June 21, 2005`

### Q2.4 (Fact, needle)
**How many cash dividends has Berkshire paid since 1965, and when and how much?**

**Expected answer:** Only one, on January 3, 1967: $101,755 in total, or 10¢ per A share.
**Source:** p. 6
**Must contain:** `one`, `January 3, 1967`, `101,755`

---

## 3. NIST AI Risk Management Framework 1.0: `NIST.AI.100-1.pdf` (January 2023)

### Q3.1 (Fact)
**What are the four functions of the AI RMF Core, and which one is cross-cutting?**

**Expected answer:** GOVERN, MAP, MEASURE and MANAGE. GOVERN is the cross-cutting function: it informs and is built into the other three.
**Source:** p. 25 (printed p. 20), section 5 and Fig. 5; also p. 8 (printed p. 3)
**Must contain:** `GOVERN`, `MAP`, `MEASURE`, `MANAGE`, GOVERN = cross-cutting

### Q3.2 (Multi-part)
**List the characteristics of trustworthy AI in the AI RMF. Which one is the base for the others?**

**Expected answer:** Valid and reliable; safe; secure and resilient; accountable and transparent; explainable and interpretable; privacy-enhanced; fair with harmful bias managed. **Valid & reliable** is a necessary condition and the base for the others. Accountable & transparent relates to all the other characteristics.
**Source:** p. 17 (printed p. 12), section 3 and Fig. 4
**Must contain:** all 7 characteristics; "valid and reliable" as the base

### Q3.3 (Negative + follow-up)
**Does the AI RMF set an acceptable level of risk (risk tolerance) for organizations? What should happen if a system presents unacceptable negative risk?**

**Expected answer:** No. The AI RMF can be used to prioritize risk, but it does **not prescribe risk tolerance**. Risk tolerance (the organization's readiness to bear risk to reach its objectives) is contextual and specific to the use case. Where significant negative impacts are imminent, severe harms are occurring, or catastrophic risks are present, development and deployment should stop in a safe manner until the risks can be managed.
**Source:** p. 12 (printed p. 7), section 1.2.2; p. 13 (printed p. 8), section 1.2.3
**Must contain:** "does not prescribe", stop / cease safely

### Q3.4 (Fact, front matter)
**When does NIST expect a formal review of the AI RMF, and how are versions numbered?**

**Expected answer:** A review with formal input from the AI community is expected no later than 2028. Versions use a two-number system: the first number is the generation (e.g. 1.0) and changes only with major revisions; minor revisions are tracked as ".n".
**Source:** p. 3 (unnumbered front matter, before the table of contents)
**Must contain:** `2028`, two-number versioning

---

## 4. Amazon EKS User Guide: `eks-ug.pdf` (3,523 pages, 2026 edition)

Printed page = PDF page − 35.

### Q4.1 (Multi-hop)
**How long does a Kubernetes minor version get standard and extended support on Amazon EKS, and what happens when extended support ends?**

**Expected answer:** 14 months of standard support from release on EKS, then 12 months of extended support (26 months in total). Extended support costs extra per cluster hour and is enabled by default. If the cluster has not been upgraded when extended support ends, it is upgraded automatically to the oldest version still in extended support.
**Source:** p. 3351 (printed p. 3316), "Understand the Kubernetes version lifecycle on EKS"; p. 3366 (printed p. 3331)
**Must contain:** `14 months`, `12 months`, auto-upgrade

### Q4.2 (Multi-part, needle)
**What is the maximum lifetime of an EKS Auto Mode node, and what is the largest `expireAfter` value you can set in a NodePool?**

**Expected answer:** 21 days. In a NodePool, `expireAfter` + `terminationGracePeriod` can't exceed 21 days, and `expireAfter` can't be set to `Never`. With the default 24-hour termination grace period, the largest `expireAfter` is **480h**.
**Source:** p. 113 (printed p. 78); p. 221 (printed p. 186)
**Must contain:** `21 days`, `480h`

### Q4.3 (Fact)
**Is the `aws-auth` ConfigMap still the recommended way to give IAM principals access to an EKS cluster?**

**Expected answer:** No. The `aws-auth` ConfigMap is deprecated. The recommended method is **access entries**.
**Source:** p. 1363 (printed p. 1328)
**Must contain:** "deprecated", "access entries"

### Q4.4 (Multi-part)
**Is the EKS cluster API server endpoint public or private by default, and how is access secured?**

**Expected answer:** Public to the internet by default. Access is secured by a combination of AWS IAM and native Kubernetes RBAC. You can enable the private endpoint (so nodes and IAM principals reach the cluster from inside the VPC) and then disable the public endpoint if you want.
**Source:** p. 1233–1234 (printed p. 1198–1199), "Cluster endpoint access"; p. 1147 (printed p. 1112)
**Must contain:** "public" by default, IAM, RBAC
