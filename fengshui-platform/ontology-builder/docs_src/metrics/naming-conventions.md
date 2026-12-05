# 命名规范

> HFSCO 本体的统一命名规范，确保跨团队、跨工具的一致性。

---

## 核心原则

| 原则 | 说明 |
|------|------|
| **语义清晰** | 名称应准确反映实体语义 |
| **一致性** | 同类元素遵循统一模式 |
| **可读性** | 人类可读，便于调试和维护 |
| **机器友好** | 符合 URI/SPARQL 解析规范 |

---

## 命名模式对照表

| 元素类型 | 规范 | 正则 | 示例 | 反例 |
|----------|------|------|------|------|
| **类** | PascalCase | `^[A-Z][a-zA-Z0-9]*$` | `FengShuiEntity`, `XueChang`, `ChineseGrimAge` | `fengShuiEntity`, `xue_chang`, `chinese-grimage` |
| **对象属性** | camelCase 动词开头 | `^[a-z]+([A-Z][a-zA-Z0-9]*)*$` | `hasPart`, `flowsInto`, `appliesTheory`, `hasAuspiciousnessLevel` | `HasPart`, `flows_into`, `has_auspiciousness_level` |
| **数据属性** | camelCase 名词/形容词开头 | `^[a-z]+([A-Z][a-zA-Z0-9]*)*$` | `hasCoordinate`, `hasElevation`, `hasTimeRange`, `isAuspicious` | `HasCoordinate`, `has_coordinate`, `has_coordinate_value` |
| **实例** | kebab-case | `^[a-z0-9]+(-[a-z0-9]+)*$` | `xue-chang-longchuan`, `case-longchuan-001`, `asset-fieldnotes-001` | `xueChangLongchuan`, `case_longchuan_001`, `Asset_FieldNotes_001` |
| **枚举值** | PascalCase | `^[A-Z][a-zA-Z0-9]*$` | `DaJi`, `Ji`, `Ping`, `Xiong`, `DaXiong` | `da_ji`, `DA_JI`, `da-ji` |

---

## 命名空间前缀映射

| 前缀 | IRI | 用途 |
|------|-----|------|
| `hfsco` | `http://huyanzhao.org/ontology/hfsco#` | 核心上层本体 |
| `hfsco-yj` | `http://huyanzhao.org/ontology/hfsco/yijing#` | 易学时空 |
| `hfsco-geo` | `http://huyanzhao.org/ontology/hfsco/geography#` | 地理环境 |
| `hfsco-eco` | `http://huyanzhao.org/ontology/hfsco/ecology#` | 人文生态 |
| `hfsco-act` | `http://huyanzhao.org/ontology/hfsco/actuarial#` | 精算生存 |
| `hfsco-ext` | `http://huyanzhao.org/ontology/hfsco/extension#` | 扩展/案例/资产 |

---

## IRI 构造规则

### 类 IRI
```
{prefix}:{PascalCase类名}
```
示例: `hfsco:FengShuiEntity`, `hfsco-yj:XueChang`, `hfsco-act:ChineseGrimAge`

### 对象属性 IRI
```
{prefix}:{camelCase动词开头}
```
示例: `hfsco:hasPart`, `hfsco-yj:faces`, `hfsco-geo:flowsInto`

### 数据属性 IRI
```
{prefix}:{camelCase名词开头}
```
示例: `hfsco:hasCoordinate`, `hfsco-yj:hasAuspiciousnessLevel`, `hfsco-act:hasCIndex`

### 实例 IRI
```
{prefix}:{kebab-case}
```
示例: `hfsco-yj:xue-chang-longchuan`, `hfsco-ext:case-longchuan-001`

### 扩展实例 (案例/资产/标准)
```
hfsco-ext:{类型前缀}-{kebab-case}
```
| 类型 | 前缀 | 示例 |
|------|------|------|
| CaseStudy | `case` | `hfsco-ext:case-longchuan-001` |
| DataAsset | `asset` | `hfsco-ext:asset-fieldnotes-001` |
| Standard | `std` | `hfsco-ext:std-gb-t-12345` |

---

## 标签规范

### 双语标签 (强制)
```turtle
rdfs:label "中文标签"@zh, "English Label"@en ;
```

### 注释 (强制)
```turtle
rdfs:comment "定义：...；约束：...；示例：..."@zh ;
```

### 来源 (强制)
```turtle
dcterms:source "《青囊经》/专家评审会议纪要/数据集ID" ;
```

### 生成活动 (强制)
```turtle
prov:wasGeneratedBy "OntologyEngineer:v0.1:2025-11-27" ;
```

---

