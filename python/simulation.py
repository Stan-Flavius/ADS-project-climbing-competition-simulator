import random
from engines import BSTEngine, RBTEngine, HeapEngine
from typing import Optional


class Competitor:
    def __init__(self, cid: int, name: str, category: str, team: str):
        self.cid = cid
        self.name = name
        self.category = category
        self.team = team
        self.score = 0
        self.tops = 0
        self.zones = 0
        self.attempts = 0


class CompetitionSimulator:
    def __init__(self, num_problems: int = 4):
        self.bst = BSTEngine()
        self.rbt = RBTEngine()
        self.heaps: dict[int, HeapEngine] = {
            i: HeapEngine() for i in range(num_problems)
        }
        self.num_problems = num_problems
        self._competitors: dict[int, Competitor] = {}
        self._used_ids: set[int] = set()
        self._log: list[str] = []

    def add_competitor(self, name: str, category: str, team: str) -> int:
        cid = random.randint(100, 999)
        while cid in self._used_ids:
            cid = random.randint(100, 999)
        self._used_ids.add(cid)
        comp = Competitor(cid, name, category, team)
        self._competitors[cid] = comp
        self.bst.insert(cid, name, category, team)
        self.rbt.insert(0, cid)
        self._log.append(f"Registered #{cid} {name} ({category} / {team})")
        return cid

    def remove_competitor(self, cid: int) -> bool:
        if cid not in self._competitors:
            return False
        comp = self._competitors[cid]
        self.bst.delete(cid)
        self.rbt.delete(comp.score, cid)
        del self._competitors[cid]
        self._log.append(f"Removed competitor #{cid}")
        return True

    def get_competitor(self, cid: int) -> Optional[Competitor]:
        return self._competitors.get(cid)

    def queue_for_problem(self, cid: int, problem_id: int) -> dict:
        if cid not in self._competitors or problem_id not in self.heaps:
            return {"status": "error"}
        comp = self._competitors[cid]
        priority = max(1, 100 - comp.score)
        resp = self.heaps[problem_id].insert(priority, cid)
        self._log.append(f"#{cid} {comp.name} queued for Problem {problem_id + 1} (priority={priority})")
        return resp

    def next_climber(self, problem_id: int) -> Optional[Competitor]:
        if problem_id not in self.heaps:
            return None
        resp = self.heaps[problem_id].extract_min()
        if resp.get("status") == "error":
            return None
        cid = resp.get("competitor_id", -1)
        self._log.append(f"Next on Problem {problem_id + 1}: #{cid}")
        return self._competitors.get(cid)

    def merge_queues(self, problem_a: int, problem_b: int) -> dict:
        if problem_a not in self.heaps or problem_b not in self.heaps:
            return {"status": "error"}
        dump_b = self.heaps[problem_b].dump()
        items_b = _extract_heap_items(dump_b.get("heap", []))
        resp = self.heaps[problem_a].merge(items_b)
        self.heaps[problem_b].close()
        self.heaps[problem_b] = HeapEngine()
        self._log.append(f"Merged Problem {problem_b + 1} queue into Problem {problem_a + 1}")
        return resp

    def dump_queue(self, problem_id: int) -> dict:
        if problem_id not in self.heaps:
            return {}
        return self.heaps[problem_id].dump()

    def record_top(self, cid: int) -> bool:
        return self._update_score(cid, delta=25, event="TOP")

    def record_zone(self, cid: int) -> bool:
        return self._update_score(cid, delta=10, event="ZONE")

    def record_attempt(self, cid: int) -> bool:
        return self._update_score(cid, delta=-1, event="ATTEMPT")

    def _update_score(self, cid: int, delta: int, event: str) -> bool:
        comp = self._competitors.get(cid)
        if not comp:
            return False
        if delta < 0 and comp.score == 0:
            self._log.append(f"#{cid} {comp.name}: score already at 0, attempt not recorded")
            return False
        old_score = comp.score
        self.rbt.delete(old_score, cid)
        comp.score = max(0, comp.score + delta)
        self.rbt.insert(comp.score, cid)
        self._log.append(f"#{cid} {comp.name}: {event} score {old_score} -> {comp.score}")
        return True

    def get_leaderboard(self) -> list[dict]:
        resp = self.rbt.inorder()
        entries = resp.get("leaderboard", [])
        result = []
        for entry in reversed(entries):
            cid = entry.get("competitor_id", -1)
            comp = self._competitors.get(cid)
            result.append({
                "rank": 0,
                "cid": cid,
                "name": comp.name if comp else "?",
                "category": comp.category if comp else "?",
                "team": comp.team if comp else "?",
                "score": entry.get("key", 0),
                "color": entry.get("color", "black"),
            })
        for i, entry in enumerate(result):
            entry["rank"] = i + 1
        return result

    def get_leader(self) -> Optional[Competitor]:
        resp = self.rbt.maximum()
        if not resp.get("found"):
            return None
        return self._competitors.get(resp.get("competitor_id", -1))

    def dump_bst(self) -> dict:
        return self.bst.dump().get("tree")

    def dump_rbt(self) -> dict:
        return self.rbt.dump().get("tree")

    def dump_heap(self, problem_id: int) -> list:
        return self.heaps[problem_id].dump().get("heap", [])

    def get_log(self) -> list[str]:
        return list(reversed(self._log[-30:]))

    def close(self):
        self.bst.close()
        self.rbt.close()
        for h in self.heaps.values():
            h.close()


def _extract_heap_items(trees: list) -> list[tuple[int, int]]:
    items = []
    for node in trees:
        if node is None:
            continue
        items.append((node["key"], node["cid"]))
        for child in node.get("children", []):
            items.extend(_extract_heap_items([child]))
    return items
