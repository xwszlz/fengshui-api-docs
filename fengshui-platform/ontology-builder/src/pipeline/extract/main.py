#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本体构建管线 - 抽取阶段
从原始语料 (文本/CSV/JSON/标准/案例) 抽取三元组
"""

import argparse
import logging
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
import yaml
import pandas as pd
from rdflib import Graph, URIRef, Literal, Namespace, RDF, RDFS, OWL, XSD
from loguru import logger

# 配置日志
logger.remove()
logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")

# 尝试导入中文分词工具
try:
    import jieba
    import jieba.posseg as pseg
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False
    logger.warning("jieba 未安装，中文分词功能受限")


class OntologyExtractor:
    """本体抽取器基类"""

    # 领域关键词词典 (用于简单实体识别)
    DOMAIN_KEYWORDS = {
        "yijing": [
            "元运", "卦气", "纳甲", "河图", "洛书", "九宫", "紫白", "飞星",
            "二十四山", "三元九运", "明堂", "朝案", "水口", "龙脉", "穴场",
            "坐山", "向向", "来水", "去口", "零正神", "玄空", "八卦", "五行"
        ],
        "geography": [
            "山脉", "山体", "山谷", "峡谷", "山口", "垭口", "平原", "丘陵",
            "河流", "江河", "湖泊", "泉眼", "水口", "水系", "流域",
            "气场", "微气候", "负氧离子", "风水林", "植被", "土壤", "地质",
            "聚落", "村落", "建筑", "塔楼", "文笔塔", "祠堂", "古树"
        ],
        "ecology": [
            "族群", "宗族", "姓氏", "族谱", "祠堂", "祭祀", "口述史", "集体记忆",
            "产业", "生计", "文旅", "农业", "手工业", "非遗", "传统技艺",
            "心理安全感", "场所依恋", "归属感", "认同感", "社群凝聚力",
            "社会资本", "信任", "互助", "自治", "治理", "村规民约",
            "生态系统服务", "文化服务", "供给服务", "调节服务", "支持服务",
            "场所认同", "文化认同", "精神家园", "寻根问祖"
        ],
        "actuarial": [
            "表观遗传时钟", "Chinese-GrimAge", "PhenoAge", "DunedinPACE",
            "表型年龄", "衰老速度", "生存模型", "Cox模型", "随机生存森林",
            "DeepSurv", "竞争风险", "多状态模型", "Fine-Gray", "转移强度",
            "中国人寿表", "经验率", "死亡率", "疾病率", "退保率", "费用率",
            "Level 1A", "精算备忘录", "偿付能力", "储备金", "因子治理",
            "C-index", "校准曲线", "NRI", "IDI", "CKB", "CHARLS", "CLHLS"
        ]
    }

    def __init__(self, config_path: str):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        self.namespaces = self.config.get('prefixes', {})
        self.rules = self.config.get('rules', [])
        self.graph = Graph()
        self._bind_namespaces()
        self._init_domain_patterns()

    def _bind_namespaces(self):
        """绑定命名空间前缀"""
        for prefix, uri in self.namespaces.items():
            if not prefix.startswith('_') and not isinstance(uri, dict):
                self.graph.bind(prefix, Namespace(uri))

    def _init_domain_patterns(self):
        """初始化领域关键词正则模式"""
        self.domain_patterns = {}
        for domain, keywords in self.DOMAIN_KEYWORDS.items():
            # 按长度降序排列，优先匹配长词
            sorted_keywords = sorted(keywords, key=len, reverse=True)
            pattern = '|'.join(re.escape(kw) for kw in sorted_keywords)
            self.domain_patterns[domain] = re.compile(pattern)

    def _detect_domain(self, text: str) -> List[str]:
        """检测文本所属领域"""
        domains = []
        for domain, pattern in self.domain_patterns.items():
            if pattern.search(text):
                domains.append(domain)
        return domains if domains else ["core"]

    def _create_uri(self, prefix: str, local_name: str) -> URIRef:
        """创建标准 URI"""
        ns = self.namespaces.get(prefix)
        if not ns:
            raise ValueError(f"未知命名空间前缀: {prefix}")
        # URI 安全化：替换空格和特殊字符
        safe_name = re.sub(r'[\s\u3000]+', '-', local_name)  # 空格/全角空格 -> 连字符
        safe_name = re.sub(r'[^\w\-_.]', '', safe_name)  # 只保留字母数字下划线连字符点
        safe_name = re.sub(r'-+', '-', safe_name).strip('-')  # 合并连续连字符
        return URIRef(f"{ns}{safe_name}")

    def _add_label_comment(self, subject: URIRef, label_zh: str, label_en: str, comment: str, source: str = "", generated_by: str = ""):
        """添加标准标注"""
        self.graph.add((subject, RDFS.label, Literal(label_zh, lang="zh")))
        self.graph.add((subject, RDFS.label, Literal(label_en, lang="en")))
        self.graph.add((subject, RDFS.comment, Literal(comment, lang="zh")))
        if source:
            self.graph.add((subject, URIRef("http://purl.org/dc/terms/source"), Literal(source)))
        if generated_by:
            self.graph.add((subject, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"), URIRef(generated_by)))

    def extract(self, input_path: Path, output_path: Path) -> Graph:
        """抽取主入口 - 子类实现"""
        raise NotImplementedError

    def save(self, output_path: Path):
        """保存图谱 (Turtle 格式)"""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.graph.serialize(destination=str(output_path), format='turtle')
        logger.info(f"✅ 抽取结果已保存: {output_path} (三元组数: {len(self.graph)})")


class TextCorpusExtractor(OntologyExtractor):
    """文本语料抽取器 (古籍/著作/讲稿/论文/案例文本)"""

    def __init__(self, config_path: str):
        super().__init__(config_path)
        # 初始化 jieba 用户词典
        if JIEBA_AVAILABLE:
            all_keywords = []
            for keywords in self.DOMAIN_KEYWORDS.values():
                all_keywords.extend(keywords)
            for kw in all_keywords:
                jieba.add_word(kw, tag="DOMAIN")

    def extract(self, input_path: Path, output_path: Path) -> Graph:
        logger.info(f"📖 开始抽取文本语料: {input_path}")

        file_count = 0
        entity_count = 0

        for file_path in input_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.md', '.json', '.csv']:
                logger.info(f"  处理文件: {file_path.relative_to(input_path)}")
                entities = self._process_file(file_path)
                entity_count += len(entities)
                file_count += 1

        logger.info(f"  共处理 {file_count} 个文件，识别 {entity_count} 个实体提及")
        self.save(output_path)
        return self.graph

    def _process_file(self, file_path: Path) -> List[Dict]:
        """处理单个文件 - 实体识别 + 关系抽取"""
        entities = []

        try:
            if file_path.suffix.lower() == '.csv':
                df = pd.read_csv(file_path)
                text = df.to_string()
            elif file_path.suffix.lower() == '.json':
                import json
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                text = json.dumps(data, ensure_ascii=False)
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()

            if not text.strip():
                return entities

            # 1. 领域检测
            domains = self._detect_domain(text)
            logger.debug(f"    检测领域: {domains}")

            # 2. 实体识别 (基于关键词匹配 + jieba 分词)
            found_entities = self._extract_entities(text, domains, file_path)

            # 3. 生成三元组
            for ent in found_entities:
                self._add_entity_triples(ent, file_path)
                entities.append(ent)

        except Exception as e:
            logger.error(f"    处理失败 {file_path}: {e}")

        return entities

    def _extract_entities(self, text: str, domains: List[str], source_file: Path) -> List[Dict]:
        """从文本中抽取实体"""
        entities = []
        seen = set()

        # 针对每个领域进行关键词匹配
        for domain in domains:
            pattern = self.domain_patterns.get(domain)
            if not pattern:
                continue

            for match in pattern.finditer(text):
                keyword = match.group()
                start, end = match.span()

                # 生成实例 ID (kebab-case) - URI 安全化
                safe_keyword = re.sub(r'[\s\u3000]+', '-', keyword)
                safe_keyword = re.sub(r'[^\w\-_.]', '', safe_keyword)
                safe_keyword = re.sub(r'-+', '-', safe_keyword).strip('-')
                inst_id = f"{domain}-{safe_keyword}-{hash(keyword + str(start)) % 10000:04d}"
                if inst_id in seen:
                    continue
                seen.add(inst_id)

                # 获取上下文 (前后各 50 字)
                context_start = max(0, start - 50)
                context_end = min(len(text), end + 50)
                context = text[context_start:context_end].replace('\n', ' ')

                entities.append({
                    "id": inst_id,
                    "keyword": keyword,
                    "domain": domain,
                    "context": context,
                    "source_file": str(source_file),
                    "position": (start, end)
                })

        return entities

    def _add_entity_triples(self, entity: Dict, source_file: Path):
        """将实体转换为三元组"""
        domain = entity["domain"]
        keyword = entity["keyword"]
        inst_id = entity["id"]

        # 确定类型前缀和类
        type_map = {
            "yijing": ("hfsco-yj", "Concept"),
            "geography": ("hfsco-geo", "Feature"),
            "ecology": ("hfsco-eco", "Entity"),
            "actuarial": ("hfsco-act", "Factor"),
            "core": ("hfsco", "Entity")
        }
        prefix, class_suffix = type_map.get(domain, ("hfsco", "Entity"))

        # 创建实例 URI
        instance_uri = self._create_uri(prefix, inst_id)
        class_uri = self._create_uri(prefix, class_suffix)

        # 基础三元组
        self.graph.add((instance_uri, RDF.type, class_uri))
        self.graph.add((instance_uri, RDFS.label, Literal(keyword, lang="zh")))
        self.graph.add((instance_uri, RDFS.comment, Literal(f"从文本抽取: {entity['context'][:200]}", lang="zh")))
        self.graph.add((instance_uri, URIRef("http://purl.org/dc/terms/source"), Literal(str(source_file))))
        self.graph.add((instance_uri, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"),
                       Literal(f"TextCorpusExtractor:v1.0:{source_file.name}")))

        # 领域标记
        domain_class = self._create_uri(prefix, domain.capitalize())
        self.graph.add((instance_uri, RDF.type, domain_class))


class StructuredDataExtractor(OntologyExtractor):
    """结构化数据抽取器 (CSV/Excel/数据库/案例清单/数据资产清单)"""

    def extract(self, input_path: Path, output_path: Path) -> Graph:
        logger.info(f"📊 开始抽取结构化数据: {input_path}")

        total_rows = 0

        for file_path in input_path.rglob("*.csv"):
            logger.info(f"  处理 CSV: {file_path.relative_to(input_path)}")
            rows = self._process_csv(file_path)
            total_rows += rows

        for file_path in input_path.rglob("*.yaml"):
            logger.info(f"  处理 YAML: {file_path.relative_to(input_path)}")
            self._process_yaml(file_path)
            total_rows += 1

        for file_path in input_path.rglob("*.json"):
            logger.info(f"  处理 JSON: {file_path.relative_to(input_path)}")
            self._process_json(file_path)
            total_rows += 1

        # 处理 TTL 实例文件
        for file_path in input_path.rglob("*.ttl"):
            logger.info(f"  处理 TTL 实例: {file_path.relative_to(input_path)}")
            self._process_ttl(file_path)
            total_rows += 1

        logger.info(f"  共处理 {total_rows} 条记录")
        self.save(output_path)
        return self.graph

    def _process_ttl(self, file_path: Path):
        """处理 TTL 实例文件 - 直接加载并合并到图谱"""
        try:
            g = Graph()
            g.parse(str(file_path), format='turtle')
            logger.info(f"    加载 {len(g)} 个三元组")
            self.graph += g
        except Exception as e:
            logger.error(f"    TTL 解析失败 {file_path}: {e}")

    def _process_csv(self, file_path: Path) -> int:
        """处理 CSV 文件 - 根据文件名推断映射规则"""
        df = pd.read_csv(file_path)
        logger.info(f"    读取 {len(df)} 行，列: {list(df.columns)}")

        # 根据文件名决定映射策略
        fname = file_path.stem.lower()

        if "catalog" in fname or "case" in fname:
            return self._map_cases(df, file_path)
        elif "asset" in fname or "inventory" in fname:
            return self._map_assets(df, file_path)
        elif "factor" in fname or "actuarial" in fname:
            return self._map_actuarial_factors(df, file_path)
        else:
            # 通用映射: 每行生成一个 GenericRecord 实例
            return self._map_generic(df, file_path)

    def _map_cases(self, df: pd.DataFrame, source_file: Path) -> int:
        """映射案例目录到 hfsco-ext:CaseStudy"""
        count = 0
        bfo_entity = self._create_uri("bfo", "Entity")
        case_study_class = self._create_uri("hfsco-ext", "CaseStudy")
        for idx, row in df.iterrows():
            case_id = str(row.get('case_id', f'case-{idx:04d}'))
            inst_uri = self._create_uri("hfsco-ext", f"case-study-{case_id.lower()}")

            self.graph.add((inst_uri, RDF.type, case_study_class))
            self.graph.add((inst_uri, RDF.type, URIRef("http://www.w3.org/2002/07/owl#NamedIndividual")))
            # BFO alignment for SHACL compliance
            self.graph.add((inst_uri, RDFS.subClassOf, self._create_uri("bfo", "Entity")))
            self.graph.add((inst_uri, RDFS.label, Literal(str(row.get('case_name', case_id)), lang="zh")))

            # 核心字段映射
            field_map = {
                'case_type': 'hasCaseType',
                'case_location': 'hasLocation',
                'core_theory': 'appliesTheory',
                'core_data_indicator': 'usesDataIndicator',
                'core_outcome': 'hasOutcome',
                'status': 'hasStatus'
            }

            for col, prop in field_map.items():
                if col in df.columns and pd.notna(row[col]):
                    prop_uri = self._create_uri("hfsco-ext", prop)
                    self.graph.add((inst_uri, prop_uri, Literal(str(row[col]), lang="zh")))

            # 元数据
            self.graph.add((inst_uri, URIRef("http://purl.org/dc/terms/source"), Literal(str(source_file))))
            self.graph.add((inst_uri, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"),
                           Literal(f"StructuredDataExtractor:cases:{source_file.stem}")))

            count += 1
        return count

    def _map_assets(self, df: pd.DataFrame, source_file: Path) -> int:
        """映射数据资产清单"""
        count = 0
        data_asset_class = self._create_uri("hfsco-ext", "DataAsset")
        bfo_entity = self._create_uri("bfo", "Entity")
        for idx, row in df.iterrows():
            asset_id = str(row.get('asset_id', f'asset-{idx:04d}'))
            inst_uri = self._create_uri("hfsco-ext", f"data-asset-{asset_id.lower()}")

            self.graph.add((inst_uri, RDF.type, data_asset_class))
            self.graph.add((inst_uri, RDF.type, URIRef("http://www.w3.org/2002/07/owl#NamedIndividual")))
            # BFO alignment for SHACL compliance
            self.graph.add((inst_uri, RDFS.subClassOf, bfo_entity))
            for col in df.columns:
                if pd.notna(row[col]):
                    prop_uri = self._create_uri("hfsco-ext", f"has{col.capitalize()}")
                    self.graph.add((inst_uri, prop_uri, Literal(str(row[col]))))
            count += 1
        return count

    def _map_actuarial_factors(self, df: pd.DataFrame, source_file: Path) -> int:
        """映射精算因子表"""
        count = 0
        for idx, row in df.iterrows():
            factor_id = str(row.get('factor_id', f'factor-{idx:04d}'))
            inst_uri = self._create_uri("hfsco-act", f"actuarial-factor-{factor_id.lower()}")

            self.graph.add((inst_uri, RDF.type, self._create_uri("hfsco-act", "ExperienceRate")))
            for col in df.columns:
                if pd.notna(row[col]):
                    prop_uri = self._create_uri("hfsco-act", f"has{col.capitalize()}")
                    self.graph.add((inst_uri, prop_uri, Literal(str(row[col]))))
            count += 1
        return count

    def _map_generic(self, df: pd.DataFrame, source_file: Path) -> int:
        """通用映射"""
        count = 0
        for idx, row in df.iterrows():
            inst_uri = self._create_uri("hfsco-ext", f"record-{source_file.stem}-{idx:04d}")
            self.graph.add((inst_uri, RDF.type, self._create_uri("hfsco-ext", "GenericRecord")))
            for col in df.columns:
                if pd.notna(row[col]):
                    prop_uri = self._create_uri("hfsco-ext", f"has{col.capitalize()}")
                    self.graph.add((inst_uri, prop_uri, Literal(str(row[col]))))
            count += 1
        return count

    def _process_yaml(self, file_path: Path):
        """处理 YAML 文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            # 使用 safe_load_all 处理可能的多文档 YAML
            docs = list(yaml.safe_load_all(f))

        for data in docs:
            if data is None:
                continue
            if isinstance(data, dict) and 'assets' in data:
                # inventory.yaml 格式
                for asset in data['assets']:
                    self._map_asset_yaml(asset, file_path)

    def _map_asset_yaml(self, asset: Dict, source_file: Path):
        """映射 YAML 资产条目"""
        asset_id = asset.get('asset_id', f'asset-{hash(str(asset)) % 10000:04d}')
        inst_uri = self._create_uri("hfsco-ext", f"data-asset-{asset_id.lower()}")

        self.graph.add((inst_uri, RDF.type, self._create_uri("hfsco-ext", "DataAsset")))

        # 标量字段
        scalar_fields = ['name', 'category', 'source', 'description', 'format', 'scale', 'access_level', 'status']
        for field in scalar_fields:
            if field in asset and asset[field]:
                prop_uri = self._create_uri("hfsco-ext", f"has{field.capitalize()}")
                self.graph.add((inst_uri, prop_uri, Literal(str(asset[field]), lang="zh" if field in ['name', 'category', 'description'] else None)))

        # 嵌套 storage
        if 'storage' in asset and isinstance(asset['storage'], dict):
            for k, v in asset['storage'].items():
                prop_uri = self._create_uri("hfsco-ext", f"hasStorage{k.capitalize()}")
                self.graph.add((inst_uri, prop_uri, Literal(str(v))))

        # tags
        if 'tags' in asset and isinstance(asset['tags'], list):
            for tag in asset['tags']:
                prop_uri = self._create_uri("hfsco-ext", "hasTag")
                self.graph.add((inst_uri, prop_uri, Literal(str(tag), lang="zh")))

        # 元数据
        self.graph.add((inst_uri, URIRef("http://purl.org/dc/terms/source"), Literal(str(source_file))))
        self.graph.add((inst_uri, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"),
                       Literal(f"StructuredDataExtractor:assets:yaml")))

    def _process_json(self, file_path: Path):
        """处理 JSON 文件"""
        import json
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 简单处理：如果是列表，逐项映射
        if isinstance(data, list):
            for idx, item in enumerate(data):
                if isinstance(item, dict):
                    inst_uri = self._create_uri("hfsco-ext", f"json-record-{file_path.stem}-{idx:04d}")
                    self.graph.add((inst_uri, RDF.type, self._create_uri("hfsco-ext", "JsonRecord")))
                    for k, v in item.items():
                        if v is not None:
                            prop_uri = self._create_uri("hfsco-ext", f"has{k.capitalize()}")
                            self.graph.add((inst_uri, prop_uri, Literal(str(v))))


