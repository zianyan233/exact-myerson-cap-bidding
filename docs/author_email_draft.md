# Local email draft

**To** Yang Cai <yang.cai@yale.edu>, Haipeng Luo <haipengl@usc.edu>, Chen-Yu Wei <chenyu.wei@virginia.edu>, Weiqiang Zheng <weiqiang.zheng@yale.edu>

**Subject** Exact cumulative Myerson caps in the unknown-prior model of your EC paper

Dear Yang, Haipeng, Chen-Yu, and Weiqiang,

I have written a follow-up to *Is Online Linear Optimization Sufficient for Strategic Robustness?* Your bound on revenue through linearized regret against the zero bid led me to ask whether a bidder who learns the prior can remove the entire additive revenue allowance.

In your single-buyer, full-feedback model I obtain one bidder whose expected cumulative payments are at most the horizon times Myerson revenue at every deterministic horizon. It never bids above value. The construction uses an upper empirical quantile to choose each bid and a lower quantile for the weight update. Bidding zero until the first sufficiently high value funds the initial weights and the expected cost of exceptional histories.

One distinction surprised me. If the bidder promises the same cap separately on every round, the best feasible bidder in a stationary three-bid uniform market loses exactly 1/576 in utility per round. I also give a two-bid, two-round example with negative external pseudo-regret and excess revenue when overbidding is allowed. Three bids are necessary and sufficient with conservative bidding.

I would welcome your view on the relationship to Corollary 2 and Theorem 5 of v2, especially whether you know of an earlier exact cumulative bound for an unknown prior.

Best regards,

Yuanhongde Wang

[ORCID 0009-0002-0915-1481](https://orcid.org/0009-0002-0915-1481)
