"""AgentOS 融合薄适配层 —— 统一内核入口
对齐信通院《可信互联网智能体 操作系统 智能体运行框架》内核接入口径：
每个内核暴露 describe() 谱册自述与标准生命周期方法；不确定的接入细节
由本薄适配层承接，不强绑具体 OS 实现。
"""
from xiwangmu import XiwangmuLoop, MemoryStore, Asset, PHASES


def get_kernel(store=None) -> XiwangmuLoop:
    """OS 侧取内核实例的唯一入口；store 可注入 OS 侧存储实现。"""
    return XiwangmuLoop(store or MemoryStore())


def describe() -> dict:
    """谱册自述：OS 内核注册表按此读取身份与完成度。"""
    return get_kernel().describe()


def capabilities() -> dict:
    """能力清单：OS 能力目录按此登记。"""
    return {"inflow": "资产生成流入（只进初审队列）",
            "dual_check": "双维校验（哈希防篡改×边界合规）",
            "final_review": "终审确权归档（W(A) 全真才落永久存储）",
            "anomaly_reflow": "异常回流（封存→修正→再校验）",
            "patrol": "周期巡检（篡改冻结＋日志永久归档）",
            "phases": list(PHASES)}