class StandardsExtractor(OntologyExtractor):
    """标准/规范/法规抽取器"""

    def extract(self, input_path: Path, output_path: Path) -> Graph:
        logger.info(f"📋 开始抽取标准规范: {input_path}")

        for file_path in input_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in ['.pdf', '.docx', '.txt', '.md', '.xml']:
                logger.info(f"  处理标准文档: {file_path.relative_to(input_path)}")
                self._process_standard(file_path)

        self.save(output_path)
        return self.graph

    def _process_standard(self, file_path: Path):
        """解析标准文档结构 (条款/指标/引用/修订历史)"""
        # 占位实现 - 实际需接入 PDF/Word 解析库
        std_id = file_path.stem.replace(' ', '-').lower()
        inst_uri = self._create_uri("hfsco-ext", f"standard-{std_id}")

        self.graph.add((inst_uri, RDF.type, self._create_uri("hfsco-ext", "Standard")))
        self.graph.add((inst_uri, RDFS.label, Literal(file_path.stem, lang="zh")))
        self.graph.add((inst_uri, URIRef("http://purl.org/dc/terms/source"), Literal(str(file_path))))
        self.graph.add((inst_uri, URIRef("http://www.w3.org/ns/prov#wasGeneratedBy"),
                       Literal(f"StandardsExtractor:v1.0")))

        # TODO: 解析文档结构，抽取条款、指标、引用关系


