# 关联文件推荐的离线对照实验

本实验检验一个可观察的问题：给出历史提交的部分文件，能否把隐藏的另一个文件排进前三？实验对象是公开项目 [Pallets Click 8.1.7](https://github.com/pallets/click/tree/874ca2bc1c30d93a4ac6e36a15ed685eafe89097)。实验只使用本地 Git 元数据。

## 数据如何切分

1. 在固定版本的第一父提交链上往回取 100 步，以 [22d3886](https://github.com/pallets/click/commit/22d3886f47feab6c3bfa93810fbd2bfb13f513c3) 为训练截止点。训练索引只采用该点及其祖先中最近 300 条符合条件的提交。两种方法共用同一份训练数据。
2. 测试取截止点以后的第一父链非合并提交。34 条中有 20 条改动了 2 至 30 个可统计文件。每条用固定种子 42 和提交 SHA 隐藏一个文件，其余文件作为查询，同时从两种方法的候选中剔除。
3. 共变更法按最强来源关系排序，至少需有 2 次共同提交。对照方法按文件在训练期出现的次数排序。比较两者的 Hit@3，即隐藏文件出现在前三的提交比例。没有候选也计入分母。

| 方法 | 命中 | Hit@3 |
|---|---:|---:|
| 历史共变更 | 12 / 20 | 60% |
| 历史修改次数最高的文件 | 8 / 20 | 40% |

[逐条输出](click-8.1.7-results.json)记录了 20 条提交的 SHA、被隐藏的路径和两种方法各自的前三名。共变更在这一次切分中多命中 4 条。样本来自单一仓库，数量较少，且包含文档等非源码路径。此实验衡量找回共同修改文件的能力，没有验证文件确实需要联动修改、真实评审效率或软件缺陷。

## 复跑

扩展实验沿用同一批 Click 提交，加入 Requests，并分开比较源码、测试、文档与其他文件。见[双仓库排序对照与失败案例](ranking-by-file-type.md)。

在 ChangeScope 仓库根目录执行。Click 需为含该标记的完整克隆。以下命令不需要 GitHub token。

```bash
git clone --bare --branch 8.1.7 --single-branch https://github.com/pallets/click.git ../click-8.1.7.git
python -m prototype.evaluate --repo ../click-8.1.7.git --tip 874ca2bc1c30d93a4ac6e36a15ed685eafe89097 --train-limit 300 --test-span 100 --top 3 --seed 42 --details
```
