"""
RAG知识库服务

说明：
- 使用LangChain + ChromaDB构建本地向量知识库
- 如果没有配置OPENAI_API_KEY，则使用本地规则引擎作为降级方案
- 知识库内容存储在data/knowledge_base目录下
"""

import os
import json
from typing import Optional
from app.config import (
    OPENAI_API_BASE, OPENAI_API_KEY, OPENAI_MODEL,
    CHROMA_PATH, KNOWLEDGE_BASE_PATH, EMBEDDING_MODEL
)

# 嵌入模型只需下载一次；离线时不能触发联网，否则启动会卡在重试上
HF_CACHE_HOME = os.getenv("HF_HOME") or os.path.join(
    os.path.expanduser("~"), ".cache", "huggingface"
)


def _embedding_model_cached(model_name: str) -> bool:
    """检查嵌入模型是否已在本地缓存（离线也能加载）"""
    model_dir = os.path.join(
        HF_CACHE_HOME, "hub", "models--" + model_name.replace("/", "--")
    )
    if not os.path.isdir(model_dir):
        return False
    for root, _dirs, files in os.walk(model_dir):
        if "model.safetensors" in files or "pytorch_model.bin" in files:
            return True
    return False


def _vector_store_ready() -> bool:
    """检查磁盘上是否已存在可用的 Chroma 向量库"""
    return os.path.isfile(os.path.join(CHROMA_PATH, "chroma.sqlite3"))

# 尝试导入LangChain相关库
try:
    from langchain_chroma import Chroma
    from langchain_community.document_loaders import TextLoader, DirectoryLoader
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_openai import ChatOpenAI
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False


