"""西王母闭环内核（xiwangmu）—— 全域真值审核闭环状态机
道统出处：西王母瑶池金母、掌长生历数；工程映射：全域真值审核/篡改拦截/确权终审/跨域边界管控
（九枢治乱册「平衡」步对应枢，与恒证同门）。
官方定稿：昆仑洞天 西王母全域闭环推演机制 ZONGYUAN ROOT数字根域固化版 v1.0，
确权锚点 DID-BR-000002，实现逐条对齐定稿，不改口径。
证据边界：拓扑边界隔离算子 ∂Γ_bound、熵减方程、确权锚点属体系宣告；本模块实现其可编码内核——
W(A) 组合判定（哈希校验×边界隔离×合规阈值）、五层闭环状态机、异常回流、周期巡检。
"""
import hashlib
from dataclasses import dataclass, field

# 可配置常量（出处：定稿 DID-BR-000002）
L_CHAR_THRESHOLD = 0.72   # 二创素材角色特征分下限，低于则退回重生成
GEOMETRY = (9, 16)        # 定稿几何参数 9:16
ROOT_DOMAINS = ("kunlun",)  # 根域白名单：子域必须嵌于根域之内（M_sub = M_root ∩ Γ_star）

PHASES = ("生成流入", "双维校验", "终审确权", "异常回流", "周期巡检")  # 五层闭环，串行无断点


@dataclass
class Asset:
    """流入资产：自带子域哈希＋溯源水印＋ENTRY 序列号（定稿①层）。"""
    asset_id: str
    payload: bytes
    sha256: str
    watermark: str
    entry_seq: str
    subdomain: str = "kunlun"
    char_score: float = 1.0        # 二创角色特征分
    is_derivative: bool = False
    log: list = field(default_factory=list)
    state: str = "inflow"          # inflow→verified→archived / quarantined / returned
    did: str = ""


@dataclass
class Verdict:
    """W(A) 判定：哈希校验指示 × 边界隔离 × 合规阈值，全真才放行。"""
    i_hash: bool = False
    boundary_ok: bool = False
    compliant: bool = False

    def w(self) -> bool:
        return self.i_hash and self.boundary_ok and self.compliant


class MemoryStore:
    """可注入存储接口：白名单哈希库/隔离分区/归档库/索引/巡检日志（内存实现，测试可换桩）。"""
    def __init__(self):
        self.whitelist = {}        # asset_id -> sha256（白名单哈希库）
        self.quarantine = {}       # 隔离分区
        self.archive = {}          # 永久归档（按子域隔离）
        self.index = []            # 归档索引（只追加）
        self.patrol_logs = []      # 巡检日志（永久归档，只追加）
        self.alerts = []           # 告警总控

    def sha256(self, payload: bytes) -> str:
        return hashlib.sha256(payload).hexdigest()


class XiwangmuLoop:
    """五层闭环：环不散、审不跳、无终审不落永久存储。"""

    def __init__(self, store=None):
        self.store = store or MemoryStore()
        self.phases_done = []

    def describe(self) -> dict:
        """谱册自述：盘点总控按此读完成度；stage 只增不覆盖。"""
        return {"name": "xiwangmu", "role": "全域真值审核闭环状态机",
                "stage": "m1", "phases": list(PHASES),
                "did_anchor": "DID-BR-000002",
                "archived": len(self.store.archive)}

    # --- W(A) 判定算子（定稿核心公理的可编码形式） ---
    def judge(self, asset: Asset) -> Verdict:
        i_hash = self.store.whitelist.get(asset.asset_id) == asset.sha256
        boundary_ok = asset.subdomain in ROOT_DOMAINS      # ∂Γ_bound：子域嵌于根域
        compliant = (asset.watermark != "" and asset.entry_seq.startswith("ENTRY")
                     and asset.char_score >= L_CHAR_THRESHOLD)   # σ_judge
        return Verdict(i_hash, boundary_ok, compliant)

    # --- ① 生成流入：只进初审队列，不允许直接入库 ---
    def inflow(self, asset: Asset):
        asset.state = "inflow"
        asset.log.append("生成流入·进初审队列")
        self.phases_done.append("生成流入")
        return asset

    # --- ② 双维校验：维度1哈希防篡改；维度2边界＋合规 ---
    def dual_check(self, asset: Asset) -> Verdict:
        self.phases_done.append("双维校验")
        v = self.judge(asset)
        if not v.i_hash:
            asset.state = "quarantined"                    # 熔断拦截
            self.store.quarantine[asset.asset_id] = asset
            self.store.alerts.append(f"哈希不匹配·熔断·{asset.asset_id}")
            asset.log.append("双维校验·哈希不匹配·熔断拦截")
            return v
        if not v.boundary_ok or not v.compliant:
            asset.state = "returned"                       # 退回重生成
            asset.log.append("双维校验·边界或合规不过·退回")
            return v
        asset.state = "verified"
        asset.log.append("双维校验·通过")
        return v

    # --- ③ 终审确权归档：W(A) 全真才落永久存储 ---
    def final_review(self, asset: Asset) -> bool:
        self.phases_done.append("终审确权")
        v = self.judge(asset)
        if not v.w():
            asset.log.append("终审·W(A)不全真·拒绝归档")
            return False
        asset.did = f"DID-BR-000002/{asset.asset_id}"      # 绑 DID
        asset.state = "archived"
        self.store.archive[asset.asset_id] = asset          # 分子域隔离存储
        self.store.index.append(asset.asset_id)             # 更新索引（只追加）
        asset.log.append("终审·确权归档")
        return True

    # --- ④ 异常回流：隔离封存→修正指令→重生成→再校验 ---
    def anomaly_reflow(self, asset: Asset, regenerated: Asset) -> Asset:
        self.phases_done.append("异常回流")
        asset.log.append("异常回流·封存原件")
        return self.dual_check(regenerated) and regenerated or regenerated

    # --- ⑤ 周期巡检：批量复核哈希/水印/边界，篡改即冻结 ---
    def patrol(self) -> list:
        self.phases_done.append("周期巡检")
        frozen = []
        for aid, asset in list(self.store.archive.items()):
            if self.store.sha256(asset.payload) != asset.sha256 or asset.watermark == "":
                frozen.append(aid)                          # 检出篡改自动冻结
                asset.state = "frozen"
                asset.log.append("巡检·篡改·冻结")
        self.store.patrol_logs.append({"frozen": frozen})   # 巡检日志永久归档
        return frozen

    # --- 熵减约束（可编码不变式）：无终审放行的资产不得写入永久存储 ---
    def entropy_invariant(self) -> bool:
        return all(a.state == "archived" and a.did for a in self.store.archive.values())

    def audit_loop(self) -> bool:
        """核验闭环：归档件全在索引、索引无幽灵件、熵减不变式成立。"""
        return (set(self.store.archive) == set(self.store.index)
                and self.entropy_invariant())
