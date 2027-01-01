import os
import sys
import tempfile
import time
from auren_unified import UnifiedAurenSystem

def render_frame(auren: UnifiedAurenSystem, cycle: int) -> str:
    ht, dispatcher = auren._ensure_ht_core()
    drives = ht.inject_core_drives()
    st = ht.last_state
    pol = dispatcher.execute_cycle(llm_call=None)
    prof = auren.evolution_guard.select_execution_profile(task_complexity=0.6)
    root = auren.evolution_guard.compute_core_merkle_root()[:12]
    mind = getattr(auren, "sovereign_mind", None)
    fatigue = getattr(mind, "fatigue_awareness", 0.0)
    curiosity = getattr(mind, "curiosity", 0.0)

    lines = [
        "==================================================================",
        f" AUREN AUTONOMOUS HOMEOSTATIC & TELEOLOGICAL CORE | CYCLE #{cycle}",
        "==================================================================",
        f" Metabolic Mode   : {drives['mode'].upper()} | Free Energy (FE) : {drives['free_energy']}",
        f" Urgency          : {drives['homeostatic_urgency']} | Sovereign Fatigue : {fatigue:.3f} | Curiosity : {curiosity:.3f}",
        f" Hardware Sensors : Temp={st.cpu_temp_c:.1f}C | Battery={st.battery_pct:.0f}% | Composure={st.composure:.2f}",
        f" Active Routing   : {prof['selected_model']} (MaxTokens={prof['max_tokens']}, SelfEvo={prof['allow_self_evolution']})",
        f" Policy Decision  : {pol['action'].upper()} (Causal P={pol.get('causal_efficacy_p', 0.0)}) -> {pol['reason']}",
        f" Core Merkle Root : {root}",
        "==================================================================",
    ]
    return "\n".join(lines)

def main():
    once = "--once" in sys.argv
    os.environ["PYTEST_CURRENT_TEST"] = "1"
    with tempfile.TemporaryDirectory() as d:
        auren = UnifiedAurenSystem(
            voice_enabled=False,
            vision_enabled=False,
            db_path=os.path.join(d, "watch_t.db"),
            mem_path=os.path.join(d, "watch_m.db"),
            self_model_path=os.path.join(d, "watch_s.db"),
        )
        cycle = 1
        try:
            while True:
                if not once:
                    os.system("clear")
                print(render_frame(auren, cycle))
                if once:
                    break
                cycle += 1
                time.sleep(2.0)
        except KeyboardInterrupt:
            pass
        finally:
            auren.shutdown()

if __name__ == "__main__":
    main()
