# SHACL 验证报告

> 本页记录最近一次完整管线的实际结果；旧的分域统计不代表当前状态。

## 最近一次验证结果

| 项目 | 结果 |
|------|------|
| 验证数据 | `data/processed/ontology_merged.ttl` |
| 原始输入 | 5 个核心本体，1,234 triples |
| 合并图规模 | 4,523 triples |
| SHACL 违规 | 0 |
| 完整管线 | 退出码 0，通过 |
| 其它检查 | SPARQL 一致性、推理、命名及度量检查通过 |

修复前的 250 条违规源于 SHACL 将实例目标用于类层级检查。当前 `rdfs:subClassOf` 约束已改为类节点/类层级目标，并与实例属性形状分开；回归测试确认实例无需声明 `rdfs:subClassOf`，而类级层级约束仍然生效。

此前剩余的 10 条违规来自 `flowsInto`、`surrounds`、`facesTowards`、`protects`、`regulatesMicroclimate` 的 domain/range 声明缺失。根据地理空间关系文档、SPARQL 示例和测试夹具中已有的定义，已在 raw 与 source 两份地理本体中声明这五个实际对象属性；SHACL 形状未放宽。验证器仍会在 PySHACL 缺失、形状解析失败或执行异常时失败关闭。详情见仓库根目录的 `BLOCKED.md`。

## 本地验证

从 `ontology-builder` 目录运行完整管线：

```bash
python run_full_pipeline.py
```

完整管线会重建合并图并运行 SHACL、SPARQL 一致性、推理、命名及度量检查。也可以直接验证本轮合并图：

```bash
python -m src.pipeline.validate.main \
  --config config/namespaces.yaml \
  --shapes config/shacl_shapes \
  --data data/processed/ontology_merged.ttl
```

## 历史记录

修复前报告曾记录 250 条违规；旧报告还记录过 2025-11-27 的 7 条违规。这些都是历史结果，不应作为当前质量状态或通过率使用。
