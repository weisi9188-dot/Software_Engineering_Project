# PR 文件推荐排序对照

两个公开仓库共 44 条留出样本。原有的共变更比例排序命中 22 条，考虑样本量的 Wilson 排序命中 21 条，按文件修改次数排序命中 11 条。**继续使用原有默认排序**。展示结果时，除比例外保留共同提交数和分母，并对源文件修改少于 5 次的关系标明样本少。5 次是显示提示的阈值，不参与默认排名。

## 可重复的比较

两仓使用相同的第一父链 100 步切分、最多 300 条历史提交、最小支持次数 2、最多 30 个变更文件、种子 42 和前三名命中指标。沿用上一轮隐藏一个路径的规则，并在三种方法间使用完全相同的查询和训练集。Click 的 20 条样本与上一轮逐条对应。Requests 有 24 条符合条件的样本，训练窗口有 299 条纳入计数。

- **原排序**按最强来源的历史共同修改比例排序，平分时优先共同提交多的候选。
- **Wilson 排序**使用同一候选及证据，将排名依据换为 Wilson 二项比例区间的下界（z = 1.96）。例如 2/2 的下界低于 18/25。此处仅将下界作为排序分数；Git 提交通常并非独立抽样。
- **热点对照**使用训练期修改次数最多且未出现在输入中的文件。
- 本实验只改变排序方法，使用固定训练索引的历史路径。没有用测试提交的文件树修正候选，也没有测量真人审查效果。

| 仓库及隐藏文件类型 | 样本 | 原排序命中 | Wilson 命中 | 热点命中 |
|---|---:|---:|---:|---:|
| Click · 源码 | 9 | 3 | 3 | 2 |
| Click · 测试 | 1 | 0 | 0 | 0 |
| Click · 文档 | 6 | 5 | 5 | 5 |
| Click · 其他 | 4 | 4 | 4 | 1 |
| Requests · 源码 | 8 | 4 | 4 | 0 |
| Requests · 测试 | 3 | 2 | 2 | 0 |
| Requests · 文档 | 3 | 2 | 2 | 3 |
| Requests · 其他 | 10 | 2 | 1 | 0 |
| **总计** | **44** | **22** | **21** | **11** |

按隐藏路径判类，先检查测试目录、测试命名和 conftest，再检查文档目录、文档扩展名和说明文件，其次检查已列出的源码扩展名，其余归入其他。完整规则见 [evaluate.py](../../prototype/evaluate.py)。在这批样本中，两种共变更排序在源码和测试上命中数相同。测试文件只有 4 条，无法据此认定哪一种方法能稳定找到漏改的测试。

## 两个未命中的例子

- [Click 的一次变更](https://github.com/pallets/click/commit/fb7c6dbab505)隐藏了 `src/click/__init__.py`。该路径在训练窗口出现 14 次，原排序把它放在第 5 名。这是已经找到、却没有进入前三的情况。
- [Requests 的一次变更](https://github.com/psf/requests/commit/8112fcc7beb1)隐藏了 `.pre-commit-config.yaml`。它在训练窗口中出现 0 次，三种方法都没有可用的历史证据来推荐它。调整排序无法解决这一类遗漏。

## 输入与输出

[Click 逐条结果](click-8.1.7-rank-comparison.json)和[Requests 逐条结果](requests-2.32.3-rank-comparison.json)包含训练截止提交、每次隐藏的文件、候选、是否有训练历史和原排序名次。在 ChangeScope 根目录运行以下命令可复算。只需要 Git 历史，无需运行被分析项目的代码。

```bash
git clone --bare --single-branch --branch 8.1.7 https://github.com/pallets/click.git ../click-eval.git
git clone --bare --single-branch --branch v2.32.3 https://github.com/psf/requests.git ../requests-eval.git
python -m prototype.evaluate --repo ../click-eval.git --tip 874ca2bc1c30d93a4ac6e36a15ed685eafe89097 --details
python -m prototype.evaluate --repo ../requests-eval.git --tip 0e322af87745eff34caffe4df68456ebc20d9068 --details
```
