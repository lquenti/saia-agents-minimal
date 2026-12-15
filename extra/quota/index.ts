import { mkdirSync, renameSync, writeFileSync } from "node:fs"
import { homedir } from "node:os"
import { dirname, join } from "node:path"
import { Plugin } from "@opencode/plugin"

/**
 * Half 1 of the SAIA quota footer (see ./tui.tsx).
 *
 * Captures the gateway's rate-limit headers off OpenCode's own provider
 * responses. This makes no requests of its own: the hook fires on traffic the
 * agent was already sending, and the counters are per API key (all models,
 * request counts, not tokens).
 *
 * Install with ./install.sh. Remove with ./install.sh --uninstall.
 */

const PROVIDER = "gwdg"

const STATE_DIR = process.env.XDG_STATE_HOME ?? join(homedir(), ".local", "state")
const STATE_FILE = join(STATE_DIR, "opencode", "saia-quota.json")

type Window = { limit: number; remaining: number; reset: number }
type Quota = { at: number; hour?: Window; day?: Window; ten?: Window }

function readWindow(headers: Headers, key: string): Window | undefined {
  const limit = Number(headers.get(`x-ratelimit-limit-requests-${key}`))
  const remaining = Number(headers.get(`x-ratelimit-remaining-requests-${key}`))
  const reset = Number(headers.get(`x-ratelimit-reset-requests-${key}`))
  if (!Number.isFinite(limit) || !Number.isFinite(remaining) || !Number.isFinite(reset)) return undefined
  return { limit, remaining, reset }
}

function save(quota: Quota) {
  try {
    mkdirSync(dirname(STATE_FILE), { recursive: true })
    const tmp = `${STATE_FILE}.${process.pid}.tmp`
    writeFileSync(tmp, JSON.stringify(quota))
    renameSync(tmp, STATE_FILE) // atomic, so the TUI never reads a partial file
  } catch {
    // Never let a status bar break a session.
  }
}

export default Plugin.define({
  id: "saia-quota",
  async setup(ctx) {
    ctx.session.hook(
      "http.response",
      (event) => {
        try {
          const hour = readWindow(event.response.headers, "hour")
          const day = readWindow(event.response.headers, "day")
          const ten = readWindow(event.response.headers, "10s")
          if (!hour && !day && !ten) return
          save({ at: Date.now(), hour, day, ten })
        } catch {
          // ignore
        }
      },
      { providerID: PROVIDER },
    )
  },
})
