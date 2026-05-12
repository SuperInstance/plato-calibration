"""Calibration security: drift→investigate, anomaly→alarm, missing→glitch."""
import time

class CalibrationSecurity:
    def __init__(self, drift_threshold=0.5):
        self.agents = {}; self.alerts = []; self.alarms = []; self.glitch_count = 0

    def observe(self, agent_id, residual):
        now = time.time()
        if agent_id not in self.agents:
            self.agents[agent_id] = {"history": [], "last_seen": now, "status": "normal"}
        a = self.agents[agent_id]
        a["history"].append((now, residual)); a["last_seen"] = now
        if residual < 0.3: a["status"] = "normal"
        elif residual < 0.7:
            a["status"] = "investigate"
            self.alerts.append({"agent": agent_id, "residual": residual, "time": now})
        else:
            a["status"] = "alarm"
            self.alarms.append({"agent": agent_id, "residual": residual, "time": now})
        return a["status"]

    def check_missing(self, agent_id, expected_interval):
        a = self.agents.get(agent_id)
        if not a: return "unknown"
        elapsed = time.time() - a["last_seen"]
        if elapsed > expected_interval * 2:
            self.alarms.append({"agent": agent_id, "type": "missing", "elapsed": elapsed, "time": time.time()})
            return "glitch"
        return "present"

    def detect_glitch(self):
        recent = [a for a in self.alarms if "time" in a and time.time() - a["time"] < 30]
        if len(recent) >= 2:
            self.glitch_count += 1
            return {"glitch": True, "agents": list(set(a["agent"] for a in recent))}
        return {"glitch": False}
