import numpy as np
from typing import List, Dict, Tuple, Set


# ======================================
# 辅助函数：实现伪代码中依赖的核心工具函数
# ======================================
def TopKWithThreshold(candidate_list: List[Tuple[str, float]],
                      k: int,
                      threshold: float) -> List[Tuple[str, float]]:
    """
    按照相似度排序，筛选出 Top-k 且相似度超过阈值的候选结果
    :param candidate_list: 候选列表，元素为 (候选对象, 相似度)
    :param k: Top-k 数量阈值
    :param threshold: 相似度数值阈值
    :return: 筛选后的候选列表
    """
    # 1. 过滤掉相似度低于阈值的结果
    filtered_by_threshold = [(item, sim) for item, sim in candidate_list if sim >= threshold]
    # 2. 按照相似度降序排序
    sorted_candidates = sorted(filtered_by_threshold, key=lambda x: x[1], reverse=True)
    # 3. 取 Top-k 结果
    top_k_result = sorted_candidates[:k]

    return top_k_result


def SimiEntities(e: str, e_prime: str, entity_alias_map: Dict[str, Set[str]] = None) -> float:
    """
    计算两个实体的相似度（模拟实现，实际场景可替换为 BERT 等语义相似度模型）
    :param e: 候选逻辑形式中的实体
    :param e_prime: 知识库中的实体
    :param entity_alias_map: 实体别名映射表，辅助提升相似度计算准确性
    :return: 0-1 之间的相似度值
    """
    # 默认别名映射表（模拟）
    default_alias_map = {
        "爱因斯坦": {"爱因斯坦", "阿尔伯特·爱因斯坦", "Einstein"},
        "牛顿": {"牛顿", "艾萨克·牛顿", "Newton"},
        "北京": {"北京", "北京市", "帝都"}
    }
    entity_alias_map = entity_alias_map or default_alias_map

    # 1. 完全匹配，相似度为 1.0
    if e == e_prime:
        return 1.0
    # 2. 属于同一实体的别名，相似度为 0.9
    for entity, aliases in entity_alias_map.items():
        if e in aliases and e_prime in aliases:
            return 0.9
    # 3. 部分字符匹配（简单模拟），相似度为 0.5-0.8
    common_chars = set(e) & set(e_prime)
    char_similarity = len(common_chars) / max(len(e), len(e_prime))
    if 0.5 <= char_similarity < 1.0:
        return round(char_similarity, 2)
    # 4. 无匹配，相似度为 0.0
    return 0.0


def SimiRelations(r: str, r_prime: str) -> float:
    """
    计算两个关系的相似度（模拟实现，实际场景可替换为语义相似度模型）
    :param r: 候选逻辑形式中的关系
    :param r_prime: 知识库中的关系
    :return: 0-1 之间的相似度值
    """
    # 1. 完全匹配，相似度为 1.0
    if r == r_prime:
        return 1.0
    # 2. 常见同义关系映射（模拟）
    relation_synonym_map = {
        "出生地": {"出生地", "出生于", "籍贯"},
        "发明": {"发明", "创造", "研制"},
        "发表时间": {"发表时间", "出版日期", "发布时间"}
    }
    for relation, synonyms in relation_synonym_map.items():
        if r in synonyms and r_prime in synonyms:
            return 0.9
    # 3. 部分字符匹配（简单模拟）
    common_chars = set(r) & set(r_prime)
    char_similarity = len(common_chars) / max(len(r), len(r_prime))
    if 0.5 <= char_similarity < 1.0:
        return round(char_similarity, 2)
    # 4. 无匹配，相似度为 0.0
    return 0.0


