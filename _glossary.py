# -*- coding: utf-8 -*-
"""生成 LangGraph 中文文档术语/专有名词表（标准 .xlsx，无需第三方库）"""
import os, zipfile, html
from collections import Counter

OUT = 'D:/WorkSpace/WorkBuddy/langgraph-learning/LangGraph_术语专有名词表.xlsx'

# (英文术语, 中文译名, 类别, 说明, 来源页面)
TERMS = [
 # ---- 核心概念 ----
 ('LangGraph', 'LangGraph', '核心概念', 'LangChain 开源的底层编排框架，用于构建有状态、长时间运行的智能体与工作流，基于图与 Pregel 执行模型。', 'overview.html'),
 ('Graph API', '图 API', '核心概念', '以 StateGraph 声明节点、边与条件路由来构建图的低级 API，适合需要显式控制流的场景。', 'choosing-apis.html'),
 ('Functional API', '函数式 API', '核心概念', '以 @entrypoint、@task 装饰器用普通 Python 函数构建可持久化、可恢复工作流的 API。', 'functional-api.html'),
 ('StateGraph', '状态图（StateGraph）', '核心概念', 'Graph API 的主类，通过 add_node / add_edge / add_conditional_edges 定义图，编译后得到可执行的 Pregel 实例。', 'graph-api.html'),
 ('CompiledGraph', '已编译图', '核心概念', '调用 StateGraph.compile() 后生成的可执行对象，提供 invoke / ainvoke / stream / astream 等方法。', 'graph-api.html'),
 ('Node', '节点', '核心概念', '图中的一个计算单元，通常是接收状态并返回状态更新的 Python 函数或 Runnable。', 'graph-api-nodes.html'),
 ('Edge', '边', '核心概念', '连接两个节点的确定性跳转关系；普通边在当前超级步骤结束后触发。', 'graph-api-control-flow.html'),
 ('Conditional edge', '条件边', '核心概念', '根据当前状态动态决定下一个（或下一批）目标节点的路由函数。', 'graph-api-control-flow.html'),
 ('START', 'START（起始虚拟节点）', '核心概念', '表示图入口的特殊常量，用于为第一个真实节点添加入边。', 'graph-api-control-flow.html'),
 ('END', 'END（终止虚拟节点）', '核心概念', '表示图执行结束的特殊常量，通向 END 的边会终止本轮运行。', 'graph-api-control-flow.html'),
 ('State', '状态', '核心概念', '在节点间传递并持久化的共享数据结构，通常由 TypedDict、Pydantic 模型或 dataclass 定义。', 'graph-api-state.html'),
 ('State schema', '状态模式', '核心概念', '定义状态键及其类型的结构；每个节点返回的是对状态的更新（增量），而非完整状态。', 'graph-api-state.html'),
 ('Channel', '通道', '核心概念', 'Pregel 运行时中存储与传播状态值的底层原语，每个状态键对应一个通道。', 'pregel.html'),
 ('Reducer', '归约器', '核心概念', '决定如何把节点产生的新值与通道中已有值合并的函数；未指定时新值直接覆盖旧值。', 'graph-api-state.html'),
 ('add_messages', 'add_messages（消息归约器）', '核心概念', 'MessagesState 默认使用的归约器，按消息 ID 追加、更新或删除消息列表。', 'graph-api-state.html'),
 ('Super-step', '超级步骤（superstep）', '核心概念', 'Pregel 的一轮并行执行：所有可运行节点同时执行，随后统一处理通道更新，再进入下一轮。', 'pregel.html'),
 ('Pregel', 'Pregel 执行模型', '核心概念', 'Google 提出的批量同步并行图计算模型，LangGraph 运行时以此调度节点与通道。', 'pregel.html'),
 ('Runtime', '运行时（Runtime）', '核心概念', '传给节点的运行时对象，提供 store、stream_writer、config 等能力。', 'graph-api-nodes.html'),
 ('Config', '配置（Config）', '核心概念', '调用图时传入的运行配置，包含 configurable（如 thread_id、run_id）、回调与标签等。', 'persistence.html'),
 ('configurable', 'configurable（可配置字段）', '核心概念', 'Config 中用于传递 thread_id、checkpoint_id 等运行时参数的字典。', 'persistence.html'),
 ('Invocation', '一次调用（invocation）', '核心概念', '从入口到终止的一次完整图执行过程。', 'use-subgraphs.html'),
 ('Graph recursion limit', '图递归上限', '核心概念', '单次调用允许的最大超级步骤数，超出会抛出 GRAPH_RECURSION_LIMIT 错误，常用于防止无限循环。', 'errors/GRAPH_RECURSION_LIMIT.html'),

 # ---- 持久化与记忆 ----
 ('Persistence', '持久化', '持久化与记忆', '通过检查点保存器把图状态跨调用保存，使线程内多轮对话与断点恢复成为可能。', 'persistence.html'),
 ('Checkpointer', '检查点保存器', '持久化与记忆', '负责读取与写入检查点的组件，实现 BaseCheckpointSaver 接口；支持内存、SQLite、Postgres、Redis、MongoDB、Oracle 等后端。', 'checkpointers.html'),
 ('Checkpoint', '检查点', '持久化与记忆', '某个超级步骤完成时图状态的完整快照，包含通道值、元数据、来源与待写入记录。', 'persistence.html'),
 ('Checkpoint ID', '检查点 ID', '持久化与记忆', '检查点的唯一标识；父子检查点构成一条可回溯的历史链。', 'use-time-travel.html'),
 ('Thread', '线程', '持久化与记忆', '由 thread_id 标识的一段对话或执行序列，同一线程共享短期记忆与检查点历史。', 'persistence.html'),
 ('Thread ID', '线程 ID', '持久化与记忆', '在 configurable 中传入的线程唯一标识，决定检查点与线程状态的归属。', 'persistence.html'),
 ('BaseCheckpointSaver', 'BaseCheckpointSaver（检查点保存器基类）', '持久化与记忆', '检查点保存器的抽象基类，自定义持久化后端需实现其 put / get / list / delete_thread 等方法。', 'checkpointers.html'),
 ('Store', '存储（Store）', '持久化与记忆', '跨线程、跨对话的长期记忆键值/文档存储，实现 BaseStore 接口，支持命名空间与语义检索。', 'stores.html'),
 ('BaseStore', 'BaseStore（存储基类）', '持久化与记忆', '长期记忆存储的抽象基类，提供 get / put / search / delete 等操作。', 'stores.html'),
 ('Short-term memory', '短期记忆', '持久化与记忆', '线程级状态，由检查点保存器在多次调用之间持久化，用于跟踪多轮对话。', 'add-memory.html'),
 ('Long-term memory', '长期记忆', '持久化与记忆', '跨线程保存的用户专属或应用级数据，通过 Store 在节点中读写。', 'add-memory.html'),
 ('Namespace', '命名空间（namespace）', '持久化与记忆', 'Store 中组织记忆条目的层级路径（如 (user_id, "memories")），用于隔离不同用户或作用域的数据。', 'stores.html'),
 ('Semantic search', '语义搜索', '持久化与记忆', '在 Store 中按向量相似度检索记忆条目，需要支持向量索引的后端（如 Postgres pgvector、MongoDB Atlas Vector Search）。', 'stores.html'),
 ('Durability mode', '持久性模式', '持久化与记忆', '检查点写入的持久级别（如 sync / async / exit），在性能与故障恢复可靠性之间权衡。', 'checkpointers.html'),
 ('setup()', 'setup()（初始化迁移）', '持久化与记忆', '数据库后端检查点保存器或 store 上用于创建所需表结构/索引的方法，首次使用前需调用。', 'add-memory.html'),
 ('DeltaChannel', '增量通道（DeltaChannel）', '持久化与记忆', '只保存每步增量 delta 而非完整累积值的通道类型，可显著降低长线程的检查点开销。', 'pregel.html'),
 ('Topic', 'Topic（主题通道）', '持久化与记忆', 'Pregel 内置通道，按规则累积/清空值，常用于实现循环与归约示例。', 'pregel.html'),
 ('LastValue', 'LastValue（末值通道）', '持久化与记忆', '只保留最近一次写入值的默认通道。', 'pregel.html'),
 ('Memory', '记忆', '持久化与记忆', '智能体跨交互保持上下文的能力，在 LangGraph 中分为短期记忆与长期记忆。', 'add-memory.html'),

 # ---- 控制流与执行 ----
 ('Send', 'Send（动态分发）', '控制流与执行', '用于从条件边向多个节点并行发送各自独立状态包的对象，实现 map-reduce 式的并行扇出与汇总。', 'graph-api-send-command.html'),
 ('Command', 'Command（命令）', '控制流与执行', '节点可返回的统一控制对象，同时携带状态更新、跳转目标（goto）、恢复值（resume）与图迁移（graph）。', 'graph-api-send-command.html'),
 ('Interrupt', '中断（interrupt）', '控制流与执行', '在图执行中暂停并等待外部输入/审批的机制，状态被保存后可无限期等待恢复。', 'interrupts.html'),
 ('Human-in-the-loop', '人在回路', '控制流与执行', '通过中断把人工审批、编辑或输入嵌入自动化流程的模式。', 'interrupts.html'),
 ('Resume', '恢复（resume）', '控制流与执行', '以 Command(resume=...) 或传入 resume 值从中断点继续执行，跳过已完成的计算。', 'interrupts.html'),
 ('Replay', '重放', '控制流与执行', '恢复时从入口重新执行并复用检查点中已完成节点的缓存结果的过程。', 'functional-api.html'),
 ('Time travel', '时光回溯', '控制流与执行', '从历史检查点重新执行或分叉，用于调试、重试与探索替代路径。', 'use-time-travel.html'),
 ('Fork', '分叉（fork）', '控制流与执行', '从某个历史检查点创建新的执行分支，而不覆盖原有历史。', 'use-time-travel.html'),
 ('Conditional branching', '条件分支', '控制流与执行', '依据状态在多条路径中选择其一的控制流结构。', 'graph-api-control-flow.html'),
 ('Cycle', '循环', '控制流与执行', '图中允许回边的结构，用于迭代、重试与多轮推理，需配合递归上限使用。', 'graph-api-control-flow.html'),
 ('Parallel execution', '并行执行', '控制流与执行', '同一超级步骤中多个节点同时执行；常通过 Send 或扇出边实现。', 'graph-api-send-command.html'),
 ('Subgraph', '子图', '控制流与执行', '作为另一张图中的节点使用的图，可复用组件并隔离状态与检查点命名空间。', 'use-subgraphs.html'),
 ('Checkpoint namespace', '检查点命名空间', '控制流与执行', '子图检查点在父线程中的隔离前缀，决定子图状态如何与父图关联。', 'use-subgraphs.html'),
 ('Subgraph persistence', '子图持久化', '控制流与执行', '子图与父图之间检查点传播与隔离的策略（如 per-thread、per-invocation、stateless）。', 'use-subgraphs.html'),
 ('Entrypoint', '入口点（@entrypoint）', '控制流与执行', 'Functional API 中标记工作流主入口函数的装饰器，定义可恢复执行的起点。', 'functional-api.html'),
 ('Task', '任务（@task）', '控制流与执行', 'Functional API 中标记可缓存、可重试、可恢复的独立计算单元的装饰器。', 'functional-api.html'),

 # ---- 流式输出 ----
 ('Streaming', '流式输出', '流式输出', '在图执行过程中实时产出中间结果，避免等待整次运行结束。', 'streaming.html'),
 ('stream()', 'stream()（同步流式调用）', '流式输出', '同步流式执行图的方法，可按 stream_mode 产出增量数据。', 'streaming.html'),
 ('astream()', 'astream()（异步流式调用）', '流式输出', '异步流式执行图的方法，适合异步服务与并发场景。', 'streaming.html'),
 ('stream_events()', 'stream_events()（事件流）', '流式输出', '按事件粒度输出执行轨迹的流式接口，支持 v1/v2/v3 版本。', 'event-streaming.html'),
 ('astream_events()', 'astream_events()（异步事件流）', '流式输出', 'stream_events() 的异步版本。', 'event-streaming.html'),
 ('Stream mode', '流式模式（stream_mode）', '流式输出', '指定流式输出内容类型的参数，如 values、updates、messages、custom、debug、checkpoints、tasks。', 'streaming.html'),
 ('Stream output format v2', 'v2 流式输出格式', '流式输出', '统一的分块格式 StreamPart，每个分块带 type、ns、data 字段，支持类型安全与 Pydantic 转换。', 'streaming.html'),
 ('StreamPart', 'StreamPart（流式分块）', '流式输出', 'v2 流式格式中的统一分块类型，包含 type、ns、data 三个键。', 'streaming.html'),
 ('Custom stream', '自定义流', '流式输出', '通过 get_stream_writer() 写入任意可 JSON 序列化数据，并以 custom 模式在前端读取。', 'streaming.html'),
 ('get_stream_writer()', 'get_stream_writer()（流写入器）', '流式输出', '在节点或工具中获取流写入器以发送自定义事件的函数。', 'streaming.html'),
 ('Event streaming', '事件流式输出', '流式输出', '以事件为单位的流式接口，提供模型调用、工具调用、节点生命周期等细粒度事件。', 'event-streaming.html'),
 ('tool-call-delta', 'tool-call-delta（工具调用增量事件）', '流式输出', '只携带工具调用参数新增部分的事件类型，取代重复完整参数的旧事件。', 'changelog.html'),
 ('text-delta', 'text-delta（文本增量事件）', '流式输出', '只携带文本新增部分的流式事件。', 'changelog.html'),
 ('disable_streaming', 'disable_streaming（禁用流式参数）', '流式输出', '聊天模型上的参数，通过基类禁用底层流式调用，用于不支持流式的模型集成。', 'streaming.html'),

 # ---- 容错与可靠性 ----
 ('Fault tolerance', '容错', '容错与可靠性', '通过重试、错误处理器、超时与优雅关闭等机制提高图执行稳定性。', 'fault-tolerance.html'),
 ('Retry policy', '重试策略', '容错与可靠性', '控制节点或任务在失败后重试的次数、退避间隔与可重试异常类型的配置。', 'fault-tolerance.html'),
 ('Error handler', '错误处理器', '容错与可靠性', '在重试耗尽后运行的恢复函数，可接收 NodeError 并返回 Command 更新状态或改道。', 'fault-tolerance.html'),
 ('NodeTimeoutError', 'NodeTimeoutError（节点超时错误）', '容错与可靠性', '节点执行超过 timeout / idle_timeout 时抛出的异常，默认可重试。', 'fault-tolerance.html'),
 ('TimeoutPolicy', 'TimeoutPolicy（超时策略）', '容错与可靠性', '定义 run_timeout（墙钟超时）与 idle_timeout（空闲超时）的策略对象。', 'fault-tolerance.html'),
 ('Graceful shutdown', '优雅关闭', '容错与可靠性', '在当前超级步骤完成后协作式停止运行并保存可恢复检查点的机制。', 'fault-tolerance.html'),
 ('RunControl', 'RunControl（运行控制）', '容错与可靠性', '用于从外部线程请求停止/排空运行中执行的控制对象。', 'fault-tolerance.html'),
 ('GraphDrained', 'GraphDrained（图已排空异常）', '容错与可靠性', '优雅关闭触发时抛出的异常，可用相同配置恢复执行。', 'fault-tolerance.html'),
 ('Idempotency', '幂等性', '容错与可靠性', '重复执行同一操作不产生额外副作用的能力，是实现可靠重放与重试的关键。', 'functional-api.html'),
 ('INVALID_CONCURRENT_GRAPH_UPDATE', '并发图更新冲突错误', '容错与可靠性', '多个并行节点同时写入同一非归约状态键时抛出的错误；需为该键提供 reducer。', 'errors/INVALID_CONCURRENT_GRAPH_UPDATE.html'),
 ('MISSING_CHECKPOINTER', '缺少检查点保存器错误', '容错与可靠性', '调用需要持久化的接口（如 get_state、interrupt）但未配置 checkpointer 时抛出的错误。', 'errors/MISSING_CHECKPOINTER.html'),
 ('GRAPH_RECURSION_LIMIT', '图递归上限错误', '容错与可靠性', '执行超过 recursion_limit 时抛出的错误，常由无条件循环引起。', 'errors/GRAPH_RECURSION_LIMIT.html'),
 ('INVALID_CHAT_HISTORY', '无效聊天历史错误', '容错与可靠性', '发送给模型的消息序列不符合提供商约束（如角色顺序、工具调用配对）时抛出的错误。', 'errors/INVALID_CHAT_HISTORY.html'),
 ('INVALID_GRAPH_NODE_RETURN_VALUE', '无效节点返回值错误', '容错与可靠性', '节点返回值无法与状态模式合并时抛出的错误。', 'errors/INVALID_GRAPH_NODE_RETURN_VALUE.html'),
 ('MULTIPLE_SUBGRAPHS', '多子图命名冲突错误', '容错与可靠性', '同一父图中存在多个未指定唯一名称的同名子图时抛出的错误。', 'errors/MULTIPLE_SUBGRAPHS.html'),

 # ---- 部署与生态工具 ----
 ('LangSmith', 'LangSmith', '部署与生态工具', 'LangChain 提供的可观测性、评估、追踪与部署平台。', 'observability.html'),
 ('LangSmith Cloud', 'LangSmith Cloud', '部署与生态工具', '全托管云部署平台，支持有状态、长时间运行的智能体部署与扩展。', 'deploy.html'),
 ('LangSmith Studio', 'LangSmith Studio', '部署与生态工具', '专用的智能体 IDE，用于可视化、交互和调试实现 Agent Server API 的系统。', 'studio.html'),
 ('Agent Server', 'Agent Server（智能体服务端）', '部署与生态工具', '为已部署图提供运行、流式与状态查询的 HTTP API 服务。', 'deploy.html'),
 ('LangGraph CLI', 'LangGraph CLI', '部署与生态工具', '用于本地构建、运行与管理 LangGraph 服务的命令行工具。', 'local-server.html'),
 ('Local server', '本地服务器', '部署与生态工具', '在本地启动 LangGraph API 服务以便开发与联调。', 'local-server.html'),
 ('Observability', '可观测性', '部署与生态工具', '通过追踪、日志与指标监控图执行的运行状况。', 'observability.html'),
 ('Tracing', '追踪', '部署与生态工具', '记录每次运行中各节点、模型调用与工具调用的执行链路与时间线。', 'observability.html'),
 ('MCP', 'MCP（模型上下文协议）', '部署与生态工具', 'Model Context Protocol，用于让模型/智能体与外部工具、数据源和提示词服务器互操作的标准协议。', 'changelog.html'),
 ('FastMCP', 'FastMCP', '部署与生态工具', '构建 MCP 服务器与客户端的 Python 框架，被 LangChain 的 MCP 适配器使用。', 'changelog.html'),
 ('MCPAdapter', 'MCPAdapter（MCP 适配器）', '部署与生态工具', '将 MCP 服务器工具转换为 LangChain 工具的适配器，支持 stdio、HTTP、进程内等多种传输。', 'changelog.html'),
 ('PIIMiddleware', 'PIIMiddleware（敏感信息中间件）', '部署与生态工具', '用于检测与脱敏个人身份信息（PII）的内置中间件。', 'changelog.html'),
 ('Middleware', '中间件', '部署与生态工具', '包裹智能体执行前后逻辑的可组合组件，用于提示词修改、工具拦截、Retry、摘要等。', 'changelog.html'),
 ('create_agent', 'create_agent（智能体工厂）', '部署与生态工具', 'LangChain 中用于创建 ReAct 风格智能体的高层函数，底层可基于 LangGraph 构建。', 'changelog.html'),
 ('LangChain', 'LangChain', '部署与生态工具', '用于构建 LLM 应用的开源框架，与 LangGraph 同属 LangChain 生态。', 'overview.html'),
 ('Runnable', 'Runnable（可运行对象）', '部署与生态工具', 'LangChain 的统一执行抽象，节点可直接是 Runnable 或普通函数。', 'graph-api-nodes.html'),
 ('Chat model', '聊天模型', '部署与生态工具', '以消息列表为输入输出的模型接口，是 LangGraph 智能体节点的常见组件。', 'streaming.html'),
 ('Tool', '工具', '部署与生态工具', '可供模型调用以执行外部操作或查询的函数式组件。', 'graph-api-nodes.html'),
 ('ToolMessage', 'ToolMessage（工具消息）', '部署与生态工具', '承载工具执行结果的消息类型，需与带工具调用的 AIMessage 成对出现。', 'add-memory.html'),
 ('AIMessage', 'AIMessage（AI 消息）', '部署与生态工具', '模型输出的消息类型，可包含文本内容、工具调用与用量信息。', 'streaming.html'),
 ('SystemMessage', 'SystemMessage（系统消息）', '部署与生态工具', '向模型提供系统级指令的消息类型。', 'changelog.html'),
 ('HumanMessage', 'HumanMessage（用户消息）', '部署与生态工具', '表示用户输入的消息类型；许多提供商要求消息历史以用户消息开头。', 'add-memory.html'),
 ('MessagesState', 'MessagesState（消息状态）', '部署与生态工具', '内置状态类型，包含经 add_messages 归约的 messages 键，常用于对话智能体。', 'graph-api-state.html'),
 ('RemoveMessage', 'RemoveMessage（删除消息指令）', '部署与生态工具', '配合 add_messages 从状态中删除指定 ID 消息的特殊消息对象。', 'add-memory.html'),
 ('ReAct', 'ReAct（推理-行动范式）', '部署与生态工具', '交替进行推理与工具调用以完成任务的智能体模式。', 'sql-agent.html'),
 ('RAG', 'RAG（检索增强生成）', '部署与生态工具', '先检索外部知识再生成答案的架构，可用 LangGraph 编排为多步流程。', 'agentic-rag.html'),

 # ---- 前端 ----
 ('useStream', 'useStream（React Hook）', '前端', 'LangGraph 前端 SDK 的核心 React Hook，连接后端图执行流并提供消息、状态与子图发现数据。', 'frontend/graph-execution.html'),
 ('useChannel', 'useChannel（通道 Hook）', '前端', '缓冲指定自定义通道事件并返回事件数组的 React Hook，适合渲染事件日志。', 'frontend/custom-stream-channels.html'),
 ('useChannelEffect', 'useChannelEffect（通道副作用 Hook）', '前端', '对每个自定义通道事件调用回调而不触发重渲染的 React Hook。', 'frontend/custom-stream-channels.html'),
 ('useMessages', 'useMessages（消息 Hook）', '前端', '读取类型化、已组装消息列表的选择器 Hook，支持按节点命名空间限定范围。', 'frontend/custom-stream-channels.html'),
 ('useValues', 'useValues（状态值 Hook）', '前端', '读取整图状态值的选择器 Hook。', 'frontend/custom-stream-channels.html'),
 ('useToolCalls', 'useToolCalls（工具调用 Hook）', '前端', '读取类型化工具调用列表的选择器 Hook。', 'frontend/custom-stream-channels.html'),
 ('SubgraphDiscoverySnapshot', 'SubgraphDiscoverySnapshot（子图发现快照）', '前端', '流中发现的子图/节点快照，包含 nodeName、status 等信息，用于生成节点卡片与命名空间路由。', 'frontend/graph-execution.html'),
 ('Graph execution card', '图执行卡片', '前端', '为每个图节点渲染状态徽章、实时流式内容与可折叠正文的 UI 组件模式。', 'frontend/graph-execution.html'),
 ('StreamPart projection', 'StreamPart 投影', '前端', 'v3 事件流中按通道提供的带类型投影（如 run.values、run.messages、run.lifecycle、run.subgraphs）。', 'changelog.html'),
 ('Namespace-scoped selector', '命名空间范围选择器', '前端', '只订阅特定节点/子图命名空间事件的选择器，用于并行路径的 UI 隔离。', 'frontend/custom-stream-channels.html'),

 # ---- 常见模式与术语 ----
 ('Workflows', '工作流', '常见模式与术语', '按固定或条件步骤编排的确定性流程，通常由 Graph API 显式定义。', 'workflows-agents.html'),
 ('Agents', '智能体', '常见模式与术语', '由 LLM 驱动、可自主选择工具与下一步动作的系统，是工作流的一种动态形态。', 'workflows-agents.html'),
 ('Router', '路由器', '常见模式与术语', '根据输入或状态把执行导向不同分支的节点或条件边逻辑。', 'workflows-agents.html'),
 ('Orchestrator-worker', '编排者-执行者模式', '常见模式与术语', '一个编排节点拆分任务并分发给多个工作节点，再汇总结果的模式。', 'workflows-agents.html'),
 ('Evaluator-optimizer', '评估者-优化者模式', '常见模式与术语', '生成与评估交替迭代以持续改进输出的循环模式。', 'workflows-agents.html'),
 ('Summarization', '摘要（消息摘要）', '常见模式与术语', '当消息历史过长时用聊天模型生成摘要以控制上下文窗口占用。', 'add-memory.html'),
 ('Trim messages', '裁剪消息', '常见模式与术语', '按 token 数或条数保留最近消息、截断较早消息的策略。', 'add-memory.html'),
 ('Context window', '上下文窗口', '常见模式与术语', '模型单次输入可容纳的最大 token 数量。', 'add-memory.html'),
 ('Backward compatibility', '向后兼容性', '常见模式与术语', '新版本保持旧 API 与持久化数据可读可用的能力。', 'backward-compatibility.html'),
 ('Version compatibility and rollbacks', '版本兼容与回滚', '常见模式与术语', '升级或降级版本时保证已有检查点与通道数据可正确读取的规则与步骤。', 'pregel.html'),
 ('Determinism', '确定性', '常见模式与术语', '相同输入与状态重复执行得到相同结果的性质，是可重放与重放一致性的前提。', 'choosing-apis.html'),
 ('Idempotent write', '幂等写入', '常见模式与术语', '检查点写入采用按步骤与 ID 去重的方式，避免重试造成重复副作用。', 'persistence.html'),
 ('Human approval', '人工审批', '常见模式与术语', '在执行敏感操作（如工具调用）前暂停并等待人工确认的交互模式。', 'interrupts.html'),
 ('Case studies', '案例研究', '常见模式与术语', '真实团队使用 LangGraph 构建生产级智能体的实践案例。', 'case-studies.html'),
 ('Functional API vs Graph API', '函数式 API 与图 API 的选择', '常见模式与术语', '按控制流复杂度与代码风格在两套 API 之间取舍的指导。', 'choosing-apis.html'),
 ('Application structure', '应用结构', '常见模式与术语', 'LangGraph 项目的推荐目录组织与代码拆分方式。', 'application-structure.html'),
 ('Testing', '测试', '常见模式与术语', '针对节点、条件边与整图行为的单元测试与集成测试方法。', 'test.html'),
 ('Visualize your graph', '图可视化', '常见模式与术语', '将 StateGraph 结构导出为图形表示以检查节点与边的连接关系。', 'graph-api-visualize.html'),
]

