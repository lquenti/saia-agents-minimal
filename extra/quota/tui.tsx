import { readFileSync } from "node:fs"
import { homedir } from "node:os"
import { join } from "node:path"
import { createSignal } from "solid-js"
import { Plugin } from "@opencode/plugin/tui"

/**
 * Half 2 of the SAIA quota footer (see ./index.ts).
 *
 * Draws the captured quota into the prompt footer:
 *
 *   1h 238/40,000 0.6% (1h16m) | 1d 300/80,000 0.4% (7h16m)
 *
 * Reads the state file written by the server half. No network access: the
 * percentages only move when a real request happens, but the reset countdown
 * ticks locally because the reset times are absolute.
 */

const STATE_DIR = process.env.XDG_STATE_HOME ?? join(homedir(), ".local", "state")
const STATE_FILE = join(STATE_DIR, "opencode", "saia-quota.json")

const WARN = "#e5c07b" // >= 50%
const DANGER = "#e06c75" // >= 80%

type Window = { limit: number; remaining: number; reset: number }
type Quota = { at: number; hour?: Window; day?: Window; ten?: Window }

function read(): Quota | null {
  try {
    const parsed = JSON.parse(readFileSync(STATE_FILE, "utf8")) as Quota
    if (!parsed || typeof parsed.at !== "number") return null
    return parsed
  } catch {
    return null
  }
}

function used(w: Window): number {
  if (!w.limit) return 0
  return Math.min(100, Math.max(0, ((w.limit - w.remaining) / w.limit) * 100))
}

function usedCount(w: Window): number {
  return Math.max(0, w.limit - w.remaining)
}

function fmtNum(n: number): string {
  return n.toLocaleString("en-US")
}

function fmtPct(p: number): string {
  return p < 10 ? `${p.toFixed(1)}%` : `${Math.round(p)}%`
}

function fmtUntil(w: Window, at: number): string {
  const secs = Math.max(0, Math.round(at / 1000 + w.reset - Date.now() / 1000))
  const d = Math.floor(secs / 86400)
  const h = Math.floor((secs % 86400) / 3600)
  const m = Math.floor((secs % 3600) / 60)
  if (d) return `${d}d${h}h`
  if (h) return `${h}h${String(m).padStart(2, "0")}m`
  return `${m}m`
}

function label(name: string, w: Window, at: number): string {
  return `${name} ${fmtNum(usedCount(w))}/${fmtNum(w.limit)} ${fmtPct(used(w))} (${fmtUntil(w, at)})`
}

function tint(w: Window, base: any) {
  const p = used(w)
  if (p >= 80) return DANGER
  if (p >= 50) return WARN
  return base
}

export default Plugin.define({
  id: "saia-quota-tui",
  setup(context) {
    const base = (context.theme as any)?.text?.base
    const dim = (context.theme as any)?.text?.muted ?? base

    const [quota, setQuota] = createSignal<Quota | null>(read())

    // Local file read, not a network request.
    const timer = setInterval(() => {
      const next = read()
      if (next) setQuota(next)
    }, 2000)

    const unregister = context.ui.slot({
      append: "prompt.footer.status",
      render: () => {
        try {
          const q = quota()
          if (!q) return null
          const show = (w: Window) => (w.limit ? w : undefined)
          const hour = q.hour && show(q.hour)
          const day = q.day && show(q.day)
          if (!hour && !day) return null
          return (
            <box flexDirection="row">
              {hour ? <text fg={tint(hour, base)}>{label("1h", hour, q.at)}</text> : null}
              {hour && day ? <text fg={dim}>{" | "}</text> : null}
              {day ? <text fg={tint(day, base)}>{label("1d", day, q.at)}</text> : null}
            </box>
          )
        } catch {
          return null
        }
      },
    })

    return () => {
      clearInterval(timer)
      unregister()
    }
  },
})