def PermuteByEntity(logic_form: Dict[str, any]) -> List[Dict[str, any]]:
    """
    基于实体候选列表生成逻辑形式的排列组合（模拟实现）
    :param logic_form: 附带实体候选列表的逻辑形式
    :return: 排列后的逻辑形式列表
    """
    # 简化实现：提取每个实体的 Top1 候选，生成一个排列结果
    permuted_form = logic_form.copy()
    for entity, candidate_list in permuted_form.get("entity_candidates", {}).items():
        if candidate_list:
            permuted_form["entity_candidates"][entity] = [candidate_list[0]]  # 取 Top1 简化排列
    return [permuted_form]


def PermuteByRelation(logic_form: Dict[str, any]) -> List[Dict[str, any]]:
    """
    基于关系候选列表生成逻辑形式的排列组合（模拟实现）
    :param logic_form: 附带关系候选列表的逻辑形式
    :return: 排列后的逻辑形式列表
    """
    # 简化实现：提取每个关系的 Top1 候选，生成一个排列结果
    permuted_form = logic_form.copy()
    for relation, candidate_list in permuted_form.get("relation_candidates", {}).items():
        if candidate_list:
            permuted_form["relation_candidates"][relation] = [candidate_list[0]]  # 取 Top1 简化排列
    return [permuted_form]


def Convert(logic_form: Dict[str, any]) -> str:
    """
    将处理后的逻辑形式转换为 SPARQL 查询（模拟实现）
    :param logic_form: 筛选后的逻辑形式
    :return: SPARQL 查询语句
    """
    # 简化提取实体和关系（实际场景需根据逻辑形式结构完善）
    entities = []
    for entity, candidate_list in logic_form.get("entity_candidates", {}).items():
        if candidate_list:
            entities.append(candidate_list[0][0])  # 提取候选实体名称

    relations = []
    for relation, candidate_list in logic_form.get("relation_candidates", {}).items():
        if candidate_list:
            relations.append(candidate_list[0][0])  # 提取候选关系名称

    # 生成简单的 SPARQL 查询（SELECT 语句）
    if entities and relations:
        sparql = f"""
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?result
WHERE {{
    <{entities[0]}> <{relations[0]}> ?result .
}}
"""
        return sparql.strip()
    return ""


def is_valid_sparql(sparql: str) -> bool:
    """
    验证 SPARQL 查询是否有效（简化实现，实际场景可使用 SPARQL 解析库）
    :param sparql: 生成的 SPARQL 查询语句
    :return: 是否有效
    """
    if not sparql:
        return False
    # 简单检查必要关键字
    required_keywords = ["PREFIX", "SELECT", "WHERE", "{", "}"]
    return all(keyword in sparql for keyword in required_keywords)