# 去重（保留首次出现）
seen = set()
ROWS = []
for t in TERMS:
    if t[0] in seen: continue
    seen.add(t[0])
    ROWS.append(t)

def esc(s):
    return html.escape(str(s), quote=False)

def inline_cell(ref, text, style):
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{esc(text)}</t></is></c>'

def col_letter(n):
    s = ''
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s

def build_sheet1():
    headers = ['序号', '英文术语', '中文译名', '类别', '说明', '来源页面']
    widths = [7, 34, 34, 18, 78, 36]
    cols = ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(widths, 1))
    rows = ['<row r="1" ht="28" customHeight="1">' + ''.join(inline_cell(f'{col_letter(i)}1', h, 1) for i, h in enumerate(headers, 1)) + '</row>']
    for idx, (en, zh, cat, desc, src) in enumerate(ROWS, 1):
        st = 3 if idx % 2 == 0 else 2
        cells = [inline_cell('A' + str(idx + 1), idx, 4),
                 inline_cell('B' + str(idx + 1), en, st),
                 inline_cell('C' + str(idx + 1), zh, st),
                 inline_cell('D' + str(idx + 1), cat, st),
                 inline_cell('E' + str(idx + 1), desc, st),
                 inline_cell('F' + str(idx + 1), src, st)]
        rows.append(f'<row r="{idx+1}" ht="42" customHeight="1">' + ''.join(cells) + '</row>')
    n = len(ROWS) + 1
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>
<sheetFormatPr defaultRowHeight="20"/><cols>{cols}</cols>
<sheetData>{''.join(rows)}</sheetData>
<autoFilter ref="A1:F{n}"/>
</worksheet>'''

def build_sheet2():
    cnt = Counter(t[2] for t in ROWS)
    rows = ['<row r="1" ht="26" customHeight="1">' + inline_cell('A1', '类别', 1) + inline_cell('B1', '术语数量', 1) + '</row>']
    for i, (cat, n) in enumerate(cnt.most_common(), 2):
        rows.append(f'<row r="{i}">' + inline_cell('A' + str(i), cat, 2) + inline_cell('B' + str(i), n, 4) + '</row>')
    i = len(cnt) + 2
    rows.append(f'<row r="{i}">' + inline_cell('A' + str(i), '合计', 1) + inline_cell('B' + str(i), len(ROWS), 1) + '</row>')
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<sheetViews><sheetView workbookViewId="0"/></sheetViews>
<cols><col min="1" max="1" width="24" customWidth="1"/><col min="2" max="2" width="14" customWidth="1"/></cols>
<sheetData>{''.join(rows)}</sheetData>
</worksheet>'''

STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="2">
<font><sz val="11"/><name val="Microsoft YaHei"/><color rgb="FF1A2230"/></font>
<font><b/><sz val="11"/><name val="Microsoft YaHei"/><color rgb="FFFFFFFF"/></font>
</fonts>
<fills count="4">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FF2563EB"/><bgColor indexed="64"/></patternFill></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFF3F7FF"/><bgColor indexed="64"/></patternFill></fill>
</fills>
<borders count="2">
<border><left/><right/><top/><bottom/><diagonal/></border>
<border><left style="thin"><color rgb="FFDCE3EC"/></left><right style="thin"><color rgb="FFDCE3EC"/></right><top style="thin"><color rgb="FFDCE3EC"/></top><bottom style="thin"><color rgb="FFDCE3EC"/></bottom><diagonal/></border>
</borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="5">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>
</cellXfs>
</styleSheet>'''

def main():
    files = {
        '[Content_Types].xml': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>''',
        '_rels/.rels': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>''',
        'xl/workbook.xml': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="术语专有名词表" sheetId="1" r:id="rId1"/><sheet name="分类统计" sheetId="2" r:id="rId2"/></sheets>
</workbook>''',
        'xl/_rels/workbook.xml.rels': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>''',
        'xl/styles.xml': STYLES,
        'xl/worksheets/sheet1.xml': build_sheet1(),
        'xl/worksheets/sheet2.xml': build_sheet2(),
    }
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content.encode('utf-8'))
    print('wrote', OUT, 'terms', len(ROWS), 'size', os.path.getsize(OUT))

if __name__ == '__main__':
    main()
