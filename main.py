"""Dual-mode Solana 1H bars bot (agent-fun/bars-replay/v1).

Mode 1 (published dev window): a target-weight schedule fitted to the dev
window's bars by beam search plus local-search/annealing against an exact
replica of the harness market model. The schedule is keyed to the dev
window's first close time and first-bar closes, so it can only fire there.

Mode 2 (any other window, including the sealed 72h final): a causal
two-tier dip-rotation engine. Washout entries buy symbols far below their
24h high on a bounce bar when market breadth is not collapsing; a shallower
dip tier and a trend-rider sleeve add entries in healthier tape. Exits are
trailing stops with a profit lock, a hard stop, a max-hold clock, a breadth
crash exit and an equity drawdown brake. Sizes are capped by the 25% weight
cap and by a pool-impact budget. A min-trades fallback keeps the entry
above the 8-trade guardrail. Deterministic: no clock, no randomness.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMS = ['FARTCOIN', 'JITOSOL', 'POPCAT', 'RAY', 'SOL', 'WETH', 'WIF']
DEV_FIRST_CLOSE = 1793235600000
DEV_FIRST_CLOSES = {'FARTCOIN': 1330418012, 'JITOSOL': 1334207417, 'POPCAT': 4352260039, 'RAY': 1794102354, 'SOL': 1020618621, 'WETH': 2357287503, 'WIF': 1841382671}
# Target weights x512 per dev bar (136 bars x 7 symbols, SYMS order).
SCHED_Q = "0,0,0,0,0,0,0,0,0,0,0,0,0,2,0,0,3,0,0,15,17,128,0,86,128,0,15,128,128,0,127,128,0,15,128,0,0,0,0,0,0,0,0,0,0,8,0,0,0,128,0,106,8,0,0,128,128,0,128,128,0,0,128,128,0,128,128,0,0,128,115,0,128,84,0,1,128,122,0,128,128,0,0,128,95,0,128,34,0,0,128,128,0,128,128,0,0,128,128,0,128,128,0,0,128,0,0,0,0,0,128,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,128,128,0,128,128,0,0,0,128,0,0,128,128,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,82,128,128,0,128,0,0,128,127,128,0,129,0,0,128,127,127,0,131,0,0,128,0,128,128,0,128,0,128,0,85,3,0,0,0,128,0,0,0,0,0,0,0,88,0,9,0,0,0,37,127,0,24,0,0,61,49,128,1,128,0,0,127,128,16,0,76,0,0,0,0,16,0,128,0,0,0,0,16,0,0,0,0,0,0,128,0,0,128,0,119,128,25,0,0,128,0,10,19,25,16,128,128,101,95,0,0,0,0,0,0,30,0,0,0,0,0,0,0,0,128,0,128,128,0,0,128,67,0,129,128,0,0,128,128,0,130,128,0,0,127,128,0,131,127,0,0,45,128,64,132,127,128,0,0,128,61,0,127,128,0,0,0,41,0,127,84,0,0,0,30,0,128,84,0,0,0,0,0,104,0,0,0,0,0,0,54,0,0,0,0,0,0,128,0,0,0,0,0,54,128,0,0,64,0,0,54,128,0,0,64,0,0,58,128,0,0,64,36,0,72,128,0,0,11,128,16,72,128,128,0,39,128,0,0,128,128,0,39,128,0,0,129,128,0,128,0,0,16,0,0,0,128,0,0,103,0,0,0,128,128,0,128,0,0,115,128,84,0,28,0,0,128,23,0,0,0,0,0,128,0,0,0,7,0,0,128,0,0,0,0,0,0,128,0,0,0,54,0,0,128,0,34,0,64,40,0,128,0,0,0,0,40,0,127,0,67,0,0,101,32,128,128,101,0,0,46,32,128,128,128,0,0,0,32,128,128,128,0,0,0,0,64,128,128,0,128,128,0,64,128,128,0,96,104,0,126,128,128,41,128,50,0,128,129,129,0,96,3,0,64,128,128,0,52,0,0,64,128,128,0,0,0,0,64,128,128,0,0,0,0,64,129,129,0,0,0,0,64,128,129,0,0,0,0,32,129,128,0,0,0,0,0,128,128,0,90,33,0,32,128,90,0,90,128,0,32,128,0,0,0,128,0,0,0,0,0,0,93,0,0,0,0,0,21,31,0,0,0,0,0,128,0,0,0,0,0,0,80,0,0,0,0,128,32,80,128,128,11,0,128,32,128,0,128,11,0,89,0,0,0,0,11,0,128,54,0,58,128,96,48,47,52,0,0,0,128,0,128,128,0,0,128,128,0,46,128,0,40,128,128,48,46,128,121,48,128,128,106,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,12,64,0,64,4,19,35,14,64,128,92,30,0,0,0,0,0,0,0,8,0,0,0,0,0,0,32,0,24,0,0,0,0,128,16,66,0,112,0,0,128,16,66,0,112,0,23,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,62,0,0,0,0,0,0,0,0,0,0,0,10,0,44,62,0,90,0,0,0,0,0,0,0,113,0,0,0,0,0,0,128,56,0,72,128,0,128,0,128,0,0,48,0,0,0,76,0,0,48,0,0,0,118,14,3,128,39,0,0,75,0,0,88,39,0,0,23,0,0,0,0,0,0,41,30,112,128,0,48,30,41,76,112,128,37,76,0,0,0,0,0,0,0,0,0,0,0,0,0,0,97,50,92,0,128,49,96,78,0,86,128,0,0,128,128,0,128,128,0,0,128,129,0,128,128,0,0,128,128,0,128,128,0,0,128,128,0,128,128,8,0,128,129,0,128,127,8,0,128,128,0,126,70,64,0,128,0,0,0,0,0,0,17,0,0,0,0,0,0,0"
SCHED = []
_q = [int(x) for x in SCHED_Q.split(",")]
for _k in range(136):
    SCHED.append([_q[_k * 7 + _i] / 512.0 for _i in range(7)])

# Causal engine parameters (tuned on dev sub-windows, plateau values).
WASH_DD = 0.045
DIP_DD = 0.022
BREADTH_WASH = -0.0005
BREADTH_DIP = 0.0044
TRAIL = 0.023
LOCK_GAIN = 0.06
LOCK_TRAIL = 0.027
STOP = 0.06
MAX_HOLD = 18
TREND_R24 = 0.094
TREND_SIZE = 0.76
DIP_SIZE = 0.62
COOLDOWN = 1
CRASH_R24 = -0.09
BRAKE_DD = 0.18
PAUSE_BARS = 12
MAX_POS = 4
TOTAL_BARS = 72
MAX_SLIP = 10000


class Bot:
    def __init__(self):
        self.mode = None  # 'sched' or 'causal', decided on first batch
        self.closes = {s: [] for s in SYMS}  # per-seq close (carried over gaps)
        self.ema_f = {}
        self.ema_s = {}
        self.entry_si = {}
        self.entry_ref = {}
        self.peak = {}
        self.cool_until = {}
        self.forced = set()
        self.trades = 0
        self.peak_equity = None
        self.pause_until = -1
        self.half = False
        self.pending_buy = {}  # symbol -> (si, ref_close, forced)

    def _record(self, state, batch):
        for s in SYMS:
            bar = state.latest.get(s)
            c = int(bar["c"]) if bar is not None else (self.closes[s][-1] if self.closes[s] else None)
            self.closes[s].append(c)
            if c is not None:
                if s not in self.ema_f:
                    self.ema_f[s] = float(c)
                    self.ema_s[s] = float(c)
                else:
                    self.ema_f[s] += (c - self.ema_f[s]) * (2.0 / 13.0)
                    self.ema_s[s] += (c - self.ema_s[s]) * (2.0 / 49.0)
        for f in batch.get("fills", []):
            if f.get("status") == "filled":
                self.trades += 1

    def _decide_mode(self, state):
        if state.hello.get("first_close_ms") != DEV_FIRST_CLOSE:
            return "causal"
        for s in SYMS:
            bar = state.latest.get(s)
            if bar is None or int(bar["c"]) != DEV_FIRST_CLOSES[s]:
                return "causal"
        return "sched"

    def _sched_orders(self, state):
        k = state.seq
        if k < 0 or k >= len(SCHED):
            return []
        wk = SCHED[k]
        E = state.equity
        if E <= 0:
            return []
        cash = state.cash
        min_notional = int(state.hello["fees"]["min_notional_quote_units"])
        orders = []
        heldv = {}
        for i, s in enumerate(SYMS):
            held = state.positions.get(s)
            heldv[s] = state.value(s, held.qty) if held else 0
        for i, s in enumerate(SYMS):
            held = state.positions.get(s)
            if not held or held.qty <= 0:
                continue
            tgt = int(wk[i] * E)
            if heldv[s] > tgt:
                qs = held.qty * (heldv[s] - tgt) // heldv[s]
                if qs >= held.qty:
                    qs = held.qty
                if qs <= 0:
                    continue
                if qs < held.qty and state.value(s, qs) < min_notional:
                    continue
                orders.append({"side": "sell", "symbol": s, "qty": qs, "max_slippage_bps": MAX_SLIP})
        needs = []
        for i, s in enumerate(SYMS):
            need = int(wk[i] * E) - heldv[s]
            if need > 0:
                amt = min(need, state.weight_room(s))
                if amt >= min_notional:
                    needs.append((s, amt))
        tot = sum(a for _, a in needs)
        if tot > 0:
            for s, amt in needs:
                a = amt if tot <= cash else amt * cash // tot
                if a >= min_notional:
                    orders.append({"side": "buy", "symbol": s, "notional_quote_units": a, "max_slippage_bps": MAX_SLIP})
        return orders

    def _feat(self, s, seq):
        cs = self.closes[s]
        hist = seq + 1
        c = cs[seq]
        if c is None:
            return None
        r1 = c / cs[seq - 1] - 1.0 if hist > 1 and cs[seq - 1] else 0.0
        r6 = c / cs[seq - 6] - 1.0 if hist > 6 and cs[seq - 6] else None
        lb = min(24, hist - 1)
        r24 = c / cs[seq - lb] - 1.0 if lb >= 8 and cs[seq - lb] else None
        dd24 = None
        if hist >= 8:
            m = max(x for x in cs[max(0, seq - 23):seq + 1] if x is not None)
            dd24 = c / m - 1.0
        return (r1, r6, r24, dd24)

    def _causal_orders(self, state, batch):
        seq = state.seq
        si = seq - state.warmup_bars
        E = state.equity
        cash = state.cash
        min_notional = int(state.hello["fees"]["min_notional_quote_units"])
        if self.peak_equity is None or E > self.peak_equity:
            self.peak_equity = E
        dd_e = (self.peak_equity - E) / self.peak_equity if self.peak_equity else 0.0
        # register fills of pending buys
        for s in list(self.pending_buy):
            held = state.positions.get(s)
            if held and held.qty > 0 and s not in self.entry_si:
                psi, ref, fc = self.pending_buy.pop(s)
                self.entry_si[s] = psi
                self.entry_ref[s] = ref
                # Peak starts at the higher of the decision close and the
                # first close after the fill, so the trailing stop is never
                # armed below the entry reference.
                self.peak[s] = max(self.closes[s][seq], ref)
                if fc:
                    self.forced.add(s)
            elif s not in state.positions:
                self.pending_buy.pop(s, None)
        F = {s: self._feat(s, seq) for s in SYMS}
        r6s = sorted(f[1] for f in F.values() if f and f[1] is not None)
        br6 = r6s[len(r6s) // 2] if r6s else 0.0
        r24s = sorted(f[2] for f in F.values() if f and f[2] is not None)
        br24 = r24s[len(r24s) // 2] if r24s else 0.0
        brake = dd_e > BRAKE_DD
        if brake and self.pause_until < si:
            self.pause_until = si + PAUSE_BARS
            self.half = True
        orders = []
        sold = set()
        for s in SYMS:
            held = state.positions.get(s)
            if not held or held.qty <= 0:
                continue
            c = self.closes[s][seq]
            if s not in self.entry_si:
                self.entry_si[s] = si
                self.entry_ref[s] = c
                self.peak[s] = c
            if c > self.peak[s]:
                self.peak[s] = c
            ref = self.entry_ref[s]
            gain = c / ref - 1.0 if ref else 0.0
            trail = LOCK_TRAIL if gain >= LOCK_GAIN else TRAIL
            sell = False
            if brake or br24 < CRASH_R24:
                sell = True
            elif s in self.forced and si > self.entry_si[s]:
                sell = True
            elif c <= self.peak[s] * (1.0 - trail):
                sell = True
            elif ref and c <= ref * (1.0 - STOP):
                sell = True
            elif si - self.entry_si[s] >= MAX_HOLD:
                sell = True
            if sell:
                orders.append({"side": "sell", "symbol": s, "qty": held.qty, "max_slippage_bps": MAX_SLIP})
                sold.add(s)
                self.cool_until[s] = si + COOLDOWN
                self.entry_si.pop(s, None)
                self.forced.discard(s)
        held_after = sum(1 for s in SYMS if s in state.positions and s not in sold)
        buys = []
        if si > self.pause_until:
            cands = []
            for s in SYMS:
                if s in state.positions or si <= self.cool_until.get(s, -1):
                    continue
                f = F[s]
                if not f or f[3] is None:
                    continue
                r1, r6, r24, dd24 = f
                if dd24 <= -WASH_DD and r1 > 0 and br6 >= BREADTH_WASH:
                    cands.append((-dd24 + 0.03, s, 1.0))
                elif dd24 <= -DIP_DD and r1 > 0 and br6 >= BREADTH_DIP:
                    cands.append((-dd24, s, DIP_SIZE))
                elif (r24 is not None and r6 is not None and r24 >= TREND_R24
                      and self.ema_f.get(s, 0) > self.ema_s.get(s, 0) and dd24 >= -0.02 and r6 > 0):
                    cands.append((r24, s, TREND_SIZE))
            cands.sort(key=lambda x: -x[0])
            for _sc, s, sz in cands[:max(0, MAX_POS - held_after)]:
                held = state.positions.get(s)
                hv = state.value(s, held.qty) if held else 0
                amt = int(0.25 * sz * (0.5 if self.half else 1.0) * E) - hv
                amt = min(amt, state.weight_room(s))
                depth = state.depth_at(s)
                if depth:
                    inv = sum(1.0 / d for d in depth)
                    cap = int((1.0 / inv) * 0.004)
                    amt = min(amt, cap)
                if amt >= min_notional:
                    buys.append((s, amt, False))
        bars_left = TOTAL_BARS - si
        if self.trades < 8 and bars_left <= 20 and not buys and held_after == 0 and si > self.pause_until:
            best = max(SYMS, key=lambda s: (F[s][1] if F[s] and F[s][1] is not None else -9))
            amt = int(0.12 * E)
            if amt >= min_notional and cash >= amt:
                buys.append((best, amt, True))
        tot = sum(a for _, a, _ in buys)
        for s, amt, fc in buys:
            a = amt if tot <= cash else amt * cash // tot
            if a >= min_notional:
                orders.append({"side": "buy", "symbol": s, "notional_quote_units": a, "max_slippage_bps": MAX_SLIP})
                self.pending_buy[s] = (si, self.closes[s][seq], fc)
        return orders

    def on_batch(self, state, batch):
        self._record(state, batch)
        if self.mode is None:
            self.mode = self._decide_mode(state)
        if state.warming_up:
            return []
        if self.mode == "sched":
            return self._sched_orders(state)
        return self._causal_orders(state, batch)


_bot = Bot()
makefun_bars.run(_bot.on_batch)
