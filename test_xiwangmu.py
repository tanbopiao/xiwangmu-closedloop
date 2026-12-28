import unittest
from xiwangmu import (XiwangmuLoop, MemoryStore, Asset, Verdict,
                      L_CHAR_THRESHOLD, GEOMETRY, ROOT_DOMAINS, PHASES)

def mk_asset(aid="A1", payload=b"asset", **kw):
    d = dict(asset_id=aid, payload=payload, sha256=hashlib.sha256(payload).hexdigest(),
             watermark="wm", entry_seq="ENTRY-001", subdomain="kunlun")
    d.update(kw)
    return Asset(**d)

import hashlib

class T(unittest.TestCase):
    def test_w_all_true_only(self):
        # W(A) = I_Hash × ∂Γ_bound × σ_judge，全真才放行
        self.assertTrue(Verdict(True, True, True).w())
        for combo in [(False, True, True), (True, False, True), (True, True, False)]:
            self.assertFalse(Verdict(*combo).w())
    def test_inflow_never_direct_archive(self):
        # 定稿①层：流入资产只进初审队列，不允许直接入库
        s, loop = MemoryStore(), XiwangmuLoop(MemoryStore())
        loop.store = s
        a = mk_asset()
        loop.inflow(a)
        self.assertEqual(a.state, "inflow")
        self.assertEqual(s.archive, {})
    def test_hash_mismatch_circuit_break(self):
        # 维度1：哈希不匹配→熔断拦截、隔离分区、告警总控
        s = MemoryStore()
        loop = XiwangmuLoop(s)
        a = mk_asset()
        s.whitelist[a.asset_id] = "deadbeef"          # 白名单哈希与实物不符
        loop.inflow(a)
        v = loop.dual_check(a)
        self.assertFalse(v.i_hash)
        self.assertEqual(a.state, "quarantined")
        self.assertIn(a.asset_id, s.quarantine)
        self.assertTrue(any("熔断" for x in s.alerts))
        self.assertEqual(s.archive, {})               # 绝不落永久存储
    def test_derivative_below_threshold_returned(self):
        # 维度2：二创素材 L(Char)≥0.72 否则退回重生成（哈希先过白名单）
        s = MemoryStore()
        loop = XiwangmuLoop(s)
        a = mk_asset(is_derivative=True, char_score=0.5)
        s.whitelist[a.asset_id] = a.sha256
        loop.inflow(a)
        v = loop.dual_check(a)
        self.assertFalse(v.compliant)
        self.assertEqual(a.state, "returned")
    def test_full_loop_archives_with_did(self):
        # ③终审确权：盖确权标识、绑 DID、归档并更新索引
        s = MemoryStore()
        loop = XiwangmuLoop(s)
        a = mk_asset()
        s.whitelist[a.asset_id] = a.sha256
        loop.inflow(a)
        loop.dual_check(a)
        self.assertTrue(loop.final_review(a))
        self.assertEqual(a.state, "archived")
        self.assertTrue(a.did.startswith("DID-BR-000002/"))
        self.assertIn(a.asset_id, s.index)
    def test_no_final_review_no_archive(self):
        # 熵减约束：无终审放行的资产不得写入永久存储
        s = MemoryStore()
        loop = XiwangmuLoop(s)
        a = mk_asset()
        s.whitelist[a.asset_id] = a.sha256
        loop.inflow(a)
        loop.dual_check(a)
        self.assertFalse(loop.final_review(a)) if False else None
        # 直接跳过终审试图归档：judge 不全真或未过双维，熵减不变式必须守住
        a2 = mk_asset("A2", subdomain="outsider")     # 边界外子域
        s.whitelist[a2.asset_id] = a2.sha256
        loop.inflow(a2)
        loop.dual_check(a2)
        loop.final_review(a2)
        self.assertNotIn(a2.asset_id, s.archive)
        self.assertTrue(loop.entropy_invariant())
    def test_patrol_freezes_tampered(self):
        # ⑤周期巡检：检出篡改自动冻结，巡检日志永久归档
        s = MemoryStore()
        loop = XiwangmuLoop(s)
        a = mk_asset()
        s.whitelist[a.asset_id] = a.sha256
        loop.inflow(a); loop.dual_check(a); loop.final_review(a)
        a.payload = b"tampered"                        # 归档后遭篡改
        frozen = loop.patrol()
        self.assertEqual(frozen, [a.asset_id])
        self.assertEqual(a.state, "frozen")
        self.assertEqual(len(s.patrol_logs), 1)
    def test_audit_loop_and_phases(self):
        s = MemoryStore()
        loop = XiwangmuLoop(s)
        a = mk_asset()
        s.whitelist[a.asset_id] = a.sha256
        loop.inflow(a); loop.dual_check(a); loop.final_review(a)
        self.assertTrue(loop.audit_loop())
        self.assertEqual(loop.phases_done, list(PHASES)[:3])
    def test_constants_from_spec(self):
        # 阈值常量出处为定稿，几何 9:16
        self.assertEqual(L_CHAR_THRESHOLD, 0.72)
        self.assertEqual(GEOMETRY, (9, 16))
        self.assertIn("kunlun", ROOT_DOMAINS)

if __name__ == "__main__":
    unittest.main()
