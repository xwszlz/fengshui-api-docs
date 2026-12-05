# SHACL 验证报告

> 本页记录最近一次完整管线的实际结果；旧的分域统计不代表当前状态。

## 最近一次验证结果

| 项目 | 结果 |
|------|------|
| 验证数据 | `data/processed/ontology_merged.ttl` |
| 合并图规模 | 4,517 triples |
| SHACL 违规 | 250 条，涉及 91 个 focus node、43 种消息 |
| 完整管线 | 退出码 1，未通过 |
| 其它检查 | SPARQL 一致性、推理、命名及度量检查通过 |

违规主要涉及类层级对齐、GeoSPARQL 要素层级，以及实例约束。根因分析显示，部分形状以 `sh:targetClass` 选择实例，却在形状中检查 `rdfs:subClassOf` 类层级；地理形状还混合了类级和实例级约束。启用 RDFS inference 后，影响范围会扩大。

在本体维护者确认这些形状应针对类还是实例、以及期望的层级路径前，不应通过新增臆造的层级关系、删除约束或放宽门禁来消除违规。详细消息分布和根因记录在仓库根目录的 `BLOCKED.md`。

## 本地验证

从 `ontology-builder` 目录运行完整管线：

```bash
python run_full_pipeline.py
```

完整管线目前会因上述 SHACL 违规以非零状态结束；其它检查通过不代表 SHACL 门禁通过。也可以直接验证本轮合并图：

```bash
python -m src.pipeline.validate.main \
  --config config/namespaces.yaml \
  --shapes config/shacl_shapes \
  --data data/processed/ontology_merged.ttl
```

## 历史记录

旧报告曾记录 2025-11-27 的 7 条违规。该数字是历史结果，已被后续完整管线结果取代，不应作为当前质量状态或通过率使用。