class RAGService:
    """RAG知识库服务"""

    def __init__(self):
        self.vector_store = None
        self.llm = None
        self.embeddings = None
        self.text_splitter = (
            RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
            if LANGCHAIN_AVAILABLE else None
        )
        self._init_services()

    def _init_services(self):
        """初始化向量库和大模型（不访问网络，离线也能秒启动）"""
        if not LANGCHAIN_AVAILABLE:
            print("⚠ LangChain 未安装，将使用本地规则引擎")
            return

        # 1. 大模型：这里只读配置，真正的请求发生在用户提问时
        if OPENAI_API_KEY and OPENAI_API_BASE:
            try:
                self.llm = ChatOpenAI(
                    base_url=OPENAI_API_BASE,
                    api_key=OPENAI_API_KEY,
                    model=OPENAI_MODEL,
                    temperature=0.3
                )
                print(f"✓ 大模型已配置: {OPENAI_MODEL}")
            except Exception as e:
                print(f"⚠ 大模型初始化失败: {e}")
        else:
            print("⚠ 未配置OPENAI_API_KEY，使用本地规则引擎")

        # 2. 向量检索：只有本地已有向量库、且嵌入模型已缓存时才加载
        if not _vector_store_ready():
            print(f"⚠ 未发现本地向量库（{CHROMA_PATH}），跳过语义检索，使用本地规则引擎")
            return
        if not _embedding_model_cached(EMBEDDING_MODEL):
            print(f"⚠ 嵌入模型 {EMBEDDING_MODEL} 尚未下载到本地，跳过语义检索")
            return

        try:
            self._ensure_embeddings()
            self.vector_store = Chroma(
                persist_directory=CHROMA_PATH,
                embedding_function=self.embeddings
            )
            print(f"✓ 向量库已加载: {CHROMA_PATH}")
        except Exception as e:
            print(f"⚠ 向量库加载失败，使用本地规则引擎: {e}")
            self.vector_store = None

    def _ensure_embeddings(self):
        """按需加载嵌入模型（只在第一次真正需要时加载）"""
        if self.embeddings is None:
            self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
        return self.embeddings

    def build_knowledge_base(self):
        """
        从知识库目录构建向量索引
        目录结构：
        data/knowledge_base/
          ├── cultivation_plan/    培养方案
          ├── competition/         竞赛信息
          ├── faq/                常见问题
          └── policy/             政策信息
        """
        if not LANGCHAIN_AVAILABLE:
            print("LangChain未安装，无法构建向量库")
            return

        if not os.path.exists(KNOWLEDGE_BASE_PATH):
            os.makedirs(KNOWLEDGE_BASE_PATH, exist_ok=True)
            print(f"知识库目录不存在，已创建: {KNOWLEDGE_BASE_PATH}")
            print("请在以下目录放置知识库文本文件:")
            print(f"  {KNOWLEDGE_BASE_PATH}/cultivation_plan/  # 培养方案")
            print(f"  {KNOWLEDGE_BASE_PATH}/competition/        # 竞赛信息")
            print(f"  {KNOWLEDGE_BASE_PATH}/faq/                # 常见问题")
            print(f"  {KNOWLEDGE_BASE_PATH}/policy/             # 政策信息")
            return

        # 加载所有知识库文件
        documents = []
        loader = DirectoryLoader(
            KNOWLEDGE_BASE_PATH,
            glob="**/*.txt",
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"}
        )
        for doc in loader.load():
            doc.metadata["source"] = doc.metadata.get("source", "unknown")
            documents.append(doc)

        if not documents:
            print("⚠ 知识库目录为空，请添加.txt知识文件")
            return

        # 分割文档
        splits = self.text_splitter.split_documents(documents)

        # 构建向量库
        self.vector_store = Chroma.from_documents(
            documents=splits,
            embedding=self._ensure_embeddings(),
            persist_directory=CHROMA_PATH
        )

        print(f"✓ 向量库构建完成，共{len(splits)}个文档片段")

    def query(self, question: str, history: list = None, top_k: int = 3) -> dict:
        """
        RAG问答
        Args:
            question: 用户问题
            history: 多轮对话上下文 [{'role':'user'/'assistant','content':'...'}, ...]
            top_k: 返回最相关的k个文档片段
        Returns:
            {
                'answer': 回答内容,
                'sources': 引用来源列表,
                'method': 'rag' 或 'rule'（说明使用了哪种方式）
            }
        """
        # 降级方案：没有大模型或没有向量库时，使用本地规则引擎
        if not self.llm or self.vector_store is None:
            return self._rule_based_answer(question, history=history)

        try:
            # 1. 检索相关知识
            retriever = self.vector_store.as_retriever(search_kwargs={"k": top_k})
            docs = retriever.invoke(question)

            # 2. 构建上下文
            context = "\n\n".join([doc.page_content for doc in docs])

            # 3. 生成回答
            from langchain_core.prompts import ChatPromptTemplate
            prompt = ChatPromptTemplate.from_template(
                """你是学途智导的学业规划助手。根据以下知识库内容回答用户问题。
                如果知识库中没有相关信息，请如实说明，不要编造。

知识库内容：
{context}

用户问题：{question}

请用简洁、清晰的语言回答，并在回答末尾标注引用来源。"""
            )
            chain = prompt | self.llm
            response = chain.invoke({"context": context, "question": question})

            # 4. 提取引用来源
            sources = [
                {"title": doc.metadata.get("source", "unknown"),
                 "content": doc.page_content[:200]}
                for doc in docs
            ]

            return {
                "answer": response.content,
                "sources": sources,
                "method": "rag"
            }

        except Exception as e:
            print(f"RAG查询失败: {e}")
            return self._rule_based_answer(question, history=history)

    def _rule_based_answer(self, question: str, history: list = None) -> dict:
        """
        本地规则引擎（降级方案）
        不依赖外部API，基于预定义的知识库回答常见学业问题，并支持多轮上下文
        """
        # 预定义的常见问题答案（尽量详实、可落地）
        rule_base = {
            "保研": (
                "关于保研（推免），你可以从这几方面准备：\n\n"
                "**1. 硬性门槛**：绩点通常需达到 3.0 以上，热门专业往往要求 3.5+，"
                "且不能有挂科记录，四六级通过是基本要求。\n"
                "**2. 排名是关键**：保研名额按专业排名分配，建议保持专业前 20%–30%。\n"
                "**3. 加分项**：学科竞赛获奖（国奖含金量最高）、论文/专利、科研项目、社会实践。\n"
                "**4. 时间线**：大二开始关注政策 → 大三上学期冲绩点+攒竞赛 → 大三下准备夏令营 → 大四上正式推免。\n\n"
                "建议尽早去学校教务处/学院官网查看最新《推免实施细则》，每校比例和规则不同。"
            ),
            "绩点": (
                "绩点（GPA）是衡量学业成绩的核心指标，国内多采用 4.0 制：\n\n"
                "**计算公式**：每门课绩点 × 学分，求和后 ÷ 总学分（即学分加权平均）。\n"
                "**常见换算**：90 分=4.0，85=3.7，82=3.3，78=3.0，75=2.7，72=2.3，68=2.0，60=1.0，<60=0（挂科）。\n\n"
                "**提分建议**：\n"
                "1. 优先保住学分高的必修课成绩；\n"
                "2. 挂科影响很大，务必避免；\n"
                "3. 用「绩点测算器」录入成绩，实时查看当前 GPA 和目标差距。"
            ),
            "竞赛": (
                "竞赛是保研和简历的重要加分项，建议这样选：\n\n"
                "**学科类**（拼硬实力）：数学建模、程序设计（CCPC/ICPC）、电子设计等；\n"
                "**创新创业类**（拼综合能力）：挑战杯、互联网+、三创赛等，几乎所有专业都能参加；\n"
                "**专业技能类**：结合本专业选择对口赛事。\n\n"
                "**策略**：大二开始，精选 1–2 个重点突破，避免贪多。"
                "可以去「竞赛推荐」页面，系统会结合你的专业和年级给出匹配度排序。"
            ),
            "选课": (
                "选课可以遵循这几条原则：\n\n"
                "1. **必修课优先**，确保不挂科、学分修够；\n"
                "2. 结合培养方案，避免漏选、错选导致延毕；\n"
                "3. 注意学期学分分布，别把硬课都堆在一个学期；\n"
                "4. 参考课程评价，避开口碑差的「雷课」；\n"
                "5. 大一大二多尝试通识课，大三开始聚焦专业方向。"
            ),
            "考研": (
                "考研准备时间线建议：\n\n"
                "**大三上学期**：确定目标院校/专业，查报录比、参考书目；\n"
                "**大三寒假–暑假**：系统复习数学、英语、专业课，这是拉开差距的关键期；\n"
                "**大四上**：报名 + 冲刺 + 模拟，12 月底初试；\n"
                "**大四下**：复试准备 + 调剂。\n\n"
                "提醒：考研和保研要尽早二选一，避免两手抓两手空。"
            ),
            "实习": (
                "实习建议：\n\n"
                "1. 大二暑假就可以开始第一份实习，越早越有优势；\n"
                "2. 优先选与职业方向相关的岗位，方向比公司名气更重要；\n"
                "3. 用实习验证自己是否真的喜欢这个行业；\n"
                "4. 关注秋招（8–11 月）和春招（3–5 月）时间，提前投递。"
            ),
            "留学": (
                "留学准备要点：\n\n"
                "1. **绩点**：国外申请非常看重 GPA，尽量保持 3.5+；\n"
                "2. **语言**：雅思/托福尽早考，别拖到大四；\n"
                "3. **软背景**：科研、实习、推荐信、竞赛获奖都是加分项；\n"
                "4. **时间线**：大二定方向 → 大三准备材料 → 大四上申请。"
            ),
            "转专业": (
                "转专业一般在大一或大二进行，关键点：\n\n"
                "1. 查学校转专业政策（通常要求原专业成绩靠前、无挂科）；\n"
                "2. 目标专业可能有笔试/面试；\n"
                "3. 提前和辅导员、目标学院确认名额和流程。\n\n"
                "建议先想清楚转专业的原因，再评估是否能承受补学分的压力。"
            ),
            "奖学金": (
                "奖学金评审通常综合：\n\n"
                "1. 学业成绩（占比最大，看绩点/排名）；\n"
                "2. 综合素质测评（竞赛、论文、社会实践、学生工作）；\n"
                "3. 无违纪、无挂科是基本门槛。\n\n"
                "建议保持绩点，同时攒 1–2 项有分量的竞赛或实践成果。"
            ),
            "四六级": (
                "四六级备考建议：\n\n"
                "1. 尽早报名，大二尽量把六级过了；\n"
                "2. 保研/考研/就业都看重英语成绩，六级高分是加分项；\n"
                "3. 坚持背单词 + 刷真题，听力用精听法提升快。"
            ),
            "组队": (
                "组队参赛/做项目，建议：\n\n"
                "1. 找互补的队友（技术、文案、设计、答辩各司其职）；\n"
                "2. 看责任心和时间投入，别只看成绩；\n"
                "3. 提前明确分工和约定。\n\n"
                "你可以在本平台的「组队匹配」板块发布招募，快速找到志同道合的队友。"
            ),
            "时间管理": (
                "大学生时间管理建议：\n\n"
                "1. 用「四象限」区分轻重缓急，先把必修和硬任务排进去；\n"
                "2. 学期初看培养方案，学期中按周规划，期末前留足复习时间；\n"
                "3. 给竞赛/实习留出整块时间，避免碎片化。"
            ),
            "毕业论文": (
                "毕业论文建议：\n\n"
                "1. 大四上学期尽早选题、定导师，别拖到下学期；\n"
                "2. 选题小而具体，方便做出成果；\n"
                "3. 按时间节点交开题、中期、初稿、答辩，避免临时赶工。"
            ),
            "挂科": (
                "挂科的后果与补救：\n\n"
                "1. 直接影响绩点（记 0 分），可能失去评奖评优、保研资格；\n"
                "2. 一般可参加补考或重修，重修后的成绩按学校规定计入绩点；\n"
                "3. 尽快确认补考/重修政策，避免影响学分进度。"
            ),
            "科研": (
                "本科生做科研的建议：\n\n"
                "1. 主动联系本专业老师，表达参与项目的意愿；\n"
                "2. 从文献阅读、数据处理等基础工作做起；\n"
                "3. 争取产出论文/专利/竞赛成果，对保研和留学都很有帮助。"
            ),
            "就业": (
                "本科就业准备：\n\n"
                "1. 尽早确定目标岗位方向，围绕岗位补技能；\n"
                "2. 实习经历 + 项目/竞赛成果是简历核心；\n"
                "3. 大三暑期实习 + 秋招是关键节点，提前刷笔试题、练面试。"
            ),
        }

        answer = (
            "这个问题我暂时没有收录专业答案。你可以问我关于**保研、考研、就业、留学、绩点、"
            "选课、竞赛、实习、转专业、奖学金、四六级、组队、时间管理、毕业论文、挂科、科研**等学业问题，"
            "我都会尽量给出可落地的建议。"
        )
        sources = []

        # 直接匹配当前问题
        for keyword, content in rule_base.items():
            if keyword in question:
                answer = content
                sources.append({
                    "title": "学途智导知识库",
                    "content": f"关于「{keyword}」的学业建议"
                })
                return {"answer": answer, "sources": sources, "method": "rule"}

        # 多轮上下文：若当前问题是短追问，回溯历史中最近的话题
        if history:
            for msg in reversed(history):
                if msg.get("role") == "user":
                    for keyword, content in rule_base.items():
                        if keyword in msg["content"]:
                            answer = "（延续上一个话题）\n\n" + content
                            sources.append({
                                "title": "学途智导知识库",
                                "content": f"关于「{keyword}」的学业建议"
                            })
                            return {"answer": answer, "sources": sources, "method": "rule"}
                    break

        return {"answer": answer, "sources": sources, "method": "rule"}


# 全局RAG服务实例
rag_service = RAGService()
