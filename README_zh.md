# Myerson 最优拍卖与统一保留价拍卖的收入差距：三角分布下 3 个与 4 个买家情形的确定

**一项由 AI 辅助完成、全部可复现的机制设计研究**

中央财经大学人工智能与数字财经研究中心（CUFE AI²F）开源项目 · [https://ai2f.org.cn](https://ai2f.org.cn/) · [English README](README.md)

![三角分布实例下，3 个与 4 个买家的情形已被确定](figures/fig1_ratio_by_buyers.png)

---

## 一段话说清楚

卖方把一件物品卖给 n 个估值相互独立、分布正则的买家。Myerson 拍卖收入最高（记为 OPT），但要对不同买家区别对待；现实中更常用的是对所有买家设同一个保留价的二价拍卖（记为 AR）。简单拍卖在最坏情况下会损失多少收入？两者之比的上确界 Γ = sup OPT/AR 是算法机制设计中的一个知名公开问题，目前已知 **2.16364 ≲ Γ ≤ 2.6202**，所有已知的下界构造都用“三角分布”。本仓库用计算机辅助的分支定界证明：**在三角分布实例中，2 个买家时最坏比值恰为 2，3 个买家时在 2.136076 到 2.13608 之间，4 个买家时在 2.159604 到 2.15970 之间。** 也就是说，Jin、Lu、Tang、Xiao（SIAM 计算期刊 2020）给出的 3 买家和 4 买家实例在三角分布中已是最优，任何超过 2.1597 的三角实例至少需要 5 个买家。就我们检索所及，这些上界此前没有人给出。

## 主要结果

| 买家数 n | 下界（精确有理数算术验证） | 上界（分支定界） | 状态 |
|---|---|---|---|
| 2 | 2 | 2 | 已确定（证明见 [PROOF.md](PROOF.md)） |
| 3 | 2.136076 | **2.13608** | 确定到小数点后五位；上界为新结果 |
| 4 | 2.159604 | **2.15970** | 确定到小数点后四位；上界为新结果 |
| 5 | 2.163190 | 未解决 | 数值最优 2.163199 |
| 6 | 2.163595 | 未解决 | 数值最优 2.163604 |
| 9 | 2.163638 | 未解决 | 数值最优 2.163641 |
| 任意 n（即 Γ 本身） | 约 2.16364（他人结果，[mithril-logic](https://github.com/mithril-logic/anonymous-reserve-gap)） | 2.6202（他人结果，Jin 等 STOC 2019） | 未解决 |

**本仓库的新内容**：3 个和 4 个买家的上界；用于压缩搜索空间的三条结构引理（[PROOF.md](PROOF.md) 中的引理 B、C、D）；以及对此前所有可检验数值结论的独立复现。

**不是本仓库的新内容**：Γ 的下界约 2.16364（最早由公开仓库 mithril-logic/anonymous-reserve-gap 给出）、3 买家和 4 买家实例（Jin 等）、引理 A（Jin 等论文的引理 9）。这些我们都做了复现并注明出处。

## 问题的来龙去脉

![Γ 的已知上下界随时间的变化](figures/fig2_history_of_bounds.png)

* **Hartline 与 Roughgarden（EC 2009）** 提出问题，证明 2 ≤ Γ ≤ 4。
* **Alaei 等（arXiv 2015；GEB 2019）** 把上界降到 e。
* **Jin、Lu、Qi、Tang、Xiao（arXiv 2018；STOC 2019）** 证明 Γ ≤ 2.6202。
* **Jin、Lu、Tang、Xiao（arXiv 2018；SIAM J. Comput. 2020）** 用三角分布推翻了“Γ = 2”的猜想：3 个买家 2.1361，4 个买家 2.1596，并猜想最坏情形是三角分布且需要无穷多个买家。
* **mithril-logic/anonymous-reserve-gap（GitHub，2026）** 用 11 个买家的三角分布链给出 Γ ≥ 2.1636405 的严格验证。
* 该问题被列入 EC 2026 研讨会“AI 驱动的经济与计算研究”的公开问题库 [aieconcs/econcs-bench](https://github.com/aieconcs/econcs-bench)。

本仓库没有改变 Γ 的上下界，回答的是题库列为“进展”的一个更窄的问题：**固定买家数时，差距的确切值是多少**（限于三角分布）。

## 证明思路（简版）

四条引理把 n 个买家的三角实例压缩为 2n − 3 个自由参数：

1. **引理 A：最优保留价一定落在某个买家的最高估值上**（Jin 等的引理 9）。相邻两个原子之间 AR 严格递增，所以只需检查有限个保留价。
2. **引理 B：估值最高的买家可以取为等收入分布** F(p) = p/(p+1)。
3. **引理 C：估值最低的买家可以取为确定值。**
4. **引理 D：单调性。** AR 关于每个买家的参数单调不减，因此盒子左下角的 AR 是整个盒子的下界。

![最优保留价总在原子处取到](figures/fig3_reserve_revenue_curve.png)

然后用分支定界把剩余参数空间切成小盒子，逐个证明盒子内的 OPT/AR 不超过目标值。最后一个买家的取值用一维解析扫描处理，不切盒子；参数趋于无穷的区域用对买家数的归纳处理。

![3 个买家不可能超过 2.13608 的证明：77,956 个通过验证的盒子](figures/fig5_branch_and_bound_n3.png)

n = 3 用 155,911 个盒子、不到 1 秒；n = 4 用约 3.55 亿个盒子，在 2 核云服务器上约 23 分钟。两组对照实验把目标值故意设在真实最优值以下，程序如预期无法完成证明，说明它不会误报。细节见 [PROOF.md](PROOF.md) 和 [RESULTS.md](RESULTS.md)。

## 为什么 5 个买家之后几乎不再增加

![每多一个买家，贡献约缩小十倍](figures/fig4_contributions_decay.png)

在最好的 9 买家实例中，所有原子约束 AR(v_i) = 1 全部取等，每多一个买家对收入的贡献约为前一个的十分之一。数值上，三角分布中的最优值在约 2.16364 处饱和。两项专门设计的证伪检验（结构完全不同的随机起点；比三角分布更一般的、收入曲线有两个折点的正则分布族）都没有找到更高的值。这是**证据，不是证明**：5 个及以上买家的上界仍是开放问题。

## 研究是怎么做出来的：AI 辅助，每一步由程序检验

![研究流程](figures/fig0_workflow.png)

本项目的搜索、引理、证明代码和文档由 AI 模型（Anthropic Claude）辅助完成，由维护者指导并发布。我们明确说明这一点，因为方法本身就是贡献的一部分：一名研究者在没有 GPU、没有数据的条件下，针对领域专家列出的“适合 AI 攻关”的公开问题，得到了任何人几分钟内都能复核的结果。

我们定下的原则是：**只保留能被程序独立检验的结论**。下界用精确有理数算术验证，上界用分支定界加“必须失败”的对照实验验证，引理有书面证明并在随机实例上做数值核对，新颖性靠文献检索确认并注明所有他人成果。

完整过程，包括失败的尝试和我们犯过并改正的错误，见 [docs/AI_ASSISTED_WORKFLOW.md](docs/AI_ASSISTED_WORKFLOW.md)；对他人已有结果的逐项独立复核见 [docs/VERIFICATION_OF_PRIOR_RESULTS.md](docs/VERIFICATION_OF_PRIOR_RESULTS.md)。

## 局限（如实说明）

* **计算机辅助证明，未使用区间算术。** 分支定界用双精度浮点数，每次比较保留 10⁻⁹ 的相对余量，概率只用正项累加计算；尚未形式化验证，用区间算术重跑是自然的下一步。
* **有一个分析性的界只做了数值核对，没有证明**（中点公式余项所用的二阶导数下界，见 [src/second_derivative_check.py](src/second_derivative_check.py)）。
* **只针对三角分布。** 三角分布是否是所有正则分布中的最坏情形，仍是 Jin 等提出的猜想。
* **5 个及以上买家未解决。** 2 个 CPU 核无法完成 5 个买家的分支定界，原因见 [RESULTS.md](RESULTS.md)。
* **尚未经过同行评审。** 欢迎提 issue 指正。

## 引用

```bibtex
@software{cufe_ai2f_myerson_ar_small_n_2026,
  title        = {Myerson vs. Anonymous Reserve: the 3- and 4-buyer cases, settled within triangular instances},
  author       = {Chen, Bo},
  organization = {CUFE Institute for AI \& Digital Finance, Central University of Finance and Economics},
  year         = {2026},
  url          = {https://github.com/songhai-dg/myerson-ar-small-n},
  note         = {AI-assisted (Anthropic Claude); computer-assisted proof}
}
```

## 关于中央财经大学人工智能与数字财经研究中心

中央财经大学人工智能与数字财经研究中心（CUFE Institute for AI & Digital Finance，CUFE AI²F）设于中央财经大学国家财经战略研究院，研究方向涵盖人工智能、数字财经、碳市场与经济决策支持，并持续发布开源研究工具。网站：[ai2f.org.cn](https://ai2f.org.cn/)。

## 关键词

机制设计 · 拍卖理论 · Myerson 拍卖 · 最优拍卖 · 统一保留价 · 二价拍卖 · 收入差距 · 近似比 · 简单机制与最优机制 · 正则分布 · 三角分布 · 等收入分布 · 算法博弈论 · 经济与计算 · 计算机辅助证明 · 分支定界 · 精确有理数算术 · AI 辅助科研 · AI for Science · 大模型 · Claude · econcs-bench

## 许可证

MIT，见 [LICENSE](LICENSE)。
