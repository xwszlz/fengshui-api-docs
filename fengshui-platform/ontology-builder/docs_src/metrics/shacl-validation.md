# SHACL 验证报告

> 本页记录最近一次完整管线的实际结果；旧的分域统计不代表当前状态。

## 最近一次验证结果

| 项目 | 结果 |
|------|------|
| 验证数据 | `data/processed/ontology_merged.ttl` |
| 合并图规模 | 4,511 triples |
| SHACL 违规 | 10 条，集中于 5 个地理关系的 domain/range 声明 |
| 完整管线 | 退出码 1，未通过 |
| 其它检查 | SPARQL 一致性、推理、命名及度量检查通过 |

修复前的 250 条违规源于 SHACL 将实例目标用于类层级检查。当前 `rdfs:subClassOf` 约束已改为类节点/类层级目标，并与实例属性形状分开；回归测试确认实例无需声明 `rdfs:subClassOf`，而类级层级约束仍然生效。

剩余违规为 `flowsInto`、`surrounds`、`facesTowards`、`protects`、`regulatesMicroclimate` 的 domain/range 断言缺失。SHACL 文件写有预期值，但源 ontology TTL 没有这些声明；由于关系语义尚未确认，不应臆造公理或降低门禁。验证器也已改为在 PySHACL 缺失、形状解析失败或执行异常时失败关闭。详细记录见仓库根目录的 `BLOCKED.md`。

## 本地验证

从 `ontology-builder` 目录运行完整管线：

```bash
python run_full_pipeline.py
```

完整管线目前会因上述 10 条 SHACL 违规以非零状态结束；其它检查通过不代表 SHACL 门禁通过。也可以直接验证本轮合并图：

```bash
python -m src.pipeline.validate.main \
  --config config/namespaces.yaml \
  --shapes config/shacl_shapes \
  --data data/processed/ontology_merged.ttl
```

## 历史记录

修复前报告曾记录 250 条违规；旧报告还记录过 2025-11-27 的 7 条违规。这些都是历史结果，不应作为当前质量状态或通过率使用。