def main():
    parser = argparse.ArgumentParser(description="本体构建管线 - 抽取阶段")
    parser.add_argument("--config", required=True, help="命名空间配置文件路径")
    parser.add_argument("--input", required=True, help="原始数据输入目录")
    parser.add_argument("--output", required=True, help="抽取结果输出目录")
    parser.add_argument("--source-type", choices=["text", "structured", "standards", "all"],
                        default="all", help="抽取源类型")
    args = parser.parse_args()

    config_path = Path(args.config)
    input_path = Path(args.input)
    output_path = Path(args.output)

    logger.info(f"🚀 启动抽取管线 | 源类型: {args.source_type}")
    logger.info(f"  配置: {config_path}")
    logger.info(f"  输入: {input_path}")
    logger.info(f"  输出: {output_path}")

    # 确保输出目录存在
    output_path.mkdir(parents=True, exist_ok=True)

    # 根据源类型选择抽取器
    if args.source_type in ["text", "all"]:
        extractor = TextCorpusExtractor(str(config_path))
        extractor.extract(input_path / "text", output_path / "text_extracted.ttl")

    if args.source_type in ["structured", "all"]:
        extractor = StructuredDataExtractor(str(config_path))
        extractor.extract(input_path / "structured", output_path / "structured_extracted.ttl")

    if args.source_type in ["standards", "all"]:
        extractor = StandardsExtractor(str(config_path))
        extractor.extract(input_path / "standards", output_path / "standards_extracted.ttl")

    logger.info("🎉 抽取管线执行完成")


if __name__ == "__main__":
    main()
