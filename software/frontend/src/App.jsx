import { useEffect, useRef, useState } from "react";
import mqtt from "mqtt";

const HOST = window.location.hostname || "127.0.0.1";
const MQTT_WS_URL = import.meta.env.VITE_MQTT_WS_URL || `ws://${HOST}:9001`;
const API_BASE = import.meta.env.VITE_API_BASE || `http://${HOST}:8000`;
const MQTT_USER = import.meta.env.VITE_MQTT_USER || "peret002";
const MQTT_PASS = import.meta.env.VITE_MQTT_PASS || "peret002_dev";

const FSM_COLORS = {
  IDLE: "bg-slate-700 text-slate-200",
  MANUAL_TELEOP: "bg-sky-600 text-white",
  AUTO_PATROL: "bg-emerald-600 text-white",
  TARGET_INTERVENE: "bg-amber-500 text-slate-950",
  ESTOP_FAULT: "bg-red-600 text-white animate-pulse",
};

export default function App() {
  const clientRef = useRef(null);
  const teleopTimerRef = useRef(null);
  const cursorsRef = useRef({ after_int_id: 0, after_tel_id: 0, after_fault_id: 0 });
  const seqRef = useRef(1);

  const preset = new URLSearchParams(window.location.search).get("state");
  const PRESETS = {
    auto: {
      avail: "online",
      shadow: { fsm: "AUTO_PATROL", fault: 0, target_led: true },
      motion: { v: 0.2, omega: 0.0, yaw: 4.2, pitch: 0.3, roll: 0.1 },
      sensors: { fl: 890, fr: 920, rl: 1240, rr: 1180, batt_v: 12.14, cpu_temp: 44.2 },
    },
    manual: {
      avail: "online",
      shadow: { fsm: "MANUAL_TELEOP", fault: 0, target_led: false },
      motion: { v: 0.18, omega: -0.25, yaw: 18.7, pitch: 0.4, roll: -0.2 },
      sensors: { fl: 185, fr: 640, rl: 1120, rr: 980, batt_v: 12.08, cpu_temp: 45.0 },
    },
    estop: {
      avail: "online",
      shadow: { fsm: "ESTOP_FAULT", fault: 1, target_led: false },
      motion: { v: 0.0, omega: 0.0, yaw: 18.7, pitch: 0.4, roll: -0.2 },
      sensors: { fl: 175, fr: 640, rl: 1120, rr: 980, batt_v: 12.06, cpu_temp: 44.8 },
    },
  };
  const init = PRESETS[preset];

  const [availability, setAvailability] = useState(init?.avail ?? "offline");
  const [wsConnected, setWsConnected] = useState(false);
  const [shadow, setShadow] = useState(init?.shadow ?? { fsm: "IDLE", fault: 0, target_led: false });
  const [motion, setMotion] = useState(init?.motion ?? { v: 0, omega: 0, yaw: 0, pitch: 0, roll: 0 });
  const [sensors, setSensors] = useState(init?.sensors ?? { fl: 0, fr: 0, rl: 0, rr: 0, batt_v: 0, cpu_temp: 0 });
  const [interventions, setInterventions] = useState([]);
  const [faults, setFaults] = useState([]);
  const [videoError, setVideoError] = useState(false);

  const syncMissed = async () => {
    try {
      const c = cursorsRef.current;
      const res = await fetch(
        `${API_BASE}/api/sync?after_int_id=${c.after_int_id}&after_tel_id=${c.after_tel_id}&after_fault_id=${c.after_fault_id}`
      );
      if (!res.ok) return;
      const data = await res.json();
      if (data.interventions?.length) {
        setInterventions((prev) => [...data.interventions.reverse(), ...prev].slice(0, 50));
      }
      if (data.fault_events?.length) {
        setFaults((prev) => [...data.fault_events.reverse(), ...prev].slice(0, 20));
      }
      if (data.cursors) cursorsRef.current = data.cursors;
    } catch {
      // Backend may be offline in standalone UI preview
    }
  };

  useEffect(() => {
    syncMissed();
    const client = mqtt.connect(MQTT_WS_URL, {
      username: MQTT_USER,
      password: MQTT_PASS,
      reconnectPeriod: 2000,
    });
    clientRef.current = client;

    client.on("connect", () => {
      setWsConnected(true);
      client.subscribe([
        "peret002/status/availability",
        "peret002/state/shadow",
        "peret002/telemetry/motion",
        "peret002/telemetry/sensors",
        "peret002/events/intervention",
      ]);
      syncMissed();
    });

    client.on("close", () => setWsConnected(false));

    client.on("message", (topic, buf) => {
      const raw = buf.toString();
      if (topic === "peret002/status/availability") {
        setAvailability(raw);
        return;
      }
      try {
        const msg = JSON.parse(raw);
        if (topic === "peret002/state/shadow") setShadow(msg);
        else if (topic === "peret002/telemetry/motion") setMotion(msg);
        else if (topic === "peret002/telemetry/sensors") setSensors(msg);
        else if (topic === "peret002/events/intervention") {
          setInterventions((prev) => [msg, ...prev].slice(0, 50));
        }
      } catch {
        // Ignore malformed JSON
      }
    });

    return () => {
      stopTeleopHold();
      client.end(true);
    };
  }, []);

  const nextSeq = () => {
    seqRef.current += 1;
    return seqRef.current;
  };

  const publishJson = (topic, payload, qos = 0) => {
    if (!clientRef.current?.connected) return;
    clientRef.current.publish(topic, JSON.stringify(payload), { qos });
  };

  const setMode = (mode) => publishJson("peret002/cmd/mode", { mode, seq: nextSeq() }, 1);
  const triggerEstop = () => publishJson("peret002/cmd/estop", { estop: true, seq: nextSeq() }, 2);
  const resetFault = () => publishJson("peret002/cmd/reset", { reset: true, seq: nextSeq() }, 2);

  const startTeleopHold = (v, omega) => {
    stopTeleopHold();
    publishJson("peret002/cmd/teleop", { v, omega }, 0);
    teleopTimerRef.current = setInterval(() => {
      publishJson("peret002/cmd/teleop", { v, omega }, 0);
    }, 100);
  };

  const stopTeleopHold = () => {
    if (teleopTimerRef.current) {
      clearInterval(teleopTimerRef.current);
      teleopTimerRef.current = null;
    }
    publishJson("peret002/cmd/teleop", { v: 0, omega: 0 }, 0);
  };

  return (
    <div className="min-h-screen p-4 max-w-7xl mx-auto space-y-4">
      {/* Top Status Bar */}
      <header className="flex flex-wrap items-center justify-between gap-3 bg-slate-900 border border-slate-800 rounded-xl p-4">
        <div className="flex items-center gap-3">
          <h1 className="text-xl font-bold tracking-tight">PERET-002 Operator HUD</h1>
          <span
            className={`px-2.5 py-0.5 rounded-full text-xs font-semibold uppercase ${
              availability === "online" ? "bg-emerald-500/20 text-emerald-300" : "bg-rose-500/20 text-rose-300"
            }`}
          >
            Rover: {availability}
          </span>
          <span
            className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
              FSM_COLORS[shadow.fsm] || "bg-slate-700"
            }`}
          >
            {shadow.fsm}
          </span>
          <span className="text-xs text-slate-400">
            MQTT-WS: {wsConnected ? "Connected" : "Reconnecting..."}
          </span>
        </div>

        <div className="flex items-center gap-3">
          <div className="text-sm font-mono bg-slate-800 px-3 py-1.5 rounded-lg">
            Batt: <span className="text-emerald-300">{sensors.batt_v?.toFixed(2) ?? "0.00"} V</span>
          </div>
          <button
            onClick={resetFault}
            className="px-3 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 text-xs font-bold uppercase cursor-pointer"
          >
            Reset Fault
          </button>
          <button
            onClick={triggerEstop}
            className="px-5 py-2 rounded-lg bg-red-600 hover:bg-red-500 text-sm font-extrabold uppercase tracking-wider shadow-lg shadow-red-900/40 cursor-pointer"
          >
            Emergency Stop
          </button>
        </div>
      </header>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Live Vision Feed */}
        <section className="lg:col-span-7 bg-slate-900 border border-slate-800 rounded-xl p-4 flex flex-col">
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">
              Live Edge AI Vision (/video_feed)
            </h2>
            <span className="text-xs font-mono text-slate-400">
              Target LED: {shadow.target_led ? "ACTIVE" : "OFF"}
            </span>
          </div>
          <div className="relative aspect-video bg-slate-950 rounded-lg overflow-hidden border border-slate-800 flex items-center justify-center">
            {!videoError ? (
              <img
                src={`${API_BASE}/video_feed`}
                alt="Rover live feed"
                onError={() => setVideoError(true)}
                className="w-full h-full object-contain"
              />
            ) : (
              <div className="text-center text-slate-500 text-sm p-6">
                <p className="font-semibold">No live MJPEG stream yet</p>
                <p className="text-xs mt-1">Waiting for FastAPI /video_feed on {API_BASE}</p>
              </div>
            )}
          </div>
        </section>

        {/* Controls & Telemetry */}
        <section className="lg:col-span-5 space-y-4">
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-3">
            <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">
              Mode & Teleop
            </h2>
            <div className="grid grid-cols-3 gap-2">
              {["IDLE", "MANUAL_TELEOP", "AUTO_PATROL"].map((m) => (
                <button
                  key={m}
                  onClick={() => setMode(m)}
                  className={`py-2 px-2 rounded-lg text-xs font-bold cursor-pointer border ${
                    shadow.fsm === m
                      ? "bg-sky-600 border-sky-400 text-white"
                      : "bg-slate-800 border-slate-700 text-slate-300 hover:bg-slate-700"
                  }`}
                >
                  {m.replace("_", " ")}
                </button>
              ))}
            </div>

            {/* D-Pad */}
            <div className="grid grid-cols-3 gap-2 max-w-[220px] mx-auto pt-2 select-none">
              <div />
              <button
                onMouseDown={() => startTeleopHold(0.22, 0)}
                onMouseUp={stopTeleopHold}
                onMouseLeave={stopTeleopHold}
                className="py-3 bg-slate-800 hover:bg-slate-700 active:bg-sky-600 rounded-lg font-bold cursor-pointer"
              >
                FWD
              </button>
              <div />
              <button
                onMouseDown={() => startTeleopHold(0, 1.4)}
                onMouseUp={stopTeleopHold}
                onMouseLeave={stopTeleopHold}
                className="py-3 bg-slate-800 hover:bg-slate-700 active:bg-sky-600 rounded-lg font-bold cursor-pointer"
              >
                LEFT
              </button>
              <button
                onClick={stopTeleopHold}
                className="py-3 bg-rose-900/60 hover:bg-rose-800 rounded-lg font-bold text-xs cursor-pointer"
              >
                STOP
              </button>
              <button
                onMouseDown={() => startTeleopHold(0, -1.4)}
                onMouseUp={stopTeleopHold}
                onMouseLeave={stopTeleopHold}
                className="py-3 bg-slate-800 hover:bg-slate-700 active:bg-sky-600 rounded-lg font-bold cursor-pointer"
              >
                RIGHT
              </button>
              <div />
              <button
                onMouseDown={() => startTeleopHold(-0.18, 0)}
                onMouseUp={stopTeleopHold}
                onMouseLeave={stopTeleopHold}
                className="py-3 bg-slate-800 hover:bg-slate-700 active:bg-sky-600 rounded-lg font-bold cursor-pointer"
              >
                REV
              </button>
              <div />
            </div>
          </div>

          <div className="bg-slate-900 border border-slate-800 rounded-xl p-4 space-y-3">
            <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">
              Motion & 4x HC-SR04 Ultrasonic (mm)
            </h2>
            <div className="grid grid-cols-3 gap-2 text-xs font-mono bg-slate-950 p-2.5 rounded-lg">
              <div>v: {motion.v?.toFixed(2)} m/s</div>
              <div>w: {motion.omega?.toFixed(2)} rad/s</div>
              <div>yaw: {motion.yaw?.toFixed(1)}°</div>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs font-mono">
              {[
                ["FL", sensors.fl],
                ["FR", sensors.fr],
                ["RL", sensors.rl],
                ["RR", sensors.rr],
              ].map(([label, val]) => (
                <div key={label} className="bg-slate-950 p-2 rounded-lg">
                  <div className="flex justify-between mb-1">
                    <span>{label}</span>
                    <span className={val > 0 && val < 300 ? "text-amber-400" : "text-slate-300"}>
                      {val ?? 0} mm
                    </span>
                  </div>
                  <div className="h-1.5 bg-slate-800 rounded overflow-hidden">
                    <div
                      className={`h-full ${val > 0 && val < 300 ? "bg-amber-500" : "bg-emerald-500"}`}
                      style={{ width: `${Math.min(100, ((val || 0) / 1500) * 100)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      </div>

      {/* Intervention & Fault Sync Log */}
      <section className="bg-slate-900 border border-slate-800 rounded-xl p-4">
        <div className="flex items-center justify-between mb-2">
          <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">
            Detection & Intervention Log (Live MQTT)
          </h2>
          <button
            onClick={syncMissed}
            className="text-xs px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 cursor-pointer"
          >
            Sync Now
          </button>
        </div>
        <div className="overflow-x-auto max-h-56 overflow-y-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="text-slate-400 border-b border-slate-800">
              <tr>
                <th className="py-1.5 pr-4">Time</th>
                <th className="py-1.5 pr-4">Class</th>
                <th className="py-1.5 pr-4">Conf</th>
                <th className="py-1.5 pr-4">Pan / Tilt</th>
              </tr>
            </thead>
            <tbody>
              {interventions.length === 0 ? (
                <tr>
                  <td colSpan={4} className="py-4 text-center text-slate-500">
                    No interventions logged yet. Switch to AUTO PATROL in simulation to generate events.
                  </td>
                </tr>
              ) : (
                interventions.map((ev, i) => (
                  <tr key={`${ev.ts}-${i}`} className="border-b border-slate-800/60">
                    <td className="py-1.5 pr-4 text-slate-400">{ev.ts}</td>
                    <td className="py-1.5 pr-4 text-amber-300">{ev.class || ev.class_name}</td>
                    <td className="py-1.5 pr-4">{ev.conf ?? ev.confidence}</td>
                    <td className="py-1.5 pr-4">
                      {ev.pan ?? ev.pan_deg}° / {ev.tilt ?? ev.tilt_deg}°
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        {faults.length > 0 && (
          <div className="mt-3 text-xs font-mono text-rose-300">
            Recent Faults: {faults.map((f) => `[${f.ts}] ${f.detail}`).join(" · ")}
          </div>
        )}
      </section>
    </div>
  );
}