## SHACL 验证规则

```turtle
# 类名 PascalCase
hfsco:ClassNamingPascalCase a shacl:NodeShape ;
    shacl:targetClass owl:Class ;
    shacl:sparql [
        shacl:message "类名必须符合 PascalCase 规范"@zh ;
        shacl:select """
        PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
        SELECT $this ?localname WHERE {
            $this a owl:Class .
            BIND(STRAFTER(STR($this), STR(hfsco:)) AS ?localname)
            FILTER (!REGEX(?localname, '^[A-Z][a-zA-Z0-9]*$'))
            FILTER (!STRSTARTS(STR($this), 'http://huyanzhao.org/ontology/hfsco'))
        }
        """
    ] .

# 对象属性 camelCase 动词开头
hfsco:ObjectPropertyCamelCase a shacl:NodeShape ;
    shacl:targetClass owl:ObjectProperty ;
    shacl:sparql [
        shacl:message "对象属性名必须符合 camelCase 且以动词开头"@zh ;
        shacl:select """
        PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
        SELECT $this ?localname WHERE {
            $this a owl:ObjectProperty .
            BIND(STRAFTER(STR($this), STR(hfsco:)) AS ?localname)
            FILTER (!REGEX(?localname, '^[a-z]+([A-Z][a-zA-Z0-9]*)*$'))
            FILTER (!STRSTARTS(STR($this), 'http://huyanzhao.org/ontology/hfsco'))
        }
        """
    ] .

# 数据属性 camelCase 名词开头
hfsco:DatatypePropertyCamelCase a shacl:NodeShape ;
    shacl:targetClass owl:DatatypeProperty ;
    shacl:sparql [
        shacl:message "数据属性名必须符合 camelCase 且以名词/形容词开头"@zh ;
        shacl:select """
        PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
        SELECT $this ?localname WHERE {
            $this a owl:DatatypeProperty .
            BIND(STRAFTER(STR($this), STR(hfsco:)) AS ?localname)
            FILTER (!REGEX(?localname, '^[a-z]+([A-Z][a-zA-Z0-9]*)*$'))
            FILTER (!STRSTARTS(STR($this), 'http://huyanzhao.org/ontology/hfsco'))
        }
        """
    ] .

# 实例 kebab-case
hfsco:InstanceKebabCase a shacl:NodeShape ;
    shacl:targetClass owl:NamedIndividual ;
    shacl:sparql [
        shacl:message "实例名必须符合 kebab-case 规范"@zh ;
        shacl:select """
        PREFIX hfsco: <http://huyanzhao.org/ontology/hfsco#>
        SELECT $this ?localname WHERE {
            $this a owl:NamedIndividual .
            BIND(STRAFTER(STR($this), STR(hfsco:)) AS ?localname)
            FILTER (!REGEX(?localname, '^[a-z0-9]+(-[a-z0-9]+)*$'))
            FILTER (!STRSTARTS(STR($this), 'http://huyanzhao.org/ontology/hfsco'))
        }
        """
    ] .
```

---

## 常见错误与修正

| 错误类型 | 错误示例 | 正确示例 | 修正建议 |
|----------|----------|----------|----------|
| 类名用 snake_case | `feng_shui_entity` | `FengShuiEntity` | 改为 PascalCase |
| 属性名用 PascalCase | `HasPart` | `hasPart` | 首字母小写 |
| 属性名用 snake_case | `has_coordinate` | `hasCoordinate` | 改为 camelCase |
| 实例用 PascalCase | `XueChangLongchuan` | `xue-chang-longchuan` | 改为 kebab-case |
| 实例用 snake_case | `xue_chang_longchuan` | `xue-chang-longchuan` | 下划线改连字符 |
| 数据属性用动词开头 | `getCoordinate` | `hasCoordinate` | 用名词/形容词开头 |
| 对象属性用名词开头 | `partOf` | `hasPart` | 用动词开头 |

---

## 自动化检查

```bash
# 运行命名规范检查
python -m src.pipeline.validate.main \
  --config config/namespaces.yaml \
  --shapes config/shacl_shapes \
  --data data/processed

# 或单独运行命名检查
python -c "
from src.pipeline.validate.main import OntologyValidator
from rdflib import Graph
g = Graph()
g.parse('data/processed/ontology_merged.ttl', format='turtle')
v = OntologyValidator('config/namespaces.yaml', 'config/shacl_shapes')
passed = v._validate_naming_conventions(g)
print('命名规范:', '通过' if passed else '失败')
"
```

验证器会检查项目命名空间中声明的对象/数据属性，以及在实例上使用的项目属性谓词是否符合 camelCase。
