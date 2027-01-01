import sqlite3
from pathlib import Path
from typing import Dict, Any

AUREN_DIR = Path.home() / ".auren"

class MemoryConsolidator:
    """
    M32 Sleep-Cycle Memory Consolidator:
    - Deduplicates identical summaries in discoveries.db
    - Prunes low-novelty noise while preserving high-signal artifacts
    - Compacts SQLite databases (VACUUM) for low-footprint Android Termux operation
    """

    def __init__(self, base_dir: Path = AUREN_DIR):
        self.base_dir = base_dir
        self.discoveries_db = self.base_dir / "discoveries.db"
        self.rag_db = self.base_dir / "rag_index.db"

    def consolidate(self, min_novelty: float = 0.25) -> Dict[str, Any]:
        pruned_dups = 0
        pruned_low = 0
        compacted = []

        if self.discoveries_db.exists():
            with sqlite3.connect(self.discoveries_db, isolation_level=None) as conn:
                tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                if "discoveries" in tables:
                    cur1 = conn.execute("""
                        DELETE FROM discoveries
                        WHERE rowid NOT IN (
                            SELECT MIN(rowid) FROM discoveries GROUP BY category, summary
                        )
                    """)
                    pruned_dups = cur1.rowcount or 0

                    cur2 = conn.execute(
                        "DELETE FROM discoveries WHERE novelty_score < ?",
                        (float(min_novelty),),
                    )
                    pruned_low = cur2.rowcount or 0
                conn.execute("VACUUM")
                compacted.append(str(self.discoveries_db.name))

        if self.rag_db.exists():
            with sqlite3.connect(self.rag_db, isolation_level=None) as conn:
                conn.execute("VACUUM")
                compacted.append(str(self.rag_db.name))

        return {
            "status": "consolidated",
            "pruned_duplicates": pruned_dups,
            "pruned_low_novelty": pruned_low,
            "compacted_dbs": compacted,
        }