# ======================================
# 主函数：实现无监督检索的三步流程
# ======================================
def unsupervised_retrieval_to_sparql(
        C: List[Dict[str, any]],  # 候选逻辑形式列表（由大语言模型 C 生成）
        entity_set: Set[str],  # 知识库的实体集合 ε
        relation_set: Set[str],  # 知识库的关系集合（补充伪代码，支撑关系筛选）
        k_e: int, te: float,  # 实体筛选的 Top-k 和阈值
        k1: int, t1: float,  # 实体排列后的 Top-k 和阈值
        k_r: int, tr: float,  # 关系筛选的 Top-k 和阈值
        k2: int, t2: float  # 关系排列后的 Top-k 和阈值
) -> str:
    """
    无监督检索：将候选逻辑形式转换为有效的 SPARQL 查询
    :return: 有效 SPARQL 查询 q，无有效结果返回空字符串
    """
    # ======================================
    # 第一步：处理实体相似度并筛选
    # ======================================
    C_prime = []  # 实体筛选后的逻辑形式列表
    for F in C:
        if not isinstance(F, dict):
            continue
        F_with_entity_candidates = F.copy()
        F_with_entity_candidates["entity_candidates"] = {}

        # 遍历逻辑形式中的每个实体 e
        for e in F.get("entities", []):
            e_list = []
            # 遍历知识库中的每个实体 e'，计算相似度
            for e_prime in entity_set:
                s_e = SimiEntities(e, e_prime)
                e_list.append((e_prime, s_e))

            # 筛选实体候选（Top-k_e 且 >= te）
            filtered_e_list = TopKWithThreshold(e_list, k_e, te)
            F_with_entity_candidates["entity_candidates"][e] = filtered_e_list

        # 基于实体生成排列组合
        F_list = PermuteByEntity(F_with_entity_candidates)
        # 筛选排列后的逻辑形式（Top-k1 且 >= t1）
        # 简化：为排列结果添加模拟相似度（实际场景需基于排列质量计算）
        F_list_with_sim = [(f, 0.9) for f in F_list]  # 模拟排列相似度
        filtered_F_list = TopKWithThreshold(F_list_with_sim, k1, t1)
        # 将筛选后的逻辑形式加入 C'
        for filtered_F, _ in filtered_F_list:
            C_prime.append(filtered_F)

    # ======================================
    # 第二步：处理关系相似度并筛选
    # ======================================
    C_double_prime = []  # 关系筛选后的逻辑形式列表
    for F in C_prime:
        F_with_relation_candidates = F.copy()
        F_with_relation_candidates["relation_candidates"] = {}

        # 遍历逻辑形式中的每个关系 r
        for r in F.get("relations", []):
            r_list = []
            # 遍历知识库中的每个关系 r'（伪代码中 Neighborhood(ε_F) 简化为关系集合）
            for r_prime in relation_set:
                s_r = SimiRelations(r, r_prime)
                r_list.append((r_prime, s_r))

            # 筛选关系候选（Top-k_r 且 >= tr）
            filtered_r_list = TopKWithThreshold(r_list, k_r, tr)
            F_with_relation_candidates["relation_candidates"][r] = filtered_r_list

        # 基于关系生成排列组合
        F_list = PermuteByRelation(F_with_relation_candidates)
        # 筛选排列后的逻辑形式（Top-k2 且 >= t2）
        F_list_with_sim = [(f, 0.9) for f in F_list]  # 模拟排列相似度
        filtered_F_list = TopKWithThreshold(F_list_with_sim, k2, t2)
        # 将筛选后的逻辑形式加入 C''
        for filtered_F, _ in filtered_F_list:
            C_double_prime.append(filtered_F)

    # ======================================
    # 第三步：转换为可执行的 SPARQL 查询
    # ======================================
    for F in C_double_prime:
        q = Convert(F)
        if is_valid_sparql(q):
            return q

    # 无有效 SPARQL 查询返回空字符串
    return ""


# ======================================
# 测试代码：构造输入并运行
# ======================================
if __name__ == "__main__":
    # 1. 构造输入数据
    # 候选逻辑形式（由大语言模型 C 生成，模拟 1 个示例）
    C = [
        {
            "entities": ["爱因斯坦"],  # 逻辑形式中的实体
            "relations": ["出生地"]  # 逻辑形式中的关系
        }
    ]

    # 知识库实体集合
    entity_set = {"爱因斯坦", "阿尔伯特·爱因斯坦", "牛顿", "北京", "柏林"}

    # 知识库关系集合
    relation_set = {"出生地", "出生于", "发明", "发表时间"}

    # 各类阈值和 Top-k 参数
    k_e, te = 2, 0.8  # 实体筛选参数
    k1, t1 = 1, 0.7  # 实体排列后筛选参数
    k_r, tr = 2, 0.8  # 关系筛选参数
    k2, t2 = 1, 0.7  # 关系排列后筛选参数

    # 2. 运行无监督检索流程，生成 SPARQL
    result_sparql = unsupervised_retrieval_to_sparql(
        C, entity_set, relation_set,
        k_e, te, k1, t1, k_r, tr, k2, t2
    )

    # 3. 输出结果
    print("生成的有效 SPARQL 查询：")
    print("-" * 50)
    print(result_sparql)